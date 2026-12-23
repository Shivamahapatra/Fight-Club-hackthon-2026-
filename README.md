# Fight-Club-hackthon-2026-

## MediCare+ Hospital Patient and Appointment Management System

UE26CS151A Python for Computational Problem Solving, Level 3 Hackathon, PES University

## Team

Team: Fight Club

| Name | SRN |
|---|---|
| Snehasish Mahapatra | PES2UG26EC238 |
| Advik Singla | PES2UG26CS772 |
| Saumitra Prashant Gupta | PES2UG26CS741 |

## Requirements

Python 3.14. The app uses only the standard library (tkinter, csv, json, re, datetime, collections, os).
pytest is needed only to run the tests.

## How to run

```
python main.py
```

On Linux, use `python3 main.py` if `python` is not available.

The app reads and writes `patients.csv`, `appointments.json` and `billing.csv` in the project folder.
They are created on the first run. `hospital_report.txt` is written when you open the Report screen.
If one of the data files has bad content, it is renamed to a `.bak` file (for example `appointments.bak`)
and the app starts with an empty list for that file. A warning shows the backup name.
If a file cannot be opened or read at all, it is left where it is and the app starts empty.

To try the demo data, copy the three files from `sample_data/` into the project folder before the first run:

```
cp sample_data/patients.csv sample_data/appointments.json sample_data/billing.csv .
python main.py
```

## How to test

```
pip install -r requirements.txt
python -m pytest
python -m doctest logic.py
```

## File structure

```
logic.py          classes (Record, Patient, Appointment, Bill), CSV and JSON save/load, validation,
                  duplicate check, analytics, report text (no tkinter)
main.py           Tkinter window and button handlers (calls logic.py for all data work)
test_logic.py     pytest tests
requirements.txt  pytest
.gitignore        venv/, __pycache__/, *.bak, patients.csv, appointments.json, billing.csv, hospital_report.txt
sample_data/      patients.csv, appointments.json, billing.csv for the demo
README.md
```

Runtime files created while the app runs (not in git): `patients.csv`, `appointments.json`, `billing.csv`, `hospital_report.txt`, `*.bak`.

## Screens

Register Patient, View Patients, Search Patients, Update Patient, Delete Patient, Book Appointment,
Daily Appointments, Update or Cancel Appointment, Complete Appointment, Patient History, Doctor Counts,
Analytics, Report, Exit.

## Assumptions

The problem statement leaves these details open. This project uses the following.

- Patient ID is PAT followed by 3 digits (PAT001). Appointment ID is APT followed by 3 digits. Both are checked with a regex. New IDs are made by the app (next number after the highest one).
- Age is a whole number from 0 to 120.
- Gender is Male, Female or Other (dropdown).
- Contact number is exactly 10 digits, checked with a regex.
- Date is DD-MM-YYYY, checked with a regex and with datetime (it must be a real date).
- Time is 24-hour HH:MM, checked with a regex.
- Appointment categories: General Medicine, Cardiology, Orthopedics, Pediatrics, Dermatology, Other.
- Each appointment gets one bill when it is marked Completed. The consultation fee depends on the category:

| Category | Fee |
|---|---|
| General Medicine | 300 |
| Cardiology | 800 |
| Orthopedics | 600 |
| Pediatrics | 400 |
| Dermatology | 500 |
| Other | 350 |

- A bill is stored in `billing.csv` with bill ID, appointment ID, patient ID, amount and date. The bill date is the appointment date.
- A patient's medical history is their appointments and bills in date order. Each appointment has an optional Notes field for diagnosis text.
- A cancelled appointment stays in the records with status Cancelled. A cancelled slot can be booked again. Only a Scheduled appointment can be updated, cancelled or completed.
- The doctor name is compared without case when checking for a duplicate slot (same doctor, date and time).
- A patient who has any appointment (even a cancelled one) cannot be deleted.
- Doctor counts, the top 3 doctors and the most common category count every appointment, including cancelled ones. Doctor performance lists cancelled and completed counts separately.
- Average patient billing is the total billed to each patient who has a bill, averaged over those patients.
- Daily and monthly statistics count appointments per date and per month.
