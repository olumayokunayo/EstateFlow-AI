import logging
from typing import Literal
from ai_service import extract_enquiry_information
from pydantic import BaseModel, Field, EmailStr, model_validator
from database import get_connection
from fastapi import FastAPI, HTTPException
from psycopg.types.json import Jsonb

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EnquirySubmission(BaseModel):
    customer_name: str = Field(min_length=2)
    email: EmailStr | None = None
    phone: str | None = None
    property_reference: str | None = None
    enquiry_type: Literal["rental", "sales"]
    message: str = Field(min_length=10)

    @model_validator(mode="after")
    def validate_contact_details(self):
        if not self.email and not self.phone:
            raise ValueError("At least one contact method is required")

        return self


class ExtractionReview(BaseModel):
    decision: Literal["APPROVED", "REJECTED"]
    reviewed_by: str = Field(min_length=2, max_length=100)
    review_notes: str | None = None

def determine_classification_status(
    selected_type: str,
    detected_type: str
) -> str:

    if detected_type == "unknown":
        return "UNCERTAIN"

    if selected_type == detected_type:
        return "MATCH"

    return "CONFLICT"


app = FastAPI(
    title="EstateFlow AI",
    description="AI-powered property enquiry management system",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to EstateFlow AI",
        "status": "Backend is running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


@app.post("/enquiries", status_code=201)
def submit_enquiry(enquiry: EnquirySubmission):
    try:
        email = str(enquiry.email).strip().lower() if enquiry.email else None
        phone = "".join(enquiry.phone.split()) if enquiry.phone else None

        customer_id = None
        customer_match_status = "REVIEW_REQUIRED"

        # PHASE A: Save the customer, original enquiry and extraction attempt.
        with get_connection() as connection:
            with connection.cursor() as cursor:

                cursor.execute(
                    """
                    SELECT customer_id, full_name
                    FROM customers
                    WHERE (CAST(%s AS VARCHAR) IS NOT NULL AND LOWER(email) = %s)
                    OR (CAST(%s AS VARCHAR) IS NOT NULL AND phone = %s);
                    """,
                    (email, email, phone, phone)
                )

                matches = cursor.fetchall()

                if len(matches) == 1:
                    existing_customer_id, existing_name = matches[0]

                    if existing_name.strip().casefold() == enquiry.customer_name.strip().casefold():
                        customer_id = existing_customer_id
                        customer_match_status = "MATCHED"

                elif len(matches) == 0:
                    cursor.execute(
                        """
                        INSERT INTO customers (full_name, email, phone)
                        VALUES (%s, %s, %s)
                        ON CONFLICT DO NOTHING
                        RETURNING customer_id;
                        """,
                        (enquiry.customer_name.strip(), email, phone)
                    )

                    result = cursor.fetchone()

                    if result:
                        customer_id = result[0]
                        customer_match_status = "NEW_CUSTOMER"

                cursor.execute(
                    """
                    INSERT INTO enquiries (
                        customer_id,
                        property_reference,
                        enquiry_type,
                        message,
                        submitted_customer_name,
                        submitted_email,
                        submitted_phone,
                        customer_match_status
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    RETURNING enquiry_id;
                    """,
                    (
                        customer_id,
                        enquiry.property_reference,
                        enquiry.enquiry_type,
                        enquiry.message,
                        enquiry.customer_name.strip(),
                        email,
                        phone,
                        customer_match_status
                    )
                )

                enquiry_id = cursor.fetchone()[0]

                cursor.execute(
                    """
                    INSERT INTO enquiry_extractions (
                        enquiry_id,
                        attempt_number,
                        extraction_status
                    )
                    VALUES (%s, %s, %s)
                    RETURNING extraction_id;
                    """,
                    (enquiry_id, 1, "PENDING")
                )

                extraction_id = cursor.fetchone()[0]

        # PHASE B: Process the saved enquiry using AI.
        try:
            with get_connection() as connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        UPDATE enquiries
                        SET ai_processing_status = 'PROCESSING'
                        WHERE enquiry_id = %s;
                        """,
                        (enquiry_id,)
                    )

                    cursor.execute(
                        """
                        UPDATE enquiry_extractions
                        SET extraction_status = 'PROCESSING'
                        WHERE extraction_id = %s;
                        """,
                        (extraction_id,)
                    )

            ai_result = extract_enquiry_information(
                enquiry.message,
                enquiry.enquiry_type
            )

            classification_status = determine_classification_status(
                enquiry.enquiry_type,
                ai_result.detected_enquiry_type
            )

            requires_human_review = classification_status != "MATCH"

            with get_connection() as connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        UPDATE enquiry_extractions
                        SET
                            extraction_status = 'COMPLETED',
                            detected_enquiry_type = %s,
                            classification_status = %s,
                            budget_amount = %s,
                            budget_frequency = %s,
                            budget_is_approximate = %s,
                            viewing_preference = %s,
                            preferred_contact_method = %s,
                            customer_requirements = %s,
                            missing_information = %s,
                            requires_human_review = %s
                        WHERE extraction_id = %s;
                        """,
                        (
                            ai_result.detected_enquiry_type,
                            classification_status,
                            ai_result.budget_amount,
                            ai_result.budget_frequency,
                            ai_result.budget_is_approximate,
                            ai_result.viewing_preference,
                            ai_result.preferred_contact_method,
                            Jsonb(ai_result.customer_requirements),
                            Jsonb(ai_result.missing_information),
                            requires_human_review,
                            extraction_id
                        )
                    )

                    cursor.execute(
                        """
                        UPDATE enquiries
                        SET ai_processing_status = 'AWAITING_REVIEW'
                        WHERE enquiry_id = %s;
                        """,
                        (enquiry_id,)
                    )

            return {
                "message": "Enquiry saved and AI processing completed",
                "customer_id": customer_id,
                "enquiry_id": enquiry_id,
                "extraction_id": extraction_id,
                "attempt_number": 1,
                "enquiry_status": "NEW",
                "ai_processing_status": "AWAITING_REVIEW",
                "customer_match_status": customer_match_status,
                "classification_status": classification_status,
                "requires_human_review": requires_human_review,
                "extraction": ai_result.model_dump()
            }

        except Exception:
            logger.exception(
                "AI processing failed for enquiry_id=%s",
                enquiry_id
            )

            with get_connection() as connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        UPDATE enquiry_extractions
                        SET
                            extraction_status = 'FAILED',
                            error_message = 'AI processing failed'
                        WHERE extraction_id = %s;
                        """,
                        (extraction_id,)
                    )

                    cursor.execute(
                        """
                        UPDATE enquiries
                        SET ai_processing_status = 'FAILED'
                        WHERE enquiry_id = %s;
                        """,
                        (enquiry_id,)
                    )

            return {
                "message": "Enquiry saved, but AI processing failed. Manual review is required.",
                "customer_id": customer_id,
                "enquiry_id": enquiry_id,
                "extraction_id": extraction_id,
                "attempt_number": 1,
                "enquiry_status": "NEW",
                "ai_processing_status": "FAILED",
                "customer_match_status": customer_match_status
            }

    except Exception:
        logger.exception("Enquiry submission failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to save or process enquiry."
        )


@app.post("/extractions/{extraction_id}/review")
def review_extraction(
    extraction_id: int,
    review: ExtractionReview
):
    try:
        with get_connection() as connection:
            with connection.cursor() as cursor:

                # Check whether the extraction exists
                cursor.execute(
                    """
                SELECT
                    extraction_status,
                    review_status,
                    EXISTS (
                        SELECT 1
                        FROM extraction_reviews
                        WHERE extraction_reviews.extraction_id =
                            enquiry_extractions.extraction_id
                    ) AS has_corrections
                FROM enquiry_extractions
                WHERE extraction_id = %s;
                    """,
                    (extraction_id,)
                )

                extraction = cursor.fetchone()

                if extraction is None:
                    raise HTTPException(
                        status_code=404,
                        detail="Extraction not found."
                    )

                extraction_status, review_status, has_corrections = extraction
                # Only completed extractions can be reviewed
                if extraction_status != "COMPLETED":
                    raise HTTPException(
                        status_code=409,
                        detail="Only completed extractions can be reviewed."
                    )

                # Prevent repeat decisions
                if review_status != "PENDING":
                    raise HTTPException(
                        status_code=409,
                        detail="This extraction has already been reviewed."
                    )

                # Record the agent's decision
                cursor.execute(
                    """
                    UPDATE enquiry_extractions
                    SET
                        review_status = %s,
                        reviewed_by = %s,
                        reviewed_at = CURRENT_TIMESTAMP,
                        review_notes = %s
                    WHERE extraction_id = %s
                    AND review_status = 'PENDING';
                    """,
                    (
                        review.decision,
                        review.reviewed_by.strip(),
                        review.review_notes,
                        extraction_id
                    )
                )

                if cursor.rowcount != 1:
                    raise HTTPException(
                        status_code=409,
                        detail="The extraction review could not be completed."
                    )

            return {
                    "message": "Extraction review recorded successfully",
                    "extraction_id": extraction_id,
                    "review_status": review.decision,
                    "review_type": (
                        "CORRECTED_INFORMATION"
                        if has_corrections
                        else "ORIGINAL_AI_EXTRACTION"
                    ),
                    "has_corrections": has_corrections,
                    "reviewed_by": review.reviewed_by,
                    "review_notes": review.review_notes
        }
    except HTTPException:
        raise

    except Exception:
        logger.exception(
            "Extraction review failed for extraction_id=%s",
            extraction_id
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to record extraction review."
        )

class ExtractionCorrection(BaseModel):
    corrected_enquiry_type: Literal["rental", "sales"] | None = None

    corrected_budget_amount: float | None = Field(default=None, ge=0)

    corrected_budget_frequency: Literal[
        "MONTHLY", "WEEKLY", "TOTAL", "UNKNOWN"
    ] | None = None

    corrected_budget_is_approximate: bool | None = None

    corrected_viewing_preference: str | None = None

    corrected_contact_method: Literal[
        "EMAIL", "PHONE", "UNKNOWN"
    ] | None = None

    corrected_customer_requirements: list[str] | None = None

    correction_reason: str = Field(min_length=5)
    reviewed_by: str = Field(min_length=2, max_length=100)

    @model_validator(mode="after")
    def validate_corrections(self):
        correction_fields = [
            self.corrected_enquiry_type,
            self.corrected_budget_amount,
            self.corrected_budget_frequency,
            self.corrected_budget_is_approximate,
            self.corrected_viewing_preference,
            self.corrected_contact_method,
            self.corrected_customer_requirements
        ]

        if all(value is None for value in correction_fields):
            raise ValueError("At least one correction must be provided")

        return self


@app.post("/extractions/{extraction_id}/corrections", status_code=201)
def correct_extraction(
    extraction_id: int,
    correction: ExtractionCorrection
):
    try:
        with get_connection() as connection:
            with connection.cursor() as cursor:

                # 1. Retrieve the existing extraction
                cursor.execute(
                    """
                    SELECT extraction_status, review_status
                    FROM enquiry_extractions
                    WHERE extraction_id = %s;
                    """,
                    (extraction_id,)
                )

                extraction = cursor.fetchone()

                if extraction is None:
                    raise HTTPException(
                        status_code=404,
                        detail="Extraction not found."
                    )

                extraction_status, review_status = extraction

                # 2. Only completed extractions can be corrected
                if extraction_status != "COMPLETED":
                    raise HTTPException(
                        status_code=409,
                        detail="Only completed extractions can be corrected."
                    )

                # 3. Prevent corrections after a final decision
                if review_status != "PENDING":
                    raise HTTPException(
                        status_code=409,
                        detail="This extraction has already been reviewed."
                    )

                # 4. Save the agent's corrections separately
                cursor.execute(
                    """
                INSERT INTO extraction_reviews (
                        extraction_id,
                        corrected_enquiry_type,
                        corrected_budget_amount,
                        corrected_budget_frequency,
                        corrected_budget_is_approximate,
                        corrected_viewing_preference,
                        corrected_contact_method,
                        corrected_customer_requirements,
                        correction_reason,
                        reviewed_by
                    )
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)

                ON CONFLICT (extraction_id)
                DO UPDATE SET
                        corrected_enquiry_type = EXCLUDED.corrected_enquiry_type,
                        corrected_budget_amount = EXCLUDED.corrected_budget_amount,
                        corrected_budget_frequency = EXCLUDED.corrected_budget_frequency,
                        corrected_budget_is_approximate = EXCLUDED.corrected_budget_is_approximate,
                        corrected_viewing_preference = EXCLUDED.corrected_viewing_preference,
                        corrected_contact_method = EXCLUDED.corrected_contact_method,
                        corrected_customer_requirements = EXCLUDED.corrected_customer_requirements,
                        correction_reason = EXCLUDED.correction_reason,
                        reviewed_by = EXCLUDED.reviewed_by

                RETURNING review_id;
                    """,
                    (
                        extraction_id,
                        correction.corrected_enquiry_type,
                        correction.corrected_budget_amount,
                        correction.corrected_budget_frequency,
                        correction.corrected_budget_is_approximate,
                        correction.corrected_viewing_preference,
                        correction.corrected_contact_method,
                        Jsonb(correction.corrected_customer_requirements)
                        if correction.corrected_customer_requirements is not None
                        else None,
                        correction.correction_reason,
                        correction.reviewed_by.strip()
                    )
                )

                review_id = cursor.fetchone()[0]

        return {
            "message": "Extraction corrections saved successfully",
            "review_id": review_id,
            "extraction_id": extraction_id,
            "correction_reason": correction.correction_reason,
            "reviewed_by": correction.reviewed_by
        }

    except HTTPException:
        raise

    except Exception:
        logger.exception(
            "Extraction correction failed for extraction_id=%s",
            extraction_id
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to save extraction corrections."
        )

@app.get("/extractions/{extraction_id}/approved")
def get_approved_extraction(extraction_id: int):
    try:
        with get_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT *
                    FROM approved_enquiry_extractions
                    WHERE extraction_id = %s;
                    """,
                    (extraction_id,)
                )

                extraction = cursor.fetchone()

                if extraction is None:
                    raise HTTPException(
                        status_code=404,
                        detail="Approved extraction not found."
                    )

                columns = [
                    description.name
                    for description in cursor.description
                ]

                return dict(zip(columns, extraction))

    except HTTPException:
        raise

    except Exception:
        logger.exception(
            "Failed to retrieve approved extraction %s",
            extraction_id
        )
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve approved extraction."
        )

@app.get("/extractions/{extraction_id}")
def get_extraction(extraction_id: int):
    try:
        with get_connection() as connection:
            with connection.cursor() as cursor:

                cursor.execute(
                    """
                    SELECT
                        e.extraction_id,
                        e.enquiry_id,
                        e.attempt_number,
                        e.extraction_status,
                        e.detected_enquiry_type,
                        e.classification_status,
                        e.budget_amount,
                        e.budget_frequency,
                        e.budget_is_approximate,
                        e.viewing_preference,
                        e.preferred_contact_method,
                        e.customer_requirements,
                        e.missing_information,
                        e.requires_human_review,
                        e.error_message,
                        e.review_status,
                        e.reviewed_by,
                        e.reviewed_at,
                        e.review_notes,
                        e.created_at,

                        r.review_id,
                        r.corrected_enquiry_type,
                        r.corrected_budget_amount,
                        r.corrected_budget_frequency,
                        r.corrected_budget_is_approximate,
                        r.corrected_viewing_preference,
                        r.corrected_contact_method,
                        r.corrected_customer_requirements,
                        r.correction_reason,
                        r.reviewed_by AS correction_reviewed_by,
                        r.created_at AS correction_created_at

                    FROM enquiry_extractions e

                    LEFT JOIN extraction_reviews r
                        ON e.extraction_id = r.extraction_id

                    WHERE e.extraction_id = %s;
                    """,
                    (extraction_id,)
                )

                extraction = cursor.fetchone()

                if extraction is None:
                    raise HTTPException(
                        status_code=404,
                        detail="Extraction not found."
                    )

                columns = [
                    description.name
                    for description in cursor.description
                ]

                extraction_data = dict(
                    zip(columns, extraction)
                )

        return {
            "extraction": extraction_data
        }

    except HTTPException:
        raise

    except Exception:
        logger.exception(
            "Failed to retrieve extraction_id=%s",
            extraction_id
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve extraction."
        )



@app.get("/enquiries/{enquiry_id}")
def get_enquiry(enquiry_id: int):

    try:
        with get_connection() as connection:
            with connection.cursor() as cursor:

                # Retrieve enquiry and customer information
                cursor.execute(
                    """
                    SELECT
                        e.enquiry_id,
                        e.customer_id,
                        e.property_reference,
                        e.enquiry_type,
                        e.message,
                        e.enquiry_status,
                        e.ai_processing_status,
                        e.customer_match_status,
                        e.submitted_customer_name,
                        e.submitted_email,
                        e.submitted_phone,
                        e.created_at,

                        c.full_name AS customer_full_name,
                        c.email AS customer_email,
                        c.phone AS customer_phone

                    FROM enquiries e

                    LEFT JOIN customers c
                        ON e.customer_id = c.customer_id

                    WHERE e.enquiry_id = %s;
                    """,
                    (enquiry_id,)
                )

                enquiry = cursor.fetchone()

                if enquiry is None:
                    raise HTTPException(
                        status_code=404,
                        detail="Enquiry not found."
                    )

                columns = [
                    description.name
                    for description in cursor.description
                ]

                enquiry_data = dict(zip(columns, enquiry))

                # Retrieve the latest AI extraction
                cursor.execute(
                    """
                    SELECT
                        extraction_id,
                        attempt_number,
                        extraction_status,
                        detected_enquiry_type,
                        classification_status,
                        budget_amount,
                        budget_frequency,
                        budget_is_approximate,
                        viewing_preference,
                        preferred_contact_method,
                        customer_requirements,
                        missing_information,
                        requires_human_review,
                        error_message,
                        review_status,
                        reviewed_by,
                        reviewed_at,
                        review_notes

                    FROM enquiry_extractions

                    WHERE enquiry_id = %s

                    ORDER BY attempt_number DESC
                    LIMIT 1;
                    """,
                    (enquiry_id,)
                )

                extraction = cursor.fetchone()

                ai_extraction = None
                approved_information = None

                if extraction is not None:

                    extraction_columns = [
                        description.name
                        for description in cursor.description
                    ]

                    ai_extraction = dict(
                        zip(extraction_columns, extraction)
                    )

                    # Retrieve final information only if approved
                    if ai_extraction["review_status"] == "APPROVED":

                        cursor.execute(
                            """
                            SELECT *
                            FROM approved_enquiry_extractions
                            WHERE extraction_id = %s;
                            """,
                            (ai_extraction["extraction_id"],)
                        )

                        approved = cursor.fetchone()

                        if approved is not None:
                            approved_columns = [
                                description.name
                                for description in cursor.description
                            ]

                            approved_information = dict(
                                zip(approved_columns, approved)
                            )

        return {
            "enquiry": enquiry_data,
            "ai_extraction": ai_extraction,
            "approved_information": approved_information
        }

    except HTTPException:
        raise

    except Exception:
        logger.exception(
            "Failed to retrieve enquiry_id=%s",
            enquiry_id
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve enquiry."
        )

@app.get("/enquiries")
def list_enquiries(
    enquiry_type: Literal["rental", "sales"] | None = None,
    enquiry_status: str | None = None,
    ai_processing_status: str | None = None,
    customer_match_status: str | None = None,
    limit: int = 20,
    offset: int = 0
):

    if limit < 1 or limit > 100:
        raise HTTPException(
            status_code=422,
            detail="Limit must be between 1 and 100."
        )

    if offset < 0:
        raise HTTPException(
            status_code=422,
            detail="Offset cannot be negative."
        )

    try:
        with get_connection() as connection:
            with connection.cursor() as cursor:

                cursor.execute(
                    """
                    SELECT
                        e.enquiry_id,
                        e.customer_id,
                        e.property_reference,
                        e.enquiry_type,
                        e.message,
                        e.enquiry_status,
                        e.ai_processing_status,
                        e.customer_match_status,
                        e.submitted_customer_name,
                        e.submitted_email,
                        e.submitted_phone,
                        e.created_at,

                        c.full_name AS customer_full_name,

                        x.extraction_id,
                        x.extraction_status,
                        x.review_status,
                        x.classification_status

                    FROM enquiries e

                    LEFT JOIN customers c
                        ON e.customer_id = c.customer_id

                    LEFT JOIN LATERAL (
                        SELECT
                            extraction_id,
                            extraction_status,
                            review_status,
                            classification_status
                        FROM enquiry_extractions
                        WHERE enquiry_id = e.enquiry_id
                        ORDER BY attempt_number DESC
                        LIMIT 1
                    ) x ON TRUE

                    WHERE
                        (%s::varchar IS NULL OR e.enquiry_type = %s)
                        AND
                        (%s::varchar IS NULL OR e.enquiry_status = %s)
                        AND
                        (%s::varchar IS NULL OR e.ai_processing_status = %s)
                        AND
                        (%s::varchar IS NULL OR e.customer_match_status = %s)

                    ORDER BY e.created_at DESC

                    LIMIT %s OFFSET %s;
                    """,
                    (
                        enquiry_type, enquiry_type,
                        enquiry_status, enquiry_status,
                        ai_processing_status, ai_processing_status,
                        customer_match_status, customer_match_status,
                        limit, offset
                    )
                )

                rows = cursor.fetchall()

                columns = [
                    description.name
                    for description in cursor.description
                ]

                enquiries = [
                    dict(zip(columns, row))
                    for row in rows
                ]

        return {
            "total_returned": len(enquiries),
            "limit": limit,
            "offset": offset,
            "enquiries": enquiries
        }

    except Exception:
        logger.exception("Failed to retrieve enquiries")

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve enquiries."
        )