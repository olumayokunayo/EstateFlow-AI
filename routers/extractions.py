import logging
from fastapi import APIRouter, HTTPException, Depends
from auth import get_current_staff
from psycopg.types.json import Jsonb

from database import get_connection
from models.extractions import ExtractionReview, ExtractionCorrection

logger = logging.getLogger(__name__)

router = APIRouter()

@router.post("/extractions/{extraction_id}/review")
def review_extraction(
    extraction_id: int,
    review: ExtractionReview,
    current_staff: dict = Depends(get_current_staff)
):
    try:
        with get_connection() as connection:
            with connection.cursor() as cursor:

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

                if extraction_status != "COMPLETED":
                    raise HTTPException(
                        status_code=409,
                        detail="Only completed extractions can be reviewed."
                    )

                if review_status != "PENDING":
                    raise HTTPException(
                        status_code=409,
                        detail="This extraction has already been reviewed."
                    )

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
                        current_staff["full_name"],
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
                "reviewed_by": current_staff["full_name"],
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

@router.post("/extractions/{extraction_id}/corrections", status_code=201)
def correct_extraction(
    extraction_id: int,
    correction: ExtractionCorrection,
    current_staff: dict = Depends(get_current_staff)
):
    try:
        with get_connection() as connection:
            with connection.cursor() as cursor:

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

                if extraction_status != "COMPLETED":
                    raise HTTPException(
                        status_code=409,
                        detail="Only completed extractions can be corrected."
                    )

                if review_status != "PENDING":
                    raise HTTPException(
                        status_code=409,
                        detail="This extraction has already been reviewed."
                    )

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
                        corrected_enquiry_type = COALESCE(
                            EXCLUDED.corrected_enquiry_type,
                            extraction_reviews.corrected_enquiry_type
                        ),
                        corrected_budget_amount = COALESCE(
                            EXCLUDED.corrected_budget_amount,
                            extraction_reviews.corrected_budget_amount
                        ),
                        corrected_budget_frequency = COALESCE(
                            EXCLUDED.corrected_budget_frequency,
                            extraction_reviews.corrected_budget_frequency
                        ),
                        corrected_budget_is_approximate = COALESCE(
                            EXCLUDED.corrected_budget_is_approximate,
                            extraction_reviews.corrected_budget_is_approximate
                        ),
                        corrected_viewing_preference = COALESCE(
                            EXCLUDED.corrected_viewing_preference,
                            extraction_reviews.corrected_viewing_preference
                        ),
                        corrected_contact_method = COALESCE(
                            EXCLUDED.corrected_contact_method,
                            extraction_reviews.corrected_contact_method
                        ),
                        corrected_customer_requirements = COALESCE(
                            EXCLUDED.corrected_customer_requirements,
                            extraction_reviews.corrected_customer_requirements
                        ),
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
                        current_staff["full_name"]
                    )
                )

                review_id = cursor.fetchone()[0]

        return {
            "message": "Extraction corrections saved successfully",
            "review_id": review_id,
            "extraction_id": extraction_id,
            "correction_reason": correction.correction_reason,
            "reviewed_by": current_staff["full_name"]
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