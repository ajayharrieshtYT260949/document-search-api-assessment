
import json
from pathlib import Path

import pymupdf


PROJECT_ROOT = Path(__file__).resolve().parents[1]
CORPUS_DIR = PROJECT_ROOT / "data" / "evaluation" / "corpus"
QUESTIONS_FILE = PROJECT_ROOT / "data" / "evaluation" / "evaluation_questions.json"


DOCUMENTS = {
    "hr_policy.pdf": [
        {
            "title": "HR Policy - Annual Leave",
            "text": """
Human Resources Policy
Annual Leave and Employee Time Off

All full-time employees receive 20 days of annual paid leave per calendar year.
Employees should submit annual leave requests at least five working days before
the planned absence. The reporting manager must approve the request before the
employee takes leave. Unused annual leave may be carried forward for a maximum
of five days into the next calendar year. Any carried-forward balance above
this limit expires at the end of the first quarter.

Employees joining during the year receive annual leave on a prorated basis.
Public holidays are not deducted from an employee's annual leave balance.
Employees may check their remaining leave balance through the HR portal.
            """,
        },
        {
            "title": "HR Policy - Sick and Parental Leave",
            "text": """
Sick Leave and Parental Benefits

Employees receive 10 days of paid sick leave annually. A medical certificate
may be requested for an absence lasting more than two consecutive working
days. Employees should notify their manager as early as possible when illness
prevents them from working.

Eligible employees receive maternity leave according to applicable employment
regulations. Paternity leave is available for five working days following the
birth or adoption of a child. Parental leave requests must be submitted to
Human Resources with the required supporting documents.

Unused sick leave cannot be converted into cash and cannot be transferred
to another employee.
            """,
        },
        {
            "title": "HR Policy - Attendance and Remote Work",
            "text": """
Attendance and Flexible Work

The standard working schedule is eight hours per day, Monday through Friday.
Employees must record attendance using the approved attendance portal.
Employees arriving more than 15 minutes late should notify their manager.

Employees may request remote work for up to two days per week, subject to
manager approval and business requirements. Remote employees must remain
available during the team's agreed core working hours from 10 AM to 4 PM.

Repeated unapproved absences may be referred to Human Resources for review.
            """,
        },
    ],
    "it_security_policy.pdf": [
        {
            "title": "IT Security - Password Management",
            "text": """
Information Technology Security Policy
Password Management

Employee passwords must contain at least 12 characters and include a
combination of uppercase letters, lowercase letters, numbers, and symbols.
Passwords must not contain the employee's name or company username.

Passwords must be changed immediately if compromise is suspected.
Employees must never share passwords through email, chat, or telephone.
The IT team will never request an employee's password.

Multi-factor authentication is mandatory for email, remote access, and
administrative systems. Authentication codes must not be shared with anyone.
            """,
        },
        {
            "title": "IT Security - Access Control",
            "text": """
Access Control and Account Permissions

System access is granted according to the principle of least privilege.
Employees receive only the permissions required for their assigned duties.
Managers must approve access requests before the IT team provisions accounts.

Access rights are reviewed every quarter. When an employee changes roles,
the manager must request an access review. Accounts belonging to departing
employees must be disabled on their final working day.

Privileged administrator access requires separate approval and must use
multi-factor authentication. Shared administrator accounts are prohibited.
            """,
        },
        {
            "title": "IT Security - Data Protection",
            "text": """
Data Protection and Incident Reporting

Confidential company information must be stored only in approved company
systems. Employees must not upload confidential files to personal cloud
storage accounts or unapproved file-sharing websites.

Sensitive information sent externally must be encrypted using approved
company tools. Removable storage devices require IT authorization.

Employees must report suspected phishing emails, malware infections, or
unauthorized disclosure to the security team immediately. Security incidents
must be reported through the incident management portal.
            """,
        },
    ],
    "finance_policy.pdf": [
        {
            "title": "Finance Policy - Expense Reimbursement",
            "text": """
Finance Policy
Employee Expense Reimbursement

Employees must submit expense claims within 30 calendar days of the purchase.
Every claim must include an itemized receipt, purchase date, business purpose,
and the relevant project or department code.

Manager approval is required before Finance processes reimbursement.
Claims exceeding 10,000 rupees require additional department-head approval.
Personal purchases and expenses without a documented business purpose are
not eligible for reimbursement.

Approved reimbursements are normally paid in the next monthly payment cycle.
            """,
        },
        {
            "title": "Finance Policy - Travel Expenses",
            "text": """
Business Travel and Accommodation

Business travel must be approved by the employee's manager before tickets
or accommodation are booked. Employees should select economical travel
options that meet business requirements.

Hotel reimbursement is limited to the approved city-specific travel budget.
Employees must submit hotel invoices and travel tickets with their expense
claims. Meals during approved business travel may be reimbursed up to
1,500 rupees per day.

Personal sightseeing, entertainment, and expenses for accompanying family
members are not reimbursable.
            """,
        },
        {
            "title": "Finance Policy - Budget Management",
            "text": """
Department Budget and Financial Controls

Department managers are responsible for monitoring expenditure against
their approved quarterly budgets. Budget owners must review spending
monthly and report significant variances to the Finance department.

Purchases above 100,000 rupees require two competitive vendor quotations.
Capital expenditure requires approval from the Finance Director.
Departments must not divide purchase orders to avoid approval thresholds.

Unspent budget does not automatically authorize additional spending.
Budget transfers between departments require written Finance approval.
            """,
        },
    ],
    "engineering_handbook.pdf": [
        {
            "title": "Engineering Handbook - Code Review",
            "text": """
Software Engineering Handbook
Code Review Standards

Every production code change must be submitted through a pull request.
At least one other engineer must review and approve the proposed changes.
Critical modules require approval from two reviewers.

Pull requests must describe the purpose of the change, testing performed,
and any relevant issue or ticket number. Reviewers should examine correctness,
readability, maintainability, and potential security concerns.

Authors must resolve blocking review comments before merging. Direct pushes
to the protected production branch are not permitted.
            """,
        },
        {
            "title": "Engineering Handbook - Testing",
            "text": """
Software Testing and Quality Assurance

New application features must include appropriate automated tests.
Unit tests should cover core business logic and important edge cases.
Integration tests should verify communication between application components.

The continuous integration pipeline must pass before a pull request can
be merged. Production releases require successful regression testing.
Critical defects must be resolved or formally accepted before release.

Test data must not contain real customer passwords or confidential personal
information. Test results should be retained with the associated build.
            """,
        },
        {
            "title": "Engineering Handbook - Deployment",
            "text": """
Deployment and Release Management

Production deployments must follow the approved release process.
Each release must have a version number, release notes, and an identified
deployment owner. Production changes should be scheduled during approved
maintenance windows whenever practical.

Before deployment, teams must verify that automated tests have passed and
that a rollback plan is available. Database migrations must be reviewed
and tested before production execution.

If a deployment causes a critical production incident, the on-call engineer
must initiate the rollback procedure and notify the incident manager.
            """,
        },
    ],
}


QUESTIONS = [
    {
        "id": "Q01",
        "query": "How many annual paid leave days does a full-time employee receive?",
        "expected_source": "hr_policy.pdf",
        "expected_page": 1,
    },
    {
        "id": "Q02",
        "query": "How many days of annual leave can employees carry forward?",
        "expected_source": "hr_policy.pdf",
        "expected_page": 1,
    },
    {
        "id": "Q03",
        "query": "How far in advance should annual leave normally be requested?",
        "expected_source": "hr_policy.pdf",
        "expected_page": 1,
    },
    {
        "id": "Q04",
        "query": "Are public holidays deducted from annual leave?",
        "expected_source": "hr_policy.pdf",
        "expected_page": 1,
    },
    {
        "id": "Q05",
        "query": "Where can employees check their remaining leave balance?",
        "expected_source": "hr_policy.pdf",
        "expected_page": 1,
    },
    {
        "id": "Q06",
        "query": "How many paid sick leave days are provided each year?",
        "expected_source": "hr_policy.pdf",
        "expected_page": 2,
    },
    {
        "id": "Q07",
        "query": "When may HR request a medical certificate for sick leave?",
        "expected_source": "hr_policy.pdf",
        "expected_page": 2,
    },
    {
        "id": "Q08",
        "query": "How many working days of paternity leave are available?",
        "expected_source": "hr_policy.pdf",
        "expected_page": 2,
    },
    {
        "id": "Q09",
        "query": "Can unused sick leave be converted into cash?",
        "expected_source": "hr_policy.pdf",
        "expected_page": 2,
    },
    {
        "id": "Q10",
        "query": "What are the standard daily working hours?",
        "expected_source": "hr_policy.pdf",
        "expected_page": 3,
    },
    {
        "id": "Q11",
        "query": "What is the minimum required employee password length?",
        "expected_source": "it_security_policy.pdf",
        "expected_page": 1,
    },
    {
        "id": "Q12",
        "query": "Which systems require multi-factor authentication?",
        "expected_source": "it_security_policy.pdf",
        "expected_page": 1,
    },
    {
        "id": "Q13",
        "query": "What principle determines the system permissions employees receive?",
        "expected_source": "it_security_policy.pdf",
        "expected_page": 2,
    },
    {
        "id": "Q14",
        "query": "How frequently are employee access rights reviewed?",
        "expected_source": "it_security_policy.pdf",
        "expected_page": 2,
    },
    {
        "id": "Q15",
        "query": "Where must confidential company information be stored?",
        "expected_source": "it_security_policy.pdf",
        "expected_page": 3,
    },
    {
        "id": "Q16",
        "query": "How many days do employees have to submit expense claims?",
        "expected_source": "finance_policy.pdf",
        "expected_page": 1,
    },
    {
        "id": "Q17",
        "query": "What additional approval is required for expense claims above 10000 rupees?",
        "expected_source": "finance_policy.pdf",
        "expected_page": 1,
    },
    {
        "id": "Q18",
        "query": "What is the daily meal reimbursement limit during business travel?",
        "expected_source": "finance_policy.pdf",
        "expected_page": 2,
    },
    {
        "id": "Q19",
        "query": "How many engineer approvals are required for critical module changes?",
        "expected_source": "engineering_handbook.pdf",
        "expected_page": 1,
    },
    {
        "id": "Q20",
        "query": "What must be available before a production deployment?",
        "expected_source": "engineering_handbook.pdf",
        "expected_page": 3,
    },
]


def create_pdf(filename: str, pages: list[dict]) -> None:
    document = pymupdf.open()

    for page_data in pages:
        page = document.new_page(width=595, height=842)

        page.insert_text(
            (50, 45),
            page_data["title"],
            fontsize=16,
            fontname="helv",
        )

        result = page.insert_textbox(
            pymupdf.Rect(50, 75, 545, 790),
            page_data["text"].strip(),
            fontsize=11,
            fontname="helv",
            lineheight=1.4,
        )

        if result < 0:
            raise ValueError(
                f"Text does not fit on page in {filename}: "
                f"{page_data['title']}"
            )

    output_path = CORPUS_DIR / filename
    document.save(output_path)
    document.close()

    print(f"Created: {output_path.name}")


def main() -> None:
    CORPUS_DIR.mkdir(parents=True, exist_ok=True)
    QUESTIONS_FILE.parent.mkdir(parents=True, exist_ok=True)

    for filename, pages in DOCUMENTS.items():
        create_pdf(filename, pages)

    QUESTIONS_FILE.write_text(
        json.dumps(QUESTIONS, indent=4),
        encoding="utf-8",
    )

    print("\n--- EVALUATION CORPUS SUMMARY ---")
    print(f"PDF documents: {len(DOCUMENTS)}")
    print(f"Total PDF pages: {sum(len(p) for p in DOCUMENTS.values())}")
    print(f"Evaluation questions: {len(QUESTIONS)}")
    print(f"Question dataset: {QUESTIONS_FILE}")


if __name__ == "__main__":
    main()
