# EstateFlow AI — Project Case Study

## 1. Project Overview

**EstateFlow AI** is a full-stack AI-powered property enquiry management application designed to help estate agency teams process customer enquiries, extract relevant property requirements and manage follow-up workflows.

The project demonstrates the practical application of AI within a business workflow, combining automated information extraction with staff oversight and structured data management.

**Live application:** https://estate-flow-ai-seven.vercel.app/

**GitHub repository:** https://github.com/olumayokunayo/EstateFlow-AI

**API documentation:** https://estateflow-ai-4tzj.onrender.com/docs

## 2. The Business Problem

Estate agencies receive enquiries from prospective tenants and buyers through different communication channels.

These enquiries often contain unstructured information, including:

- Property preferences.
- Rental or purchase budgets.
- Preferred viewing arrangements.
- Contact preferences.
- Additional customer requirements.

Manually reviewing and organising this information can create administrative work and make consistent enquiry management more difficult.

The project explores how AI-assisted extraction and a structured management system can improve this workflow.

## 3. The Proposed Solution

I developed EstateFlow AI to provide a centralised workflow for submitting, processing, reviewing and managing property enquiries.

The application allows prospective customers to submit enquiries through a public-facing form. The backend stores the original enquiry and uses an OpenAI-powered service to extract structured information.

Estate agency staff can then access a protected dashboard to review enquiries, inspect AI-generated information, make corrections and approve extraction results.

## 4. Key Features

### Public Enquiry Submission
- Public-facing property enquiry form.
- Collection of customer contact information and property requirements.
- Persistent storage of submitted enquiries.

### AI-Powered Information Extraction
- Extracts enquiry type and property requirements.
- Identifies budget amounts and payment frequency.
- Captures viewing preferences and contact methods.
- Identifies missing information for follow-up.

### Customer Matching
- Supports customer matching against existing records.
- Identifies potential customer identity conflicts.
- Separates customer matching outcomes from AI processing status.

### Human-in-the-Loop Review
- Staff can inspect AI-generated extraction results.
- Extracted information can be corrected.
- Staff can approve reviewed information.
- Review history is retained.

### Staff Dashboard and Analytics
- Protected staff dashboard.
- Enquiry listing and detail views.
- Customer management.
- Analytics and enquiry monitoring.

## 5. Technical Implementation

| Component | Technology |
|---|---|
| Frontend | React 19, TypeScript, Vite |
| Backend | Python, FastAPI |
| Database | PostgreSQL, Supabase |
| AI integration | OpenAI API |
| Authentication | JWT, Argon2 |
| Frontend hosting | Vercel |
| Backend hosting | Render |

The backend uses a modular structure separating API routing, authentication, database connectivity, customer matching and AI extraction processing.

The frontend communicates with the backend through HTTP API requests.

## 6. AI Integration and Human Oversight

A key design consideration was ensuring that AI-generated information could be reviewed rather than accepted automatically.

The system maintains separate statuses for AI processing, customer matching and staff review.

This allows staff to distinguish between successful extraction, failed processing, customer matching conflicts and information requiring human attention.

Importantly, if AI processing fails, the original enquiry remains stored and available for manual follow-up.

This approach demonstrates a human-in-the-loop workflow in which AI assists administrative work while staff retain responsibility for reviewing and approving extracted information.

## 7. Engineering Challenges

### Cross-Origin Authentication

Deploying the frontend and backend separately introduced cross-origin authentication challenges.

I configured credentialed frontend requests, CORS settings and secure HTTP-only authentication cookies to support the deployed application.

### Database Connectivity

Connecting the hosted backend to Supabase required configuring the appropriate PostgreSQL connection settings for the deployment environment.

### Reliable AI Processing

I designed the enquiry submission workflow to preserve the original customer enquiry even when AI extraction fails.

This avoids making successful AI processing a prerequisite for retaining submitted information.

## 8. Testing and Deployment

The application was deployed using:

- Vercel for the React frontend.
- Render for the FastAPI backend.
- Supabase for PostgreSQL persistence.

The deployed application was tested through its main user workflows, including public enquiry submission, staff authentication, enquiry management and AI extraction review.

## 9. Project Outcomes

The completed project demonstrates the integration of several technologies into one working application:

- Full-stack web application development.
- REST API development.
- Relational database design and persistence.
- Third-party AI API integration.
- Structured extraction from unstructured text.
- Customer matching and conflict handling.
- Authentication and protected application routes.
- Human-in-the-loop AI review.
- Cloud deployment and troubleshooting.

## 10. Key Learnings

Building EstateFlow AI strengthened my understanding of how AI can be integrated into practical business applications.

The project reinforced the importance of designing reliable workflows around AI rather than treating an AI response as the entire solution.

It also provided practical experience in backend architecture, frontend integration, authentication, database management, deployment and resolving issues across multiple hosted services.

## 11. Future Improvements

Potential future enhancements include:

- Email notifications for new enquiries.
- More advanced enquiry prioritisation.
- Property listing integration.
- Expanded reporting and operational analytics.
- Role-based staff permissions.
- Additional automated workflow integrations.

