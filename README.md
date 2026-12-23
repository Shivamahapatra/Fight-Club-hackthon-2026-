# Medicare+

### Hospital Patient & Appointment Management System

**Problem Statement 3** — *UE26CS151A: Python for Computational Problem Solving*  
Department of CSE (AIML), PES University · Level 3 Hackathon (23/12/2026)

Medicare+ is a Python/Tkinter desktop application for managing hospital patients, registered doctors, appointments, billing, analytics, and reports—with validated local CSV/JSON persistence and safe write/rollback handling.

---

## Team Members & SRNs

**Team:** Fight Club

| Name | SRN |
| --- | --- |
| Saumitra Prashant Gupta | PES2UG26CS741 |
| Snehasish Mahapatra | PES2UG26EC238 |
| Advik Singla | PES2UG26CS772 |
| Srihari Manoj | PES2UG26EC239 |

---

## Features of Medicare+

- **Patient Management**
  - Register, view, search (by ID, name substring, or word-set match), update, and delete patients.
  - Prevents deleting patients who have any appointment on record (including cancelled ones).
  - View chronological **Patient History** (appointments + bills) by searching **Patient ID or name**.

- **Doctor Management**
  - Register and view doctors with Doctor ID (`DOC001`), Name (normalized via `clean_doctor_name()`), Specialty, 10-digit Contact, Room, Days, and Hours (`HH:MM-HH:MM`).
  - Blocks duplicate doctor registrations (case-insensitive, ignoring `"Dr."`/`"Dr"` prefixes).
  - Dropdown doctor picker shows full doctor details when booking or updating appointments.

- **Appointment Management**
  - Book, update, cancel, and complete appointments with automatic `APTxxx` ID generation.
  - Verifies patient and doctor existence and prevents **duplicate active slots** (same doctor, date, and time; cancelled slots become free again).
  - View **Daily Appointments** sorted by time (implemented with a generator function `appointments_on_date()`).

- **Billing, Analytics & Reports**
  - Completing an appointment automatically generates a category-based bill (`BILxxx`) and preserves existing diagnosis notes if the notes field is blank or whitespace-only.
  - Tracks **Total Revenue**, **Average Billing per Patient**, **Most Common Category**, **Top 3 Doctors**, **Daily & Monthly Statistics**, and **Doctor Performance** (active, completed, cancelled, and revenue). Cancelled appointments are excluded from active counts, rankings, categories, and date/month stats.
  - Generates and displays a plain-text hospital summary saved to `hospital_report.txt`.

- **Data Safety & Validation**
  - Loads and validates every record on startup (`validate_loaded()`). Corrupted CSV/JSON files are moved to `*.bak`, a warning popup is shown, and the app starts empty for that file. Unreadable files are left untouched.
  - Uses **save-before-mutate**: changes are written to disk before updating in-memory lists. `complete_appointment()` attempts to roll back `appointments.json` if saving `billing.csv` fails.

---

## Tech Stack

| Layer | Technology |
| --- | --- |
| **Language** | Python 3.14 (standard library) |
| **GUI** | Tkinter (`tkinter`, `ttk`, `messagebox`, `font`) |
| **Data Persistence** | CSV (`csv`), JSON (`json`), plain-text report (`hospital_report.txt`) |
| **Core Modules** | `os`, `sys`, `re`, `datetime`, `collections` (`Counter`) |
| **Testing / Checks** | `pytest` (listed in `requirements.txt`), `doctest` |
| **Version Control** | Git & GitHub |

---

## How to Run

```bash
python main.py
```

On Linux, use `python3 main.py` if `python` is unavailable.

On first run, the app automatically creates `patients.csv`, `doctors.csv`, `appointments.json`, and `billing.csv` in the project folder. Opening the **Report** screen writes `hospital_report.txt`.

### Doctests

```bash
python -m doctest logic.py
```

*(Note: `requirements.txt` includes `pytest` for running unit tests once a test file is added to this branch.)*

---

## Project Structure

```text
Fight-Club-hackthon-2026-/ (snehasish branch)
├── main.py            # Tkinter GUI window, sidebar navigation, forms, tables, tabs & dialogs
├── logic.py           # Record/Patient/Doctor/Appointment/Bill classes, validation, I/O, analytics & reports
├── requirements.txt   # Optional test dependency (pytest)
├── .gitignore         # Ignores venv/, __pycache__/, *.bak, runtime CSV/JSON & report files
└── README.md
```

Runtime files created during execution (excluded from Git): `patients.csv`, `doctors.csv`, `appointments.json`, `billing.csv`, `hospital_report.txt`, `*.bak`.

---

## Application Screens

Register Patient · View Patients · Search Patients · Update Patient · Delete Patient · Register Doctor · View Doctors · Book Appointment · Daily Appointments · Update or Cancel Appointment · Complete Appointment · Patient History · Doctor Counts · Analytics · Report · Exit

---

## Assumptions & Validation Rules

- **ID Formats:** `PAT001`, `DOC001`, `APT001`, and `BIL001` (prefix + 3 digits, validated with regex; auto-generated sequentially up to `999`, after which `HospitalError` is raised). ID lookups (`find_patient`, `find_doctor`, `find_appointment`) are case-insensitive.
- **Patient Fields:** Age is a whole number from `0` to `120`; Gender is `Male`, `Female`, or `Other`; Contact is exactly `10` digits; Name and Address are required.
- **Doctor Fields:** Leading `"Dr."` / `"Dr"` prefixes are stripped for consistent storage and duplicate checks; Specialty must be in the category list; Hours use 24-hour `HH:MM-HH:MM`.
- **Date & Time:** Date uses `DD-MM-YYYY` (must be a real calendar date); Time uses 24-hour `HH:MM`.
- **Statuses:** `Scheduled`, `Completed`, `Cancelled`. Only `Scheduled` appointments can be updated, cancelled, or completed. Cancelled appointments remain on record with status `Cancelled` and free their slot for rebooking.
- **Appointment Categories & Consultation Fees:**

| Category | Fee |
| --- | --- |
| General Medicine | 300 |
| Cardiology | 800 |
| Orthopedics | 600 |
| Pediatrics | 400 |
| Dermatology | 500 |
| Other | 350 |

- **Billing & History:** Each completed appointment creates one bill in `billing.csv` (`id`, `appointment_id`, `patient_id`, `amount`, `date`) using the appointment date. Patient history sorts appointments by date and time, with bills appearing after that day's appointments.
- **Analytics Rules:** Doctor counts, top 3 doctors, most common category, and daily/monthly stats exclude `Cancelled` appointments. Doctor performance groups by `doctor_id` when present (else normalized `doctor_name`) and reports active appointments, completed, cancelled, and revenue. Average billing is averaged across patients who have at least one bill.
