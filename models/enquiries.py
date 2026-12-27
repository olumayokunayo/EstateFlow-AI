from typing import Literal

from pydantic import BaseModel, EmailStr, Field, model_validator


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