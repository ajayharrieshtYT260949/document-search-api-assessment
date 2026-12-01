
import time
import statistics

import httpx
import numpy as np

from app.config import settings


BASE_URL = "http://127.0.0.1:8000"

HEADERS = {
    "X-API-Key": settings.API_KEY
}

QUERY = {
    "query": "employee leave policy and benefits",
    "top_k": 5
}

TOTAL_REQUESTS = 20


def benchmark():

    latencies = []

    print("Starting search latency benchmark...")
    print(f"Total requests: {TOTAL_REQUESTS}")

    with httpx.Client(timeout=60.0) as client:

        for i in range(TOTAL_REQUESTS):

            start = time.perf_counter()

            response = client.post(
                f"{BASE_URL}/search",
                json=QUERY,
                headers=HEADERS
            )

            elapsed = (
                time.perf_counter() - start
            ) * 1000

            response.raise_for_status()

            latencies.append(elapsed)

            print(
                f"Request {i + 1:02d}: "
                f"{elapsed:.2f} ms"
            )

    p50 = float(np.percentile(latencies, 50))
    p95 = float(np.percentile(latencies, 95))

    print("\n--- BENCHMARK RESULTS ---")

    print(f"Total requests: {len(latencies)}")

    print(
        f"Average latency: "
        f"{statistics.mean(latencies):.2f} ms"
    )

    print(f"Minimum latency: {min(latencies):.2f} ms")

    print(f"Maximum latency: {max(latencies):.2f} ms")

    print(f"P50 latency: {p50:.2f} ms")

    print(f"P95 latency: {p95:.2f} ms")

    return {
        "requests": len(latencies),
        "average_ms": statistics.mean(latencies),
        "p50_ms": p50,
        "p95_ms": p95
    }


if __name__ == "__main__":
    benchmark()
