# Hospital Management System - prototype

Flask + SQLite web application (student 20243120080).

## Run it
```powershell
cd ali080
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r src\requirements.txt
cd src
python seed.py      # creates the database with demo data (run once)
python app.py       # then open http://127.0.0.1:5000
```

## Demo logins
| Role | Username | Password |
|---|---|---|
| Admin | admin | Admin@123 |
| Receptionist | reception | Reception@123 |
| Doctor | dr.sara | Doctor@123 |
| Patient | patient1 (or patient2) | Patient@123 |

## Run the tests
```powershell
cd ali080
pytest
```

## Files
- `app.py` starts the app; `db.py` database helpers; `schema.sql` tables
- `auth.py` register / login / logout / role checks
- `patient.py` patient dashboard and profile
- `appointments.py` browse doctors, book, cancel and reschedule appointments
- `doctor.py` doctor screens: today's visits, patient search, history, consultation
- `clinical.py` helpers for medical records and the audit log
- `reception.py` receptionist screens: register patients, book for patients, billing
- `billing.py` bill helpers; `payment_service.py` simulated payment service
- `admin.py` administrator screens: overview report, users, doctors, audit log
- `seed.py` demo data
