# EstateFlow AI — AI-Powered Property Enquiry Management

**A full-stack AI application for capturing, processing and managing property enquiries with human oversight.**

[Live Application](https://estate-flow-ai-seven.vercel.app/) · [Backend API](https://estateflow-ai-4tzj.onrender.com/) · [API Documentation](https://estateflow-ai-4tzj.onrender.com/docs) · [GitHub Repository](https://github.com/olumayokunayo/EstateFlow-AI)

## 1. Overview

EstateFlow AI is a full-stack property enquiry management application designed to help estate agencies manage prospective tenant and buyer enquiries more efficiently.

It combines a React staff dashboard, FastAPI backend, PostgreSQL database and OpenAI-powered information extraction to turn unstructured customer messages into structured, reviewable information.

The application supports the complete enquiry workflow, from customer submission to AI extraction, staff review, correction and approval.

**Core principle:** AI assists estate agents; it does not replace human judgement. Original customer submissions and AI-generated results are preserved, while approval remains under human control.

## 2. The Problem

Estate agencies often process enquiries manually, leading to:

- Inconsistent customer information.
- Time-consuming enquiry processing.
- Duplicate customer records.
- Difficulty identifying missing information.
- Inconsistent enquiry classification.
- Limited visibility of enquiry activity and progress.

EstateFlow AI addresses these challenges through centralised enquiry management and AI-assisted information processing.

## 3. Key Features

### AI-powered enquiry processing
- Extracts structured information from unstructured customer messages.
- Identifies budgets, requirements, viewing preferences and contact preferences.
- Detects missing information.
- Classifies enquiries and identifies potential classification conflicts.
- Handles AI processing failures without losing the original enquiry.

### Customer and enquiry management
- Captures prospective tenant and buyer enquiries.
- Matches customers using email and phone information.
- Identifies potential customer identity conflicts.
- Supports enquiry filtering, retrieval and pagination.
- Maintains separate customer matching, AI processing and enquiry statuses.

### Human-in-the-loop review
- Allows staff to inspect AI-generated information.
- Supports correction of extracted information.
- Records review decisions and reviewer information.
- Preserves original AI-generated results.
- Separates approved information from unreviewed extractions.

### Staff dashboard
- Protected staff access.
- Dashboard overview of enquiry activity.
- Enquiry management and detailed enquiry views.
- AI review and correction interface.
- Customer management.
- Analytics and reporting.
- Application settings.

## 4. Application Screenshots

### Public Enquiry Form
Customers can submit property enquiries through the public-facing form.

![Public Enquiry Form](docs/screenshots/public-enquiry.png)

### Staff Login
Secure authentication for estate agency staff.

![Staff Login](docs/screenshots/staff-login.png)

### Staff Dashboard
Central dashboard for monitoring enquiries and application activity.

![Staff Dashboard](docs/screenshots/staff-dashboard.png)

### Enquiry Details
View submitted enquiries alongside AI-extracted property requirements.

![Enquiry Details](docs/screenshots/enquiry-details.png)

### AI Review Workflow
Staff can inspect, correct and approve AI-generated extraction results.

![AI Review](docs/screenshots/ai-review.png)

## 5. Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React 19, TypeScript, Vite |
| Styling | Tailwind CSS |
| Data fetching | TanStack Query, Axios |
| Charts | Recharts |
| Backend | Python, FastAPI |
| Database | PostgreSQL, Supabase |
| Database driver | Psycopg |
| AI integration | OpenAI API |
| Authentication | JWT, HttpOnly cookies |
| Password security | Argon2 |
| Testing | Pytest |
| API documentation | OpenAPI, Swagger UI |
| Version control | Git, GitHub |
| Frontend hosting | Vercel |
| Backend hosting | Render |

## 6. System Architecture

```text
              CUSTOMER
                  |
                  v
        React Enquiry Interface
                  |
                  v
             FastAPI API
                  |
          Input Validation
                  |
                  v
          Customer Matching
                  |
                  v
          PostgreSQL Database
                  |
                  v
          OpenAI Integration
                  |
                  v
       Structured Information
              Extraction
                  |
                  v
       Classification & Checks
                  |
                  v
          Staff Dashboard
                  |
                  v
          Human Review
                  |
          +-------+-------+
          |               |
          v               v
      Corrections      Approval
          |               |
          +-------+-------+
                  |
                  v
         Approved Information
```

The frontend communicates with the FastAPI backend through REST endpoints. PostgreSQL stores customer, enquiry, extraction and review information.

The OpenAI integration processes enquiry messages and produces structured information for staff review.

## 7. Database Design

The application uses PostgreSQL with five principal tables:

| Table | Purpose |
|---|---|
| `customers` | Stores customer records |
| `enquiries` | Stores original customer enquiries |
| `enquiry_extractions` | Stores AI-generated extraction results |
| `extraction_reviews` | Records human corrections and review information |
| `staff_users` | Stores staff accounts and authentication information |

The separation of original enquiries, AI-generated information and human review records supports traceability and data integrity.

## 8. Authentication and Security

The staff dashboard uses authenticated access.

Implemented security features include:

- Staff login and logout.
- JWT-based authentication.
- HttpOnly authentication cookies.
- Secure cookie configuration for cross-site deployment.
- Argon2 password hashing.
- Protected staff routes.
- Environment-based configuration for sensitive credentials.

The public enquiry submission workflow is separate from the protected staff dashboard.

The application is a deployed portfolio project and should undergo further security, privacy and operational review before use with real customer information.

## 9. API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/enquiries` | Submit an enquiry |
| GET | `/enquiries` | Retrieve and filter enquiries |
| GET | `/enquiries/{id}` | Retrieve enquiry details |
| GET | `/extractions/{id}` | Retrieve AI extraction |
| GET | `/extractions/{id}/approved` | Retrieve approved extraction |
| POST | `/extractions/{id}/review` | Review an extraction |
| POST | `/extractions/{id}/corrections` | Correct extracted information |
| POST | `/auth/login` | Staff login |
| GET | `/auth/me` | Retrieve authenticated staff details |
| POST | `/auth/logout` | Staff logout |

Interactive API documentation:

https://estateflow-ai-4tzj.onrender.com/docs

## 10. Running Locally

### Prerequisites

- Python 3.12
- Node.js and npm
- PostgreSQL
- OpenAI API key

### Backend setup

Clone the repository:

```bash
git clone https://github.com/olumayokunayo/EstateFlow-AI.git
cd EstateFlow-AI
```

Create a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure your backend environment variables in `.env`:

```env
DATABASE_URL=your_database_connection_string
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=gpt-4o-mini
JWT_SECRET_KEY=your_secret_key
COOKIE_SECURE=false
FRONTEND_ORIGINS=http://localhost:5173
```

Start the backend:

```bash
uvicorn main:app --reload
```

Backend runs at:

`http://127.0.0.1:8000`

### Frontend setup

Open another terminal:

```bash
cd EstateFlow-Frontend
npm install
```

Create a `.env` file:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

Start the frontend:

```bash
npm run dev
```

Frontend runs at:

`http://localhost:5173`

**Important:** Use your own credentials and environment variables. Never commit `.env` files, database passwords, API keys or JWT secrets to GitHub.

## 11. Testing

The backend uses Pytest for automated testing.

Run:

```bash
pytest -v
```

The test suite covers enquiry submission, validation, customer matching, AI processing failures, extraction corrections and review workflows.

The frontend includes build and TypeScript validation scripts:

```bash
cd EstateFlow-Frontend
npm run typecheck
npm run build
```

## 12. Deployment

The application is deployed using three hosted services:

| Component | Platform |
|---|---|
| Frontend | Vercel |
| Backend API | Render |
| PostgreSQL database | Supabase |

Production frontend:

https://estate-flow-ai-seven.vercel.app/

Backend health endpoint:

https://estateflow-ai-4tzj.onrender.com/health

## 13. Future Improvements

Potential future enhancements include:

- Automated enquiry response suggestions.
- Email notification integration.
- Viewing appointment coordination.
- More comprehensive audit logging.
- Additional integration and end-to-end tests.
- Enhanced role-based permissions.
- Operational monitoring and error reporting.

## 14. What This Project Demonstrates

EstateFlow AI demonstrates practical experience in:

- Full-stack application development.
- REST API design and implementation.
- Relational database design.
- AI integration and structured information extraction.
- Human-in-the-loop AI workflows.
- Authentication and protected application routes.
- Data validation and error handling.
- Cloud deployment and environment configuration.
- Testing and software documentation.

**EstateFlow AI explores how AI can support real-world business processes while preserving human oversight, data integrity and accountability.**