import logging
from typing import Literal

from fastapi import APIRouter, HTTPException
from psycopg.types.json import Jsonb

from ai_service import extract_enquiry_information
from database import get_connection
from models.enquiries import EnquirySubmission

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/enquiries", status_code=201)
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

            classification_status = (
                "UNCERTAIN"
                if ai_result.detected_enquiry_type == "unknown"
                else (
                    "MATCH"
                    if enquiry.enquiry_type == ai_result.detected_enquiry_type
                    else "CONFLICT"
                )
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
