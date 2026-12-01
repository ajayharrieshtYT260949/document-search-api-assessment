
import asyncio
import csv
import json
from pathlib import Path
from uuid import uuid4

import pymupdf
from qdrant_client import QdrantClient, models

from app.config import settings
from app.services.embedding_service import EmbeddingService
from app.services.chunking_service import chunk_document


ROOT = Path(__file__).resolve().parents[1]
CORPUS_DIR = ROOT / "data" / "evaluation" / "corpus"
QUESTIONS_FILE = ROOT / "data" / "evaluation" / "evaluation_questions.json"
RESULTS_DIR = ROOT / "data" / "evaluation" / "results"
QDRANT_PATH = ROOT / "data" / "evaluation" / "qdrant_eval_storage"

TOP_K = 5

CONFIGURATIONS = [
    {
        "name": "baseline",
        "collection": "evaluation_baseline",
        "chunk_size": 200,
        "overlap": 40,
    },
    {
        "name": "small_chunks",
        "collection": "evaluation_small_chunks",
        "chunk_size": 60,
        "overlap": 10,
    },
]


def load_questions():
    return json.loads(QUESTIONS_FILE.read_text(encoding="utf-8"))


def extract_pdf_pages(pdf_path: Path):
    pages = []

    with pymupdf.open(pdf_path) as document:
        for page_number, page in enumerate(document, start=1):
            text = page.get_text("text").strip()

            if text:
                pages.append({
                    "page": page_number,
                    "text": text,
                    "section": "Document content",
                })

    return pages


def create_collection(client: QdrantClient, collection: str):
    if client.collection_exists(collection):
        client.delete_collection(collection)

    client.create_collection(
        collection_name=collection,
        vectors_config=models.VectorParams(
            size=settings.EMBEDDING_DIMENSION,
            distance=models.Distance.COSINE,
        ),
    )


async def index_corpus(
    client: QdrantClient,
    embedding_service: EmbeddingService,
    collection: str,
    chunk_size: int,
    overlap: int,
):
    create_collection(client, collection)

    total_chunks = 0
    total_documents = 0

    for pdf_path in sorted(CORPUS_DIR.glob("*.pdf")):
        pages = extract_pdf_pages(pdf_path)

        if len(pages) != 3:
            raise ValueError(
                f"{pdf_path.name} should contain 3 extractable pages; "
                f"found {len(pages)}"
            )

        chunks = chunk_document(
            pages,
            chunk_size=chunk_size,
            overlap=overlap,
        )

        points = []

        for chunk in chunks:
            vector = await embedding_service.embed(chunk["text"])

            points.append(
                models.PointStruct(
                    id=str(uuid4()),
                    vector=vector,
                    payload={
                        "source": pdf_path.name,
                        "doc_type": "PDF",
                        "page": chunk["page"],
                        "section": chunk["section"],
                        "text": chunk["text"],
                    },
                )
            )

        if points:
            client.upsert(
                collection_name=collection,
                points=points,
                wait=True,
            )

        total_documents += 1
        total_chunks += len(points)

        print(
            f"Indexed {pdf_path.name}: "
            f"{len(pages)} pages, {len(points)} chunks"
        )

    print(
        f"Collection '{collection}': "
        f"{total_documents} documents, {total_chunks} chunks"
    )

    return total_chunks


async def evaluate_questions(
    client: QdrantClient,
    embedding_service: EmbeddingService,
    collection: str,
    questions: list[dict],
):
    results = []

    for index, question in enumerate(questions, start=1):
        query_vector = await embedding_service.embed(
            question["query"]
        )

        response = client.query_points(
            collection_name=collection,
            query=query_vector,
            limit=TOP_K,
            with_payload=True,
        )

        retrieved = []

        for rank, point in enumerate(response.points, start=1):
            payload = point.payload or {}

            retrieved.append({
                "rank": rank,
                "source": payload.get("source", "unknown"),
                "page": payload.get("page", 0),
                "score": round(float(point.score), 4),
                "text": payload.get("text", ""),
            })

        expected_source = question["expected_source"]
        expected_page = question["expected_page"]

        matching_ranks = [
            item["rank"]
            for item in retrieved
            if (
                item["source"] == expected_source
                and item["page"] == expected_page
            )
        ]

        first_correct_rank = (
            matching_ranks[0] if matching_ranks else None
        )

        reciprocal_rank = (
            1.0 / first_correct_rank
            if first_correct_rank is not None
            else 0.0
        )

        result = {
            "id": question["id"],
            "query": question["query"],
            "expected_source": expected_source,
            "expected_page": expected_page,
            "first_correct_rank": first_correct_rank,
            "reciprocal_rank": round(reciprocal_rank, 4),
            "hit_at_1": first_correct_rank is not None
            and first_correct_rank <= 1,
            "hit_at_3": first_correct_rank is not None
            and first_correct_rank <= 3,
            "hit_at_5": first_correct_rank is not None
            and first_correct_rank <= 5,
            "retrieved": retrieved,
        }

        results.append(result)

        rank_text = (
            str(first_correct_rank)
            if first_correct_rank is not None
            else "NOT FOUND"
        )

        print(
            f"[{index:02d}/{len(questions)}] "
            f"{question['id']} | Correct rank: {rank_text}"
        )

    return results


def calculate_metrics(results: list[dict]):
    total = len(results)

    if total == 0:
        raise ValueError("Cannot evaluate an empty question dataset")

    return {
        "total_queries": total,
        "hit_at_1": round(
            sum(item["hit_at_1"] for item in results) / total, 4
        ),
        "hit_at_3": round(
            sum(item["hit_at_3"] for item in results) / total, 4
        ),
        "hit_at_5": round(
            sum(item["hit_at_5"] for item in results) / total, 4
        ),
        "mrr": round(
            sum(item["reciprocal_rank"] for item in results) / total,
            4,
        ),
    }


def save_results(name: str, results: list[dict], metrics: dict):
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    json_path = RESULTS_DIR / f"{name}_results.json"
    csv_path = RESULTS_DIR / f"{name}_results.csv"

    json_path.write_text(
        json.dumps(results, indent=4),
        encoding="utf-8",
    )

    fields = [
        "id",
        "query",
        "expected_source",
        "expected_page",
        "first_correct_rank",
        "reciprocal_rank",
        "hit_at_1",
        "hit_at_3",
        "hit_at_5",
    ]

    with csv_path.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()

        for result in results:
            writer.writerow({
                field: result[field]
                for field in fields
            })

    print(f"Saved: {json_path}")
    print(f"Saved: {csv_path}")

    return metrics


async def main():
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    QDRANT_PATH.mkdir(parents=True, exist_ok=True)

    questions = load_questions()

    if len(questions) != 20:
        raise ValueError(
            f"Expected 20 evaluation questions, found {len(questions)}"
        )

    embedding_service = EmbeddingService()
    await embedding_service.warmup()

    client = QdrantClient(path=str(QDRANT_PATH))

    summaries = {}
    all_results = {}

    try:
        for config in CONFIGURATIONS:
            print("\n" + "=" * 65)
            print(f"EXPERIMENT: {config['name']}")
            print(
                f"Chunk size: {config['chunk_size']} words | "
                f"Overlap: {config['overlap']} words"
            )
            print("=" * 65)

            await index_corpus(
                client=client,
                embedding_service=embedding_service,
                collection=config["collection"],
                chunk_size=config["chunk_size"],
                overlap=config["overlap"],
            )

            results = await evaluate_questions(
                client=client,
                embedding_service=embedding_service,
                collection=config["collection"],
                questions=questions,
            )

            metrics = calculate_metrics(results)

            summaries[config["name"]] = {
                "chunk_size": config["chunk_size"],
                "overlap": config["overlap"],
                **metrics,
            }

            all_results[config["name"]] = results

            save_results(config["name"], results, metrics)

            print("\nMetrics:")
            print(json.dumps(metrics, indent=4))

    finally:
        client.close()

    summary_path = RESULTS_DIR / "summary.json"

    summary_path.write_text(
        json.dumps(summaries, indent=4),
        encoding="utf-8",
    )

    print("\n" + "=" * 65)
    print("FINAL COMPARISON")
    print("=" * 65)

    print(
        f"{'Configuration':<18}"
        f"{'Hit@1':>10}"
        f"{'Hit@3':>10}"
        f"{'Hit@5':>10}"
        f"{'MRR':>10}"
    )

    for name, metrics in summaries.items():
        print(
            f"{name:<18}"
            f"{metrics['hit_at_1']:>10.4f}"
            f"{metrics['hit_at_3']:>10.4f}"
            f"{metrics['hit_at_5']:>10.4f}"
            f"{metrics['mrr']:>10.4f}"
        )


    # Report only queries that did not retrieve the expected
    # source and page at rank 1.
    worst = {}

    for name, results in all_results.items():
        worst[name] = sorted(
            [
                item for item in results
                if item["first_correct_rank"] is None
                or item["first_correct_rank"] > 1
            ],
            key=lambda item: (
                item["reciprocal_rank"],
                item["id"],
            ),
        )[:3]

    worst_path = RESULTS_DIR / "worst_queries.json"

    worst_path.write_text(
        json.dumps(worst, indent=4),
        encoding="utf-8",
    )

    print(f"\nSummary saved: {summary_path}")
    print(f"Worst queries saved: {worst_path}")

    for name, queries in worst.items():
        if not queries:
            print(f"{name}: No rank-1 retrieval failures.")
        else:
            print(f"{name}: {len(queries)} queries need improvement.")


if __name__ == "__main__":
    asyncio.run(main())
