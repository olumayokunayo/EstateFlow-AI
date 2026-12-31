import logging
import os
from typing import Literal
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from database import get_connection
from routers.enquiries import router as enquiries_router
from auth import router as auth_router, get_current_staff
from routers import extractions as extractions_router

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)



app = FastAPI(
    title="EstateFlow AI",
    description="AI-powered property enquiry management system",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        origin.strip().rstrip("/")
        for origin in os.getenv(
            "FRONTEND_ORIGINS",
            "http://localhost:5173,http://127.0.0.1:5173",
        ).split(",")
        if origin.strip()
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



app.include_router(enquiries_router)
app.include_router(extractions_router.router)
app.include_router(auth_router)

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



@app.get("/extractions/{extraction_id}/approved")
def get_approved_extraction(
    extraction_id: int,
    current_staff: dict = Depends(get_current_staff)
):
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
def get_extraction(
    extraction_id: int,
    current_staff: dict = Depends(get_current_staff)
):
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

                extraction_data = dict(zip(columns, extraction))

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
def get_enquiry(
    enquiry_id: int,
    current_staff: dict = Depends(get_current_staff)
):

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
                                zip(approved_columns, approved))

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
    offset: int = 0,
    current_staff: dict = Depends(get_current_staff)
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
