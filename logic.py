import csv
import json
import os
import re
from collections import Counter
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PATIENTS_FILE = os.path.join(BASE_DIR, "patients.csv")
APPOINTMENTS_FILE = os.path.join(BASE_DIR, "appointments.json")
BILLING_FILE = os.path.join(BASE_DIR, "billing.csv")
REPORT_FILE = os.path.join(BASE_DIR, "hospital_report.txt")

GENDERS = ["Male", "Female", "Other"]
CATEGORIES = ["General Medicine", "Cardiology", "Orthopedics", "Pediatrics", "Dermatology", "Other"]
CATEGORY_FEES = {
    "General Medicine": 300,
    "Cardiology": 800,
    "Orthopedics": 600,
    "Pediatrics": 400,
    "Dermatology": 500,
    "Other": 350,
}
PATIENT_FIELDS = ["id", "name", "age", "gender", "contact", "address"]
BILL_FIELDS = ["id", "appointment_id", "patient_id", "amount", "date"]


class HospitalError(Exception):
    pass


class Record:
    def __init__(self, record_id):
        self.id = record_id

    def describe(self):
        return "Record " + self.id


class Patient(Record):
    def __init__(self, patient_id, name, age, gender, contact, address):
        super().__init__(patient_id)
        self.name = name
        self.age = int(age)
        self.gender = gender
        self.contact = contact
        self.address = address

    def describe(self):
        return "Patient " + self.id + ": " + self.name + " (" + str(self.age) + ", " + self.gender + ")"

    def to_dict(self):
        return {"id": self.id, "name": self.name, "age": self.age, "gender": self.gender,
                "contact": self.contact, "address": self.address}

    @classmethod
    def from_dict(cls, d):
        return cls(d["id"], d["name"], d["age"], d["gender"], d["contact"], d["address"])


class Appointment(Record):
    def __init__(self, apt_id, patient_id, doctor_name, category, date, time,
                 status="Scheduled", notes=""):
        super().__init__(apt_id)
        self.patient_id = patient_id
        self.doctor_name = doctor_name
        self.category = category
        self.date = date
        self.time = time
        self.status = status
        self.notes = notes

    def describe(self):
        return ("Appointment " + self.id + ": Dr. " + self.doctor_name + " (" + self.category
                + ") on " + self.date + " " + self.time + " [" + self.status + "]")

    def to_dict(self):
        return {"id": self.id, "patient_id": self.patient_id, "doctor_name": self.doctor_name,
                "category": self.category, "date": self.date, "time": self.time,
                "status": self.status, "notes": self.notes}

    @classmethod
    def from_dict(cls, d):
        return cls(d["id"], d["patient_id"], d["doctor_name"], d["category"], d["date"],
                   d["time"], d.get("status", "Scheduled"), d.get("notes", ""))


class Bill(Record):
    def __init__(self, bill_id, appointment_id, patient_id, amount, date):
        super().__init__(bill_id)
        self.appointment_id = appointment_id
        self.patient_id = patient_id
        self.amount = float(amount)
        self.date = date

    def describe(self):
        return ("Bill " + self.id + ": Rs." + format(self.amount, ".0f") + " for "
                + self.appointment_id + " on " + self.date)

    def to_dict(self):
        return {"id": self.id, "appointment_id": self.appointment_id,
                "patient_id": self.patient_id, "amount": self.amount, "date": self.date}

    @classmethod
    def from_dict(cls, d):
        return cls(d["id"], d["appointment_id"], d["patient_id"], d["amount"], d["date"])


def backup_bad_file(filepath):
    backup = os.path.splitext(filepath)[0] + ".bak"
    try:
        os.replace(filepath, backup)
    except OSError:
        return "Bad file " + os.path.basename(filepath) + " could not be backed up."
    return (os.path.basename(filepath) + " had bad content. Moved to "
            + os.path.basename(backup) + ". Starting empty.")


def save_csv(records, fields, filepath):
    with open(filepath, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for r in records:
            writer.writerow(r.to_dict())


def load_csv(filepath, fields, cls):
    if not os.path.exists(filepath):
        try:
            save_csv([], fields, filepath)
        except OSError:
            return [], "Could not create " + os.path.basename(filepath) + "."
        return [], None
    try:
        with open(filepath, newline="") as f:
            reader = csv.DictReader(f)
            if reader.fieldnames != fields:
                raise ValueError("bad header")
            return [cls.from_dict(row) for row in reader], None
    except OSError:
        return [], "Could not read " + os.path.basename(filepath) + ". Starting empty."
    except (csv.Error, ValueError, KeyError, TypeError):
        return [], backup_bad_file(filepath)


def save_patients(patients, filepath=PATIENTS_FILE):
    save_csv(patients, PATIENT_FIELDS, filepath)


def load_patients(filepath=PATIENTS_FILE):
    return load_csv(filepath, PATIENT_FIELDS, Patient)


def save_bills(bills, filepath=BILLING_FILE):
    save_csv(bills, BILL_FIELDS, filepath)


def load_bills(filepath=BILLING_FILE):
    return load_csv(filepath, BILL_FIELDS, Bill)


def save_appointments(appointments, filepath=APPOINTMENTS_FILE):
    with open(filepath, "w") as f:
        json.dump([a.to_dict() for a in appointments], f, indent=2)


def load_appointments(filepath=APPOINTMENTS_FILE):
    if not os.path.exists(filepath):
        try:
            save_appointments([], filepath)
        except OSError:
            return [], "Could not create " + os.path.basename(filepath) + "."
        return [], None
    try:
        with open(filepath) as f:
            raw = json.load(f)
        if not isinstance(raw, list):
            raise ValueError("not a list")
        return [Appointment.from_dict(d) for d in raw], None
    except OSError:
        return [], "Could not read " + os.path.basename(filepath) + ". Starting empty."
    except (json.JSONDecodeError, ValueError, KeyError, TypeError):
        return [], backup_bad_file(filepath)


def load_all(patients_path=PATIENTS_FILE, appointments_path=APPOINTMENTS_FILE,
             billing_path=BILLING_FILE):
    patients, w1 = load_patients(patients_path)
    appointments, w2 = load_appointments(appointments_path)
    bills, w3 = load_bills(billing_path)
    warnings = [w for w in (w1, w2, w3) if w]
    return patients, appointments, bills, warnings
