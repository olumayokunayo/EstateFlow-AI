# EstateFlow AI – AI Property Enquiry Management System

**Status:** Backend MVP implemented  
**Version:** 0.1.0

## 1. Project Overview

EstateFlow AI is an AI-powered property enquiry management backend designed to help estate agencies capture, organise and process prospective tenant and buyer enquiries.

The application combines structured enquiry submission, customer matching, AI-powered information extraction and human review workflows.

Its central design principle is that AI assists estate agents but does not replace human judgement. Original customer submissions are preserved, extracted information can be corrected, and approval remains a separate human-controlled step.

## 2. Business Problem

Estate agencies often manage property enquiries manually, creating challenges such as:

- Inconsistent customer information.
- Duplicate customer records.
- Time-consuming enquiry processing.
- Delayed responses to prospective customers.
- Difficulty identifying missing or conflicting information.
- Limited visibility of enquiry progress.

**Proposed solution:** A centralised system that captures enquiries, identifies potential existing customers, extracts relevant information using AI and supports agent review.

## 3. Project Objectives

- Capture rental and sales enquiries through an API.
- Validate customer information.
- Match enquiries against existing customer records.
- Extract structured information from unstructured messages using AI.
- Identify inconsistencies between customer-selected and AI-detected enquiry types.
- Allow human review and correction of AI-generated information.
- Preserve original customer submissions.
- Maintain separate business, AI-processing and customer-matching statuses.

## 4. Users and Stakeholders

| Stakeholder | Responsibility |
|---|---|
| Prospective tenants | Submit rental enquiries |
| Prospective buyers | Submit sales enquiries |
| Estate agents | Review and manage enquiries |
| Agency management | Monitor enquiry activity |
| IT administrators | Maintain the application |

## 5. Core Functional Requirements

| ID | Requirement |
|---|---|
| FR01 | Accept property enquiries through an API. |
| FR02 | Validate mandatory customer information. |
| FR03 | Support rental and sales enquiries. |
| FR04 | Preserve original enquiries before AI processing. |
| FR05 | Extract structured information using AI. |
| FR06 | Match customers using email or phone. |
| FR07 | Flag conflicting customer information for review. |
| FR08 | Identify inconsistencies in enquiry classification. |
| FR09 | Allow agents to review AI extractions. |
| FR10 | Allow corrections while preserving original AI results. |
| FR11 | Retrieve and filter enquiries. |
| FR12 | Retrieve approved extraction information separately. |

## 6. Key Business Rules

- Customers must provide their name and at least one contact method: email or phone.
- Property reference is optional.
- Original enquiry information must be preserved.
- Customer matching uses email or phone where identity details are consistent.
- Conflicting customer matches require human review.
- Customer records must not be merged based on name alone.
- AI must not overwrite the customer's selected enquiry type.
- Classification mismatches and uncertainty must be flagged.
- AI processing failure must not result in the original enquiry being lost.
- Human review is required before extracted information is treated as approved.
- Corrections must preserve the original AI-generated information.

## 7. Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| Database | PostgreSQL |
| Database driver | Psycopg |
| AI integration | OpenAI API |
| Data validation | Pydantic |
| Testing | Pytest |
| API documentation | Swagger UI / OpenAPI |
| Version control | Git, GitHub |
| Frontend | Planned: React, TypeScript, Tailwind CSS |

## 8. System Architecture

```text
Prospective Tenant / Buyer
          |
          v
    Enquiry Submission
          |
          v
     FastAPI Backend
          |
          v
  Input Validation
          |
          v
 Customer Matching
          |
          v
   PostgreSQL Database
          |
          v
   AI Information Extraction
          |
          v
 Classification & Review Checks
          |
          v
   Human Review Workflow
          |
          v
 Corrections / Approval
          |
          v
 Approved Extraction Information
```

The backend separates original enquiry data, AI-generated information and human corrections to support traceability and human oversight.

## 9. Database Design

The PostgreSQL database contains the following principal tables:

**Customers**
- customer_id
- full_name
- email
- phone
- created_at

**Enquiries**
- enquiry_id
- customer_id
- property_reference
- enquiry_type
- message
- enquiry_status
- ai_processing_status
- customer_match_status
- submitted customer details
- created_at

**Enquiry Extractions**
- extraction_id
- enquiry_id
- attempt_number
- extraction_status
- detected_enquiry_type
- classification_status
- budget information
- viewing preference
- preferred contact method
- customer requirements
- missing information
- requires_human_review
- review_status
- reviewed_by
- reviewed_at

**Extraction Reviews**
- review_id
- extraction_id
- corrected extraction fields
- correction_reason
- reviewed_by
- created_at

An approved extraction view combines original AI-generated values with available human corrections.

## 10. Status Management

The application separates three independent processes.

**Enquiry Status**
- `NEW`
- `UNDER_REVIEW`
- `AWAITING_INFORMATION`
- `CONTACTED`
- `VIEWING_ARRANGED`
- `CLOSED`

**AI Processing Status**
- `PENDING`
- `PROCESSING`
- `AWAITING_REVIEW`
- `FAILED`

**Customer Match Status**
- `NOT_CHECKED`
- `NEW_CUSTOMER`
- `MATCHED`
- `REVIEW_REQUIRED`

**Extraction Review Status**
- `PENDING`
- `APPROVED`
- `REJECTED`

This separation prevents AI processing progress from being confused with the operational progress of an enquiry or the outcome of human review.

## 11. API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/enquiries` | Submit a property enquiry |
| GET | `/enquiries` | Retrieve enquiries with filtering and pagination |
| GET | `/enquiries/{enquiry_id}` | Retrieve an enquiry and its extraction information |
| GET | `/extractions/{extraction_id}` | Retrieve extraction information |
| GET | `/extractions/{extraction_id}/approved` | Retrieve approved extraction information |
| POST | `/extractions/{extraction_id}/review` | Record an extraction review decision |
| POST | `/extractions/{extraction_id}/corrections` | Submit corrections to extracted information |

Interactive API documentation is available through:

`http://127.0.0.1:8000/docs`

## 12. Running the Application Locally

### Prerequisites

- Python 3.12
- PostgreSQL
- An OpenAI API key

### Installation

Clone the repository:

```bash
git clone https://github.com/olumayokunayo/EstateFlow-AI.git
cd EstateFlow-AI
```

Create and activate a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure the required environment variables in a local `.env` file:

```env
OPENAI_API_KEY=your_api_key
OPENAI_MODEL=gpt-4o-mini
```

Ensure PostgreSQL is running and the database connection in `database.py` matches your local database configuration.

Start the API:

```bash
uvicorn main:app --reload
```

Open the interactive documentation:

`http://127.0.0.1:8000/docs`

## 13. Testing

The project uses Pytest for automated testing.

Run the test suite:

```bash
pytest -v
```

**Current test result: 22 passed.**

The existing tests cover:

- Enquiry submission and validation.
- AI processing failure handling.
- Customer matching and identity conflicts.
- Enquiry retrieval and filtering.
- Pagination.
- Extraction correction validation.
- Review-related correction restrictions.

## 14. Security and Current Limitations

The current implementation is a backend MVP and is not yet production-ready.

Outstanding work includes:

- Authentication and role-based authorisation.
- Deriving reviewer identity from authenticated sessions rather than trusting request-supplied identity.
- Production database configuration and migration management.
- Further security and privacy controls for customer information.
- A frontend agent dashboard.
- AI response suggestions.
- Additional integration and end-to-end testing.

Agent review endpoints currently do not enforce authenticated user identities. This must be addressed before production use.

## 15. Development Roadmap

1. Complete and document the backend MVP.
2. Build the agent dashboard.
3. Implement authentication and role-based access.
4. Extend AI-assisted response workflows.
5. Improve auditability and operational monitoring.
6. Add integration and end-to-end testing.
7. Explore viewing coordination and workflow automation.

## 16. Project Objective

EstateFlow AI demonstrates practical application of backend development, relational database design, API development, AI integration, business process modelling and human-in-the-loop AI governance.

The project aims to show how AI can improve operational workflows while maintaining data integrity, transparency and meaningful human oversight.
