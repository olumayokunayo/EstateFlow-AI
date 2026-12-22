from typing import Literal
from pydantic import BaseModel, Field, EmailStr, model_validator
from database import get_connection
from fastapi import FastAPI, HTTPException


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
        # Normalise contact details before matching
        email = str(enquiry.email).strip().lower() if enquiry.email else None
        phone = "".join(enquiry.phone.split()) if enquiry.phone else None

        customer_id = None
        customer_match_status = "REVIEW_REQUIRED"

        with get_connection() as connection:
            with connection.cursor() as cursor:

                # Find existing customers using email or phone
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

                    # Only reuse the record if the name is consistent
                    if existing_name.strip().casefold() == enquiry.customer_name.strip().casefold():
                        customer_id = existing_customer_id
                        customer_match_status = "MATCHED"

                elif len(matches) == 0:
                    # No existing customer: attempt to create one
                    cursor.execute(
                        """
                        INSERT INTO customers (full_name, email, phone)
                        VALUES (%s, %s, %s)
                        ON CONFLICT DO NOTHING
                        RETURNING customer_id;
                        """,
                        (
                            enquiry.customer_name.strip(),
                            email,
                            phone
                        )
                    )

                    result = cursor.fetchone()

                    if result:
                        customer_id = result[0]
                        customer_match_status = "NEW_CUSTOMER"

                # If multiple records match, or the name conflicts,
                # leave customer_id NULL for human review.

                # Save the original enquiry regardless of matching outcome.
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

        return {
            "message": "Enquiry saved successfully",
            "customer_id": customer_id,
            "enquiry_id": enquiry_id,
            "enquiry_status": "NEW",
            "ai_processing_status": "PENDING",
            "customer_match_status": customer_match_status
        }

    except Exception as error:
        print("DATABASE ERROR:", repr(error))

        raise HTTPException(
            status_code=500,
            detail="Unable to save enquiry. Please check the server logs."
        )
