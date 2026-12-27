from typing import Literal

from pydantic import BaseModel, Field, model_validator


class ExtractionReview(BaseModel):
    decision: Literal["APPROVED", "REJECTED"]
    reviewed_by: str = Field(min_length=2, max_length=100)
    review_notes: str | None = None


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