# EstateFlow AI – AI Enquiry-to-Viewing Assistant

**Status:** In Development  
**Version:** 0.1.0

## 1. Project Overview

EstateFlow AI is an AI-powered property enquiry management application designed to help estate agencies capture, organise and manage prospective tenant and buyer enquiries.

The system aims to reduce manual administrative work through structured enquiry capture, AI-powered information extraction and response suggestions, while maintaining human oversight of important decisions.

## 2. Business Problem

Estate agents often manage property enquiries manually, leading to:

- Inconsistent customer information.
- Duplicate customer records.
- Delayed responses to prospective customers.
- Time-consuming enquiry processing.
- Difficulty tracking enquiry progress.

**Proposed solution:** A centralised application that captures enquiries, organises customer information, assists with AI-powered processing and allows agents to manage enquiries through a dashboard.

## 3. Project Objectives

- Automate property enquiry information extraction.
- Improve customer record management.
- Reduce duplicate customer records.
- Support rental and sales enquiries.
- Provide a centralised enquiry management dashboard.
- Generate AI-assisted responses for agent approval.
- Maintain accurate records and human oversight.

## 4. Users and Stakeholders

| Stakeholder | Responsibility |
|---|---|
| Estate Agents | Review and manage enquiries |
| Prospective Tenants | Submit rental enquiries |
| Prospective Buyers | Submit sales enquiries |
| Agency Management | Monitor enquiry activity |
| IT Administrators | Maintain the application |

## 5. Core Functional Requirements

| ID | Requirement |
|---|---|
| FR01 | Customers can submit property enquiries. |
| FR02 | Validate mandatory customer information. |
| FR03 | Support rental and sales enquiries. |
| FR04 | Save original enquiries before AI processing. |
| FR05 | Extract relevant information using AI. |
| FR06 | Identify existing customers and potential duplicates. |
| FR07 | Allow agents to review and correct extracted information. |
| FR08 | Allow agents to update enquiry statuses. |
| FR09 | Flag failed AI processing for manual review. |
| FR10 | Generate suggested responses for agent approval. |

## 6. Key Business Rules

- Customers must provide their name and at least one contact method (email or phone).
- Property reference is optional.
- Original enquiries must be preserved.
- Existing customers can be matched using email or phone when identity details are consistent.
- Conflicting customer information must be flagged for human review.
- Customer records must not be automatically merged based on name alone.
- AI-generated information requires authorised human approval.
- AI failure must not result in lost enquiries.
- AI verifies the customer's selected enquiry type and flags any mismatch for agent review.

## 7. Technology Stack

| Component | Technology |
|---|---|
| Frontend | React, TypeScript, Tailwind CSS |
| Backend | Python, FastAPI |
| Database | PostgreSQL |
| AI Integration | LLM API (planned) |
| Automation | n8n (where appropriate) |
| Version Control | Git, GitHub |

## 8. System Architecture

```text
Customer
   |
React Enquiry Form
   |
FastAPI Backend
   |
Validation & Customer Matching
   |
PostgreSQL Database
   |
AI Information Extraction
   |
Agent Review Dashboard
   |
Human Approval
```

## 9. Database Design

The application uses two primary tables:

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
- submitted customer details
- enquiry_status
- ai_processing_status
- customer_match_status
- created_at

**Relationship:** One customer can have multiple enquiries.

## 10. Status Management

**Enquiry Status:** `NEW`, `UNDER_REVIEW`, `AWAITING_INFORMATION`, `CONTACTED`, `VIEWING_ARRANGED`, `CLOSED`.

**AI Processing Status:** `PENDING`, `PROCESSING`, `AWAITING_REVIEW`, `APPROVED`, `FAILED`.

**Customer Match Status:** `NOT_CHECKED`, `NEW_CUSTOMER`, `MATCHED`, `REVIEW_REQUIRED`.

These statuses are separate because business progress, AI processing and customer identification represent different processes.

## 11. Development Progress

**Implemented:**
- FastAPI backend setup.
- PostgreSQL database connection.
- Customer and enquiry tables.
- Enquiry submission API.
- Email and contact information validation.
- Customer matching by email or phone.
- Basic conflicting-identity handling.
- Original enquiry information storage.

**Planned:**
- AI information extraction and classification.
- React agent dashboard.
- Human review and approval workflow.
- AI-generated response suggestions.
- Authentication and authorisation.
- Automated testing and AI evaluation.
- Viewing coordination.

## 12. Non-Functional Requirements

- Secure handling of customer information.
- Authenticated access to agent functionality.
- Reliable database transactions.
- Preservation of enquiries when AI processing fails.
- Input validation and clear error handling.
- Audit trails for important changes and approvals.

## 13. Development Roadmap

1. Complete backend and database functionality.
2. Implement AI-powered enquiry extraction.
3. Build the agent dashboard.
4. Implement human review and approval.
5. Add AI response generation.
6. Implement security, testing and reliability improvements.
7. Explore viewing coordination and automation.

## 14. Project Objective

The goal is to build a practical AI-powered application that demonstrates backend engineering, database design, API development, AI integration, business workflow automation and responsible human oversight.
