# EstateFlow AI Frontend

React + TypeScript frontend for the existing EstateFlow AI FastAPI backend.

## Requirements
- Node.js 20 or newer
- EstateFlow AI backend running locally at `http://127.0.0.1:8000`

## Setup

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

Open `http://localhost:5173`.

Set `VITE_API_BASE_URL` in `.env` if your backend uses a different address.

## Build and type-check

```bash
npm run typecheck
npm run build
```

## Implemented screens
- Overview dashboard (derived from latest 100 enquiry records)
- Enquiry list with backend filters and offset pagination
- New enquiry submission
- Enquiry details and AI extraction display
- Human review queue, corrections, approve/reject
- Customer view derived from latest 100 enquiries
- Analytics snapshot derived from latest 100 enquiries
- API health/settings information

## Important backend limitations reflected in the UI
- No authentication or role-based access control exists in the backend. The displayed agent is a demo identity; it is not an authenticated session.
- No dedicated customer-list endpoint exists. The Customers page only groups customer IDs present in the latest 100 enquiries.
- No analytics aggregation endpoint or global count exists. Dashboard and analytics values describe only the latest API page.
- Enquiry list search is client-side on the current page because the backend has no text-search parameter.
- The backend does not expose an endpoint to update business enquiry status.
- The review API accepts `reviewed_by` from the request body. Do not treat this as verified user identity.

## Backend endpoints used
- `GET /health`
- `GET /enquiries`
- `POST /enquiries`
- `GET /enquiries/{enquiry_id}`
- `GET /extractions/{extraction_id}`
- `GET /extractions/{extraction_id}/approved`
- `POST /extractions/{extraction_id}/corrections`
- `POST /extractions/{extraction_id}/review`

No backend source files are included or modified by this frontend package.
