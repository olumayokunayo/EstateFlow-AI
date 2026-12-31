import main
from routers import enquiries as enquiries_router
from types import SimpleNamespace
from auth import get_current_staff, validate_request_origin
from fastapi import HTTPException
from starlette.requests import Request
import pytest
from fastapi.testclient import TestClient
from routers import extractions as extractions_router



client = TestClient(main.app)
def test_untrusted_origin_is_rejected():
    request = Request({
        "type": "http",
        "method": "POST",
        "path": "/extractions/1/review",
        "headers": [(b"origin", b"https://evil.example")],
        "query_string": b"",
        "server": ("test", 80),
        "client": ("test", 123),
        "scheme": "http",
        "http_version": "1.1",
    })

    with pytest.raises(HTTPException) as exc:
        validate_request_origin(request)

    assert exc.value.status_code == 403


def test_trusted_origin_is_accepted():
    request = Request({
        "type": "http",
        "method": "POST",
        "path": "/auth/login",
        "headers": [(b"origin", b"http://localhost:5173")],
        "query_string": b"",
        "server": ("test", 80),
        "client": ("test", 123),
        "scheme": "http",
        "http_version": "1.1",
    })

    validate_request_origin(request)
@pytest.fixture
def authenticated_staff():
    main.app.dependency_overrides[get_current_staff] = lambda: {
        "staff_user_id": 1,
        "full_name": "Agent Smith",
        "email": "agent@example.com",
        "role": "admin"
    }

    yield

    main.app.dependency_overrides.pop(get_current_staff, None)

# Reusable fake database fixture
@pytest.fixture
def fake_database(monkeypatch):

    def configure(fetchall_result=None, fetchone_results=None):

        class FakeCursor:
            def __init__(self):
                self.results = list(fetchone_results or [])

            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc_value, traceback):
                return False

            def execute(self, query, params=None):
                pass

            def fetchall(self):
                return fetchall_result if fetchall_result is not None else []

            def fetchone(self):
                return self.results.pop(0)

        class FakeConnection:
            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc_value, traceback):
                return False

            def cursor(self):
                return FakeCursor()

        monkeypatch.setattr(
            enquiries_router,
            "get_connection",
            lambda: FakeConnection()
        )

    return configure


@pytest.fixture
def correction_database(monkeypatch):

    class FakeCursor:
        def __init__(self):
            self.query = None
            self.params = None
            self.fetchone_results = [
                ("COMPLETED", "PENDING"),
                (501,)
            ]
            self.fetchone_index = 0

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_value, traceback):
            return False

        def execute(self, query, params=None):
            self.query = query
            self.params = params

        def fetchone(self):
            result = self.fetchone_results[self.fetchone_index]
            self.fetchone_index += 1
            return result

    class FakeConnection:
        def __init__(self):
            self.fake_cursor = FakeCursor()

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_value, traceback):
            return False

        def cursor(self):
            return self.fake_cursor

    fake_connection = FakeConnection()

    monkeypatch.setattr(
        extractions_router,
        "get_connection",
        lambda: fake_connection
    )

    return fake_connection.fake_cursor

# Reusable fake AI result
@pytest.fixture
def fake_ai_result():
    return SimpleNamespace(
        detected_enquiry_type="rental",
        budget_amount=1200.0,
        budget_frequency="MONTHLY",
        budget_is_approximate=False,
        viewing_preference="Next week",
        preferred_contact_method="EMAIL",
        customer_requirements=["Two-bedroom flat"],
        missing_information=["Preferred location"],
        model_dump=lambda: {
            "detected_enquiry_type": "rental",
            "budget_amount": 1200.0,
            "budget_frequency": "MONTHLY",
            "budget_is_approximate": False,
            "viewing_preference": "Next week",
            "preferred_contact_method": "EMAIL",
            "customer_requirements": ["Two-bedroom flat"],
            "missing_information": ["Preferred location"]
        }
    )


# Automatically replace the real AI service in tests using this fixture
@pytest.fixture
def mock_ai(monkeypatch, fake_ai_result):
    monkeypatch.setattr(
       enquiries_router,
        "extract_enquiry_information",
        lambda message, enquiry_type: fake_ai_result
    )
    return fake_ai_result


def test_successful_enquiry_submission(fake_database, mock_ai):

    fake_database(
        fetchone_results=[(101,), (201,), (301,)]
    )

    response = client.post(
        "/enquiries",
        json={
            "customer_name": "Daniel Brooks",
            "email": "daniel@example.com",
            "property_reference": "PROP-TEST-020",
            "enquiry_type": "rental",
            "message": "I need a two-bedroom flat with a monthly budget of £1,200."
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["customer_id"] == 101
    assert data["enquiry_id"] == 201
    assert data["extraction_id"] == 301
    assert data["ai_processing_status"] == "AWAITING_REVIEW"
    assert data["customer_match_status"] == "NEW_CUSTOMER"
    assert data["classification_status"] == "MATCH"
    assert data["requires_human_review"] is False
    assert data["extraction"]["budget_amount"] == 1200.0

def test_successful_extraction_correction(correction_database, authenticated_staff):

    fake_cursor = correction_database

    response = client.post(
        "/extractions/301/corrections",
        json={
            "corrected_budget_amount": 1500,
            "correction_reason": "The customer confirmed a higher budget."
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["message"] == "Extraction corrections saved successfully"
    assert data["review_id"] == 501
    assert data["extraction_id"] == 301
    assert data["correction_reason"] == (
        "The customer confirmed a higher budget."
    )
    assert data["reviewed_by"] == "Agent Smith"

    # Confirm that the correction was sent to the database.
    assert fake_cursor.params[0] == 301
    assert fake_cursor.params[2] == 1500

@pytest.fixture
def enquiry_retrieval_database(monkeypatch):

    class FakeColumn:
        def __init__(self, name):
            self.name = name

    class FakeCursor:
        def __init__(self, results):
            self.results = list(results)
            self.description = None

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_value, traceback):
            return False

        def execute(self, query, params=None):
            if "FROM enquiries e" in query:
                self.description = [
                    FakeColumn(name) for name in [
                        "enquiry_id", "customer_id", "property_reference",
                        "enquiry_type", "message", "enquiry_status",
                        "ai_processing_status", "customer_match_status",
                        "submitted_customer_name", "submitted_email",
                        "submitted_phone", "created_at",
                        "customer_full_name", "customer_email",
                        "customer_phone"
                    ]
                ]

            elif "FROM enquiry_extractions" in query:
                self.description = [
                    FakeColumn(name) for name in [
                        "extraction_id", "attempt_number",
                        "extraction_status", "detected_enquiry_type",
                        "classification_status", "budget_amount",
                        "budget_frequency", "budget_is_approximate",
                        "viewing_preference", "preferred_contact_method",
                        "customer_requirements", "missing_information",
                        "requires_human_review", "error_message",
                        "review_status", "reviewed_by", "reviewed_at",
                        "review_notes"
                    ]
                ]

            elif "FROM approved_enquiry_extractions" in query:
                self.description = [
                    FakeColumn(name) for name in [
                        "extraction_id", "enquiry_id",
                        "detected_enquiry_type", "budget_amount",
                        "budget_frequency", "budget_is_approximate"
                    ]
                ]

        def fetchone(self):
            return self.results.pop(0)

    class FakeConnection:
        def __init__(self, results):
            self.fake_cursor = FakeCursor(results)

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_value, traceback):
            return False

        def cursor(self):
            return self.fake_cursor

    def configure(results):
        monkeypatch.setattr(
            main,
            "get_connection",
            lambda: FakeConnection(results)
        )

    return configure

def test_staff_endpoints_require_authentication():
    response = client.get("/enquiries")

    assert response.status_code == 401

def test_health_check():

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_enquiry_requires_contact_details():

    response = client.post(
        "/enquiries",
        json={
            "customer_name": "Daniel Brooks",
            "property_reference": "PROP-TEST-010",
            "enquiry_type": "rental",
            "message": "I am looking for a two-bedroom flat."
        }
    )

    assert response.status_code == 422
    assert "At least one contact method is required" in str(
        response.json()
    )


def test_enquiry_rejects_invalid_enquiry_type():

    response = client.post(
        "/enquiries",
        json={
            "customer_name": "Daniel Brooks",
            "email": "daniel@example.com",
            "enquiry_type": "commercial",
            "message": "I am looking for a two-bedroom flat."
        }
    )

    assert response.status_code == 422


def test_enquiry_is_saved_when_ai_processing_fails(
    fake_database,
    monkeypatch
):

    fake_database(
        fetchone_results=[(101,), (201,), (301,)]
    )

    def simulate_ai_failure(message, enquiry_type):
        raise RuntimeError("Simulated AI failure")

    monkeypatch.setattr(
         enquiries_router,
        "extract_enquiry_information",
        simulate_ai_failure
    )

    response = client.post(
        "/enquiries",
        json={
            "customer_name": "Daniel Brooks",
            "email": "daniel@example.com",
            "enquiry_type": "rental",
            "message": "I need a two-bedroom flat with a monthly budget of £1,200."
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["customer_id"] == 101
    assert data["enquiry_id"] == 201
    assert data["extraction_id"] == 301
    assert data["ai_processing_status"] == "FAILED"
    assert data["customer_match_status"] == "NEW_CUSTOMER"
    assert "AI processing failed" in data["message"]


def test_customer_name_conflict_requires_manual_review(
    fake_database,
    mock_ai
):

    fake_database(
        fetchall_result=[(101, "Sarah Johnson")],
        fetchone_results=[(201,), (301,)]
    )

    response = client.post(
        "/enquiries",
        json={
            "customer_name": "Daniel Brooks",
            "email": "sarah@example.com",
            "enquiry_type": "rental",
            "message": "I need a two-bedroom flat with a monthly budget of £1,200."
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["customer_id"] is None
    assert data["enquiry_id"] == 201
    assert data["customer_match_status"] == "REVIEW_REQUIRED"
    assert data["ai_processing_status"] == "AWAITING_REVIEW"


def test_existing_customer_is_matched(fake_database, mock_ai):

    fake_database(
        fetchall_result=[(101, "Daniel Brooks")],
        fetchone_results=[(201,), (301,)]
    )

    response = client.post(
        "/enquiries",
        json={
            "customer_name": "Daniel Brooks",
            "email": "daniel@example.com",
            "enquiry_type": "rental",
            "message": "I need a two-bedroom flat with a monthly budget of £1,200."
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["customer_id"] == 101
    assert data["customer_match_status"] == "MATCHED"
    assert data["ai_processing_status"] == "AWAITING_REVIEW"


def test_conflicting_email_and_phone_matches_require_review(
    fake_database,
    mock_ai
):

    fake_database(
        fetchall_result=[
            (101, "Daniel Brooks"),
            (102, "Sarah Johnson")
        ],
        fetchone_results=[(201,), (301,)]
    )

    response = client.post(
        "/enquiries",
        json={
            "customer_name": "Daniel Brooks",
            "email": "daniel@example.com",
            "phone": "07123456789",
            "enquiry_type": "rental",
            "message": "I need a two-bedroom flat with a monthly budget of £1,200."
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["customer_id"] is None
    assert data["customer_match_status"] == "REVIEW_REQUIRED"
    assert data["ai_processing_status"] == "AWAITING_REVIEW"


def test_get_enquiry_returns_404_when_not_found(
    enquiry_retrieval_database, authenticated_staff
):

    enquiry_retrieval_database(results=[None])

    response = client.get("/enquiries/9999")

    assert response.status_code == 404
    assert response.json() == {
        "detail": "Enquiry not found."
    }

def test_get_enquiry_returns_enquiry_and_ai_extraction(
    enquiry_retrieval_database, authenticated_staff
):

    enquiry_retrieval_database(
        results=[
            (
                201, 101, "PROP-TEST-020", "rental",
                "I need a two-bedroom flat.",
                "NEW", "AWAITING_REVIEW", "NEW_CUSTOMER",
                "Daniel Brooks", "daniel@example.com", None,
                None, "Daniel Brooks", "daniel@example.com", None
            ),
            (
                301, 1, "COMPLETED", "rental", "MATCH",
                1200.0, "MONTHLY", False, "Next week", "EMAIL",
                ["Two-bedroom flat"], ["Preferred location"],
                False, None, "PENDING", None, None, None
            )
        ]
    )

    response = client.get("/enquiries/201")

    assert response.status_code == 200

    data = response.json()

    assert data["enquiry"]["enquiry_id"] == 201
    assert data["enquiry"]["customer_full_name"] == "Daniel Brooks"

    assert data["ai_extraction"]["extraction_id"] == 301
    assert data["ai_extraction"]["budget_amount"] == 1200.0
    assert data["ai_extraction"]["review_status"] == "PENDING"

    assert data["approved_information"] is None


def test_get_enquiry_returns_approved_information_separately(
    enquiry_retrieval_database, authenticated_staff
):

    enquiry_retrieval_database(
        results=[
            (
                201, 101, "PROP-TEST-020", "rental",
                "I need a two-bedroom flat.",
                "NEW", "AWAITING_REVIEW", "NEW_CUSTOMER",
                "Daniel Brooks", "daniel@example.com", None,
                None, "Daniel Brooks", "daniel@example.com", None
            ),
            (
                301, 1, "COMPLETED", "rental", "MATCH",
                1200.0, "MONTHLY", False, "Next week", "EMAIL",
                ["Two-bedroom flat"], ["Preferred location"],
                False, None, "APPROVED", "Agent Smith", None,
                "Corrected the budget after reviewing the enquiry."
            ),
            (
                301, 201, "rental", 1500.0, "MONTHLY", False
            )
        ]
    )

    response = client.get("/enquiries/201")

    assert response.status_code == 200

    data = response.json()

    # Original AI extraction remains unchanged.
    assert data["ai_extraction"]["budget_amount"] == 1200.0

    # Approved information contains the agent's correction.
    assert data["approved_information"]["budget_amount"] == 1500.0

    assert data["ai_extraction"]["review_status"] == "APPROVED"
    assert data["approved_information"]["extraction_id"] == 301


@pytest.fixture
def enquiry_listing_database(monkeypatch):

    class FakeColumn:
        def __init__(self, name):
            self.name = name

    class FakeCursor:
        def __init__(self, rows):
            self.rows = rows
            self.description = None
            self.query = None
            self.params = None

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_value, traceback):
            return False

        def execute(self, query, params=None):
            self.query = query
            self.params = params

            self.description = [
                FakeColumn(name) for name in [
                    "enquiry_id",
                    "customer_id",
                    "property_reference",
                    "enquiry_type",
                    "message",
                    "enquiry_status",
                    "ai_processing_status",
                    "customer_match_status",
                    "submitted_customer_name",
                    "submitted_email",
                    "submitted_phone",
                    "created_at",
                    "customer_full_name",
                    "extraction_id",
                    "extraction_status",
                    "review_status",
                    "classification_status"
                ]
            ]

        def fetchall(self):
            return self.rows

    class FakeConnection:
        def __init__(self, rows):
            self.fake_cursor = FakeCursor(rows)

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_value, traceback):
            return False

        def cursor(self):
            return self.fake_cursor

    def configure(rows):
        fake_connection = FakeConnection(rows)

        monkeypatch.setattr(
            main,
            "get_connection",
            lambda: fake_connection
        )

        return fake_connection.fake_cursor

    return configure


def test_list_enquiries_returns_enquiries(enquiry_listing_database, authenticated_staff):

    enquiry_listing_database(
        rows=[
            (
                201, 101, "PROP-001", "rental",
                "Looking for a two-bedroom flat.",
                "NEW", "AWAITING_REVIEW", "NEW_CUSTOMER",
                "Daniel Brooks", "daniel@example.com", None,
                None, "Daniel Brooks", 301, "COMPLETED",
                "PENDING", "MATCH"
            ),
            (
                202, 102, "PROP-002", "sales",
                "Interested in buying a house.",
                "CONTACTED", "AWAITING_REVIEW", "MATCHED",
                "Sarah Jones", "sarah@example.com", None,
                None, "Sarah Jones", 302, "COMPLETED",
                "APPROVED", "MATCH"
            )
        ]
    )

    response = client.get("/enquiries")

    assert response.status_code == 200

    data = response.json()

    assert len(data["enquiries"]) == 2
    assert data["enquiries"][0]["enquiry_id"] == 201
    assert data["enquiries"][0]["customer_full_name"] == "Daniel Brooks"
    assert data["enquiries"][1]["enquiry_type"] == "sales"

def test_list_enquiries_filters_by_type(enquiry_listing_database, authenticated_staff):

    fake_cursor = enquiry_listing_database(
        rows=[
            (
                201, 101, "PROP-001", "rental",
                "Looking for a two-bedroom flat.",
                "NEW", "AWAITING_REVIEW", "NEW_CUSTOMER",
                "Daniel Brooks", "daniel@example.com", None,
                None, "Daniel Brooks", 301, "COMPLETED",
                "PENDING", "MATCH"
            )
        ]
    )

    response = client.get("/enquiries?enquiry_type=rental")

    assert response.status_code == 200

    data = response.json()

    assert len(data["enquiries"]) == 1
    assert data["enquiries"][0]["enquiry_type"] == "rental"

    assert fake_cursor.params[0] == "rental"
    assert fake_cursor.params[1] == "rental"

def test_list_enquiries_filters_by_status(enquiry_listing_database, authenticated_staff):

    fake_cursor = enquiry_listing_database(
        rows=[
            (
                202, 102, "PROP-002", "sales",
                "Interested in buying this property.",
                "UNDER_REVIEW", "AWAITING_REVIEW", "MATCHED",
                "Michael James", "michael@example.com", None,
                None, "Michael James", 302, "COMPLETED",
                "PENDING", "MATCH"
            )
        ]
    )

    response = client.get("/enquiries?enquiry_status=UNDER_REVIEW")

    assert response.status_code == 200

    data = response.json()

    assert len(data["enquiries"]) == 1
    assert data["enquiries"][0]["enquiry_status"] == "UNDER_REVIEW"

    assert fake_cursor.params[2] == "UNDER_REVIEW"
    assert fake_cursor.params[3] == "UNDER_REVIEW"

def test_list_enquiries_filters_by_ai_processing_status(enquiry_listing_database, authenticated_staff):

    fake_cursor = enquiry_listing_database(
        rows=[
            (
                203, 103, "PROP-003", "rental",
                "Looking for a one-bedroom flat.",
                "NEW", "AWAITING_REVIEW", "NEW_CUSTOMER",
                "Emily Carter", "emily@example.com", None,
                None, "Emily Carter", 303, "COMPLETED",
                "PENDING", "MATCH"
            )
        ]
    )

    response = client.get(
        "/enquiries?ai_processing_status=AWAITING_REVIEW"
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data["enquiries"]) == 1
    assert data["enquiries"][0]["ai_processing_status"] == "AWAITING_REVIEW"

    assert fake_cursor.params[4] == "AWAITING_REVIEW"
    assert fake_cursor.params[5] == "AWAITING_REVIEW"

def test_list_enquiries_filters_by_customer_match_status(enquiry_listing_database, authenticated_staff):

    fake_cursor = enquiry_listing_database(
        rows=[
            (
                204, None, "PROP-004", "rental",
                "Interested in viewing this property.",
                "NEW", "AWAITING_REVIEW", "REVIEW_REQUIRED",
                "James Wilson", "james@example.com", None,
                None, None, 304, "COMPLETED",
                "PENDING", "MATCH"
            )
        ]
    )

    response = client.get(
        "/enquiries?customer_match_status=REVIEW_REQUIRED"
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data["enquiries"]) == 1
    assert data["enquiries"][0]["customer_match_status"] == "REVIEW_REQUIRED"

    assert fake_cursor.params[6] == "REVIEW_REQUIRED"
    assert fake_cursor.params[7] == "REVIEW_REQUIRED"

def test_list_enquiries_supports_pagination(enquiry_listing_database, authenticated_staff):

    fake_cursor = enquiry_listing_database(rows=[])

    response = client.get("/enquiries?limit=5&offset=10")

    assert response.status_code == 200

    data = response.json()

    assert data["enquiries"] == []

    assert fake_cursor.params[8] == 5
    assert fake_cursor.params[9] == 10

def test_list_enquiries_supports_combined_filters(enquiry_listing_database, authenticated_staff):

    fake_cursor = enquiry_listing_database(rows=[])

    response = client.get(
        "/enquiries"
        "?enquiry_type=rental"
        "&enquiry_status=NEW"
        "&ai_processing_status=AWAITING_REVIEW"
        "&customer_match_status=REVIEW_REQUIRED"
        "&limit=10"
        "&offset=5"
    )

    assert response.status_code == 200

    params = fake_cursor.params

    assert params[0] == "rental"
    assert params[1] == "rental"

    assert params[2] == "NEW"
    assert params[3] == "NEW"

    assert params[4] == "AWAITING_REVIEW"
    assert params[5] == "AWAITING_REVIEW"

    assert params[6] == "REVIEW_REQUIRED"
    assert params[7] == "REVIEW_REQUIRED"

    assert params[8] == 10
    assert params[9] == 5

def test_extraction_correction_requires_at_least_one_corrected_field(authenticated_staff):

    response = client.post(
        "/extractions/301/corrections",
        json={
            "correction_reason": "No correction supplied."
        }
    )

    assert response.status_code == 422

def test_extraction_correction_rejected_after_approval(correction_database, authenticated_staff):

    fake_cursor = correction_database
    fake_cursor.fetchone_results = [
        ("COMPLETED", "APPROVED")
    ]
    fake_cursor.fetchone_index = 0

    response = client.post(
        "/extractions/301/corrections",
        json={
            "corrected_budget_amount": 1500,
            "correction_reason": "The customer confirmed a higher budget."
        }
    )

    assert response.status_code == 409
    assert response.json()["detail"] == (
        "This extraction has already been reviewed."
    )

def test_extraction_correction_returns_404_when_not_found(correction_database, authenticated_staff):

    fake_cursor = correction_database
    fake_cursor.fetchone_results = [None]
    fake_cursor.fetchone_index = 0

    response = client.post(
        "/extractions/9999/corrections",
        json={
            "corrected_budget_amount": 1500,
            "correction_reason": "The customer confirmed a higher budget."
        }
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Extraction not found."