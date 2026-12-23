# Medicare+

### Hospital Patient & Appointment Management System

**Problem Statement 3** — *UE26CS151A: Python for Computational Problem Solving*  
Department of CSE (AIML), PES University · Level 3 Hackathon (23/12/2026)

Medicare+ is a Python-based desktop and modular hospital management application designed to streamline patient registration, doctor appointment scheduling, billing, analytics, and persistent record keeping—replacing error-prone manual workflows.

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
  - Register patients with Patient ID, Name, Age, Gender, Contact Number, and Address.
  - View all registered patients, search by ID or name, update details, and delete records.
  - View each patient's complete medical history (appointments, diagnosis notes, and bills).

- **Appointment Management**
  - Schedule appointments with Appointment ID, Patient ID, Doctor Name, Date, Time, and Category.
  - Verify patient registration and prevent duplicate bookings for the same doctor and time slot.
  - Update, cancel, or complete appointments, view daily schedules, and identify doctors with the highest appointment counts.

- **Hospital Analytics & Billing**
  - Automatically generate category-based consultation bills upon appointment completion.
  - Track the top 3 doctors by appointments, total hospital revenue, most common appointment category, and average patient billing.
  - View daily and monthly appointment statistics and doctor-wise performance summaries.

- **Reports & Data Management**
  - Persist patient details and billing records in **CSV**, and appointments in **JSON**.
  - Automatically load saved records on startup (with `.bak` backup handling if a data file is corrupted).
  - Generate hospital activity and revenue reports saved to `hospital_report.txt`.

---

## Tech Stack

| Layer | Technology |
| --- | --- |
| **Language** | Python 3.14 (standard library) |
| **GUI** | Tkinter (`tkinter`, `ttk`, `messagebox`) |
| **Data Persistence** | CSV (`csv`), JSON (`json`), plain-text reports |
| **Core Modules** | `os`, `sys`, `re`, `datetime`, `collections` (`Counter`) |
| **Testing** | `pytest`, `doctest` |
| **Version Control** | Git & GitHub |

---

## How to Run

```bash
python main.py
```

On Linux, use `python3 main.py` if `python` is unavailable.

- On first run, the app creates and reads `patients.csv`, `appointments.json`, and `billing.csv` in the project folder.
- Opening the **Report** screen writes `hospital_report.txt`.
- If a data file has invalid content, it is backed up to a `.bak` file (e.g., `appointments.bak`) and the app starts with an empty list for that file along with a warning. If a file cannot be opened at all, it is left untouched and the app starts empty.

### Demo Data

To try the app with sample records, copy the files from `sample_data/` into the project folder before running:

```bash
cp sample_data/patients.csv sample_data/appointments.json sample_data/billing.csv .
python main.py
```

---

## How to Test

```bash
pip install -r requirements.txt
python -m pytest
python -m doctest logic.py
```

---

## Project Structure

```text
Fight-Club-hackthon-2026-/
├── main.py                    # Tkinter GUI window and screen handlers (uses logic.py)
├── logic.py                   # Core classes, CSV/JSON persistence, validation, analytics & report logic
├── patient_management.py      # Standalone PatientManagement module (data/ directory)
├── appointment_management.py  # Standalone AppointmentManagement module (data/ directory)
├── billing.py                 # Standalone Billing module (data/ directory)
├── analytics.py               # Standalone HospitalAnalytics module (data/ directory)
├── test_logic.py              # pytest unit tests for logic.py
├── requirements.txt           # Test dependency (pytest)
├── sample_data/               # Sample patients.csv, appointments.json, and billing.csv
├── .gitignore                 # Ignores venv/, __pycache__/, *.bak, runtime CSV/JSON & report files
└── README.md
```

Runtime files created during execution (excluded from Git): `patients.csv`, `appointments.json`, `billing.csv`, `hospital_report.txt`, `*.bak`.

---

## Application Screens

Register Patient · View Patients · Search Patients · Update Patient · Delete Patient · Book Appointment · Daily Appointments · Update or Cancel Appointment · Complete Appointment · Patient History · Doctor Counts · Analytics · Report · Exit

---

## Assumptions

- **ID Formats:** Patient ID follows `PAT` + 3 digits (`PAT001`); Appointment ID follows `APT` + 3 digits (`APT001`). Both are validated via regex and auto-generated sequentially.
- **Patient Fields:** Age is a whole number from `0` to `120`; Gender is `Male`, `Female`, or `Other`; Contact number is exactly `10` digits (regex-validated).
- **Date & Time:** Date uses `DD-MM-YYYY` (validated with regex and `datetime`); Time uses 24-hour `HH:MM`.
- **Appointment Categories & Consultation Fees:**

| Category | Fee |
| --- | --- |
| General Medicine | 300 |
| Cardiology | 800 |
| Orthopedics | 600 |
| Pediatrics | 400 |
| Dermatology | 500 |
| Other | 350 |

- **Billing & History:** Each appointment generates one bill in `billing.csv` (`bill ID`, `appointment ID`, `patient ID`, `amount`, `date`) when marked *Completed*, using the appointment date. Medical history shows a patient's appointments and bills in date order with an optional *Notes* field for diagnosis text.
- **Slot & Record Rules:** Cancelled appointments stay in records with status `Cancelled` and free the slot for rebooking. Only `Scheduled` appointments can be updated, cancelled, or completed. Doctor-name conflict checks are case-insensitive. Patients with any existing appointment (including cancelled) cannot be deleted.
- **Analytics Definitions:** Doctor counts, top 3 doctors, and most common category include all appointments (including cancelled), while doctor performance lists completed and cancelled counts separately. Average patient billing averages total billed amounts across patients who have at least one bill.
