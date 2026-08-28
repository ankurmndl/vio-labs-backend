# ViO Labs — Diagnostic Operations & Logistics Backend

Production-grade Django REST API for managing lab operations, patient bookings, phlebotomist assignments, and report delivery.

## Quick Start

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## API Endpoints

| Endpoint | Description |
|---|---|
| `POST /api/auth/login/` | JWT login (returns access + refresh) |
| `POST /api/auth/refresh/` | Refresh JWT token |
| `/api/users/` | User CRUD + `/api/users/me/` |
| `/api/labs/` | Lab management |
| `/api/patients/` | Patient records (lab-scoped) |
| `/api/bookings/` | Booking lifecycle + `PATCH /{id}/transition/` |
| `/api/assignments/` | Phlebotomist assignments |
| `/api/reports/` | Report file uploads |
| `/api/tests/` | Test catalog |

## Auth

All endpoints require `Authorization: Bearer <access_token>` except login/refresh.

## Booking Status Flow

```
BOOKED → ASSIGNED → EN_ROUTE → COLLECTED → PROCESSING → REPORT_READY → COMPLETED
                                                                      ↘ CANCELLED
```

## Architecture

- **Multi-tenant**: All data scoped to Lab via FK
- **Patients ≠ Users**: Patients are data records, not auth accounts
- **Role-based access**: LAB_ADMIN, STAFF, PHLEBOTOMIST
- **Modular apps**: users, labs, patients, bookings, assignments, reports, tests
