# EstateFlow AI — System Architecture

## 1. Overview

EstateFlow AI is a full-stack AI-powered property enquiry management application designed to help estate agency staff process, organise and review customer enquiries.

The application uses a React frontend, FastAPI backend, PostgreSQL database and OpenAI-powered information extraction.

## 2. Architecture Diagram

```mermaid
flowchart TB
    subgraph USERS["Users"]
        PUBLIC["Public User"]
        STAFF["Estate Agency Staff"]
    end

    subgraph FRONTEND["Frontend — Vercel"]
        REACT["React 19 + TypeScript + Vite"]
        PUBLIC_UI["Public Enquiry Form"]
        LOGIN["Staff Login"]
        DASHBOARD["Protected Staff Dashboard"]
        ANALYTICS["Analytics and Customer Management"]
        REVIEW["AI Extraction Review"]

        REACT --> PUBLIC_UI
        REACT --> LOGIN
        REACT --> DASHBOARD
        DASHBOARD --> ANALYTICS
        DASHBOARD --> REVIEW
    end

    subgraph BACKEND["Backend — Render"]
        API["FastAPI Application"]
        AUTH["Authentication Router"]
        ENQUIRIES["Enquiries Router"]
        EXTRACTIONS["Extractions Router"]
        AI["AI Service"]
        CUSTOMER["Customer Matching Service"]
        PROCESSING["Extraction Processing Service"]

        API --> AUTH
        API --> ENQUIRIES
        API --> EXTRACTIONS
        ENQUIRIES --> CUSTOMER
        ENQUIRIES --> AI
        EXTRACTIONS --> PROCESSING
        AI --> PROCESSING
    end

    subgraph DATABASE["Database — Supabase"]
        DB[("PostgreSQL")]
        CUSTOMERS["Customers"]
        ENQUIRY["Enquiries"]
        EXTRACT["Enquiry Extractions"]
        REVIEWS["Extraction Reviews"]
        USERS_DB["Staff Users"]

        DB --- CUSTOMERS
        DB --- ENQUIRY
        DB --- EXTRACT
        DB --- REVIEWS
        DB --- USERS_DB
    end

    OPENAI["OpenAI API"]

    PUBLIC --> PUBLIC_UI
    STAFF --> LOGIN
    STAFF --> DASHBOARD
    PUBLIC_UI --> API
    REACT -->|"HTTPS API requests"| API
    AUTH --> USERS_DB
    ENQUIRIES --> DB
    CUSTOMER --> DB
    PROCESSING --> DB
    AI --> OPENAI
    EXTRACTIONS --> DB
```

## 3. Technology Stack

| Layer | Technology | Responsibility |
|---|---|---|
| Frontend | React, TypeScript, Vite | User interface and application navigation |
| API | FastAPI, Python | Backend endpoints and business logic |
| Database | PostgreSQL, Supabase | Persistent application data |
| AI integration | OpenAI API | Extracting structured information from enquiries |
| Authentication | JWT, Argon2 | Staff authentication and password hashing |
| Deployment | Vercel, Render | Frontend and backend hosting |

## 4. Main Components

### Frontend
- Public enquiry submission form.
- Staff login and protected dashboard.
- Enquiry listing and detail pages.
- Customer management.
- AI extraction review and correction.
- Analytics dashboard.

### Backend
- `main.py`: FastAPI application entry point, middleware and route registration.
- `auth.py`: Staff authentication and access control.
- `routers/enquiries.py`: Enquiry submission and management.
- `routers/extractions.py`: Extraction review and correction endpoints.
- `ai_service.py`: OpenAI integration.
- `services/customer_service.py`: Customer matching logic.
- `services/extraction_service.py`: Extraction processing logic.
- `database.py`: PostgreSQL database connectivity.

### Database
The PostgreSQL database stores:
- Customer records.
- Original property enquiries.
- AI extraction attempts and results.
- Staff review and correction records.
- Staff user accounts.

## 5. Enquiry Processing Workflow

1. A customer submits a property enquiry through the public frontend.
2. FastAPI receives the request and saves the original enquiry and related customer information.
3. An extraction attempt is created in the database.
4. The backend sends the enquiry to the OpenAI-powered extraction service.
5. Extracted information is stored, including enquiry type, budget, viewing preferences and customer requirements.
6. The extraction is made available for staff review.
7. Staff can review, correct and approve extracted information.
8. Approved information and review history are retained in PostgreSQL.

If AI processing fails, the original enquiry remains stored and the system records the failure so that manual follow-up is possible.

## 6. Authentication and Security

- Staff-only application areas are protected by authentication.
- Passwords are hashed using Argon2.
- JWT-based authentication uses secure HTTP-only cookies.
- Credentialed frontend-to-backend requests are supported.
- CORS is configured to allow approved frontend origins.

## 7. Deployment

| Component | Hosting |
|---|---|
| Frontend | Vercel |
| Backend API | Render |
| PostgreSQL database | Supabase |
| AI processing | OpenAI API |

**Live application:** https://estate-flow-ai-seven.vercel.app/

**API documentation:** https://estateflow-ai-4tzj.onrender.com/docs

**Backend health check:** https://estateflow-ai-4tzj.onrender.com/health

---

*EstateFlow AI is a deployed portfolio project demonstrating full-stack development, API integration, AI-assisted data extraction, database design, authentication and human-in-the-loop review workflows.*