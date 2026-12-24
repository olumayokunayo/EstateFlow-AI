
import os
from typing import Literal

from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, Field


load_dotenv()

client = OpenAI()

MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")


class AIExtraction(BaseModel):
    detected_enquiry_type: Literal["rental", "sales", "unknown"]

    budget_amount: float | None
    budget_frequency: Literal[
        "MONTHLY", "WEEKLY", "TOTAL", "UNKNOWN"
    ]
    budget_is_approximate: bool | None

    viewing_preference: str | None

    preferred_contact_method: Literal[
        "EMAIL", "PHONE", "UNKNOWN"
    ]

    customer_requirements: list[str] = Field(
        description="Property requirements explicitly stated by the customer"
    )

    missing_information: list[str] = Field(
        description="Relevant information not provided by the customer"
    )


def extract_enquiry_information(
    message: str,
    selected_enquiry_type: str
) -> AIExtraction:

    response = client.responses.parse(
        model=MODEL,
        input=[
            {
                "role": "system",
                "content": """
                You are an information extraction assistant
                for an estate agency.

                Extract information only from the customer's
                original enquiry.

                Rules:
                1. Never invent information.
                2. Identify whether the customer intends to
                   rent or buy.
                3. Extract budget amount and frequency.
                4. Use UNKNOWN if budget frequency is not stated.
                5. Set budget_is_approximate to true when
                   wording includes around or approximately.
                6. Use null for missing budget amount,
                   approximate flag and viewing preference.
                7. Use UNKNOWN for an unstated contact method.
                8. Extract property requirements.
                9. List relevant missing information.
                """
            },
            {
                "role": "user",
                "content": (
                    f"Customer-selected enquiry type: "
                    f"{selected_enquiry_type}\n"
                    f"Original enquiry: {message}"
                )
            }
        ],
        text_format=AIExtraction
    )

    result = response.output_parsed

    if result is None:
        raise ValueError("AI did not return a valid extraction.")

    return result
