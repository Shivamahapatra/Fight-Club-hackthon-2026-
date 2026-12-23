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
        text = ("Appointment " + self.id + ": Dr. " + self.doctor_name + " (" + self.category
                + ") on " + self.date + " " + self.time + " [" + self.status + "]")
        if self.notes:
            text += " Notes: " + self.notes
        return text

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
            if reader.fieldnames is None:
                # empty file: treat as no records
                return [], None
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


def validate_patient_id(pid):
    return re.fullmatch(r"PAT\d{3}", pid.strip()) is not None


def validate_appointment_id(aid):
    return re.fullmatch(r"APT\d{3}", aid.strip()) is not None


def validate_contact(contact):
    return re.fullmatch(r"\d{10}", contact.strip()) is not None


def validate_date(date_str):
    """
    >>> validate_date("22-12-2026")
    True
    >>> validate_date("31-02-2026")
    False
    >>> validate_date("2026-12-22")
    False
    """
    date_str = date_str.strip()
    if not re.fullmatch(r"\d{2}-\d{2}-\d{4}", date_str):
        return False
    try:
        datetime.strptime(date_str, "%d-%m-%Y")
    except ValueError:
        return False
    return True


def validate_time(time_str):
    """
    >>> validate_time("09:30")
    True
    >>> validate_time("24:00")
    False
    >>> validate_time("9:30")
    False
    """
    return re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", time_str.strip()) is not None


def parse_age(age):
    try:
        value = int(str(age).strip())
    except ValueError:
        raise HospitalError("Age must be a whole number.")
    if value < 0 or value > 120:
        raise HospitalError("Age must be from 0 to 120.")
    return value


def get_words(text):
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def generate_id(records, prefix):
    nums = [int(r.id[len(prefix):]) for r in records
            if r.id.startswith(prefix) and r.id[len(prefix):].isdigit()]
    next_num = max(nums) + 1 if nums else 1
    if next_num >= 1000:
        raise HospitalError("No more IDs left for " + prefix + ". Contact the admin.")
    return prefix + format(next_num, "03d")


def find_patient(patients, patient_id):
    target = patient_id.strip().upper()
    for p in patients:
        if p.id == target:
            return p
    raise HospitalError("Unknown patient: " + patient_id.strip())


def check_patient_fields(name, age, gender, contact, address):
    if not name.strip():
        raise HospitalError("Name is required.")
    age = parse_age(age)
    if gender not in GENDERS:
        raise HospitalError("Choose a gender.")
    if not validate_contact(contact):
        raise HospitalError("Contact must be exactly 10 digits.")
    if not address.strip():
        raise HospitalError("Address is required.")
    return age


def register_patient(patients, name, age, gender, contact, address, patient_id=None,
                     filepath=PATIENTS_FILE):
    age = check_patient_fields(name, age, gender, contact, address)
    if patient_id:
        patient_id = patient_id.strip()
        if not validate_patient_id(patient_id):
            raise HospitalError("Patient ID must look like PAT001.")
        if any(p.id == patient_id for p in patients):
            raise HospitalError("Patient ID already exists.")
    else:
        patient_id = generate_id(patients, "PAT")
    patient = Patient(patient_id, name.strip(), age, gender, contact.strip(), address.strip())
    save_patients(patients + [patient], filepath)
    patients.append(patient)
    return patient


def search_patients(patients, query):
    words = get_words(query)
    q = query.strip().lower()
    match = lambda p: (q in p.id.lower() or q in p.name.lower()
                       or (words and words <= get_words(p.name)))
    return list(filter(match, patients))


def update_patient(patients, patient_id, name, age, gender, contact, address,
                   filepath=PATIENTS_FILE):
    patient = find_patient(patients, patient_id)
    age = check_patient_fields(name, age, gender, contact, address)
    old = (patient.name, patient.age, patient.gender, patient.contact, patient.address)
    patient.name = name.strip()
    patient.age = age
    patient.gender = gender
    patient.contact = contact.strip()
    patient.address = address.strip()
    try:
        save_patients(patients, filepath)
    except OSError:
        patient.name, patient.age, patient.gender, patient.contact, patient.address = old
        raise
    return patient


def delete_patient(patients, appointments, patient_id, filepath=PATIENTS_FILE):
    patient = find_patient(patients, patient_id)
    count = len([a for a in appointments if a.patient_id == patient.id])
    if count:
        raise HospitalError("Cannot delete " + patient.id + ": the patient has "
                            + str(count) + " appointment(s) on record.")
    remaining = [p for p in patients if p.id != patient.id]
    save_patients(remaining, filepath)
    patients.remove(patient)


def history_key(record):
    # appointments sort by time, a bill goes after the appointments of its day
    day = datetime.strptime(record.date, "%d-%m-%Y")
    if isinstance(record, Appointment):
        return (day, 0, record.time)
    return (day, 1, "")


def get_patient_history(patients, appointments, bills, patient_id):
    patient = find_patient(patients, patient_id)
    records = [a for a in appointments if a.patient_id == patient.id]
    records += [b for b in bills if b.patient_id == patient.id]
    records.sort(key=history_key)
    return patient, records


def is_duplicate_slot(appointments, doctor_name, date_str, time_str, exclude_id=None):
    """
    >>> a = Appointment("APT001", "PAT001", "Mehta", "Cardiology", "20-12-2026", "10:30")
    >>> is_duplicate_slot([a], "MEHTA", "20-12-2026", "10:30")
    True
    >>> is_duplicate_slot([a], "Mehta", "20-12-2026", "11:00")
    False
    >>> is_duplicate_slot([a], "Mehta", "20-12-2026", "10:30", exclude_id="APT001")
    False
    """
    doctor = doctor_name.strip().lower()
    for a in appointments:
        if a.status == "Cancelled" or a.id == exclude_id:
            continue
        if a.doctor_name.lower() == doctor and a.date == date_str.strip() and a.time == time_str.strip():
            return True
    return False


def find_appointment(appointments, apt_id):
    target = apt_id.strip().upper()
    for a in appointments:
        if a.id == target:
            return a
    raise HospitalError("Unknown appointment: " + apt_id.strip())


def check_appointment_fields(doctor_name, category, date_str, time_str):
    if not doctor_name.strip():
        raise HospitalError("Doctor name is required.")
    if category not in CATEGORIES:
        raise HospitalError("Choose a category.")
    if not validate_date(date_str):
        raise HospitalError("Date must be a real date in DD-MM-YYYY format.")
    if not validate_time(time_str):
        raise HospitalError("Time must be 24-hour HH:MM.")


def book_appointment(patients, appointments, patient_id, doctor_name, category, date_str,
                     time_str, notes="", apt_id=None, filepath=APPOINTMENTS_FILE):
    patient = find_patient(patients, patient_id)
    check_appointment_fields(doctor_name, category, date_str, time_str)
    if apt_id:
        apt_id = apt_id.strip()
        if not validate_appointment_id(apt_id):
            raise HospitalError("Appointment ID must look like APT001.")
        if any(a.id == apt_id for a in appointments):
            raise HospitalError("Appointment ID already exists.")
    else:
        apt_id = generate_id(appointments, "APT")
    if is_duplicate_slot(appointments, doctor_name, date_str, time_str):
        raise HospitalError("This doctor already has an appointment on that date and time.")
    apt = Appointment(apt_id, patient.id, doctor_name.strip(), category, date_str.strip(),
                      time_str.strip(), "Scheduled", notes.strip())
    save_appointments(appointments + [apt], filepath)
    appointments.append(apt)
    return apt


def update_appointment(appointments, apt_id, doctor_name, category, date_str, time_str,
                       notes="", filepath=APPOINTMENTS_FILE):
    apt = find_appointment(appointments, apt_id)
    if apt.status != "Scheduled":
        raise HospitalError("Only a Scheduled appointment can be updated.")
    check_appointment_fields(doctor_name, category, date_str, time_str)
    if is_duplicate_slot(appointments, doctor_name, date_str, time_str, exclude_id=apt.id):
        raise HospitalError("This doctor already has an appointment on that date and time.")
    old = (apt.doctor_name, apt.category, apt.date, apt.time, apt.notes)
    apt.doctor_name = doctor_name.strip()
    apt.category = category
    apt.date = date_str.strip()
    apt.time = time_str.strip()
    apt.notes = notes.strip()
    try:
        save_appointments(appointments, filepath)
    except OSError:
        apt.doctor_name, apt.category, apt.date, apt.time, apt.notes = old
        raise
    return apt


def cancel_appointment(appointments, apt_id, filepath=APPOINTMENTS_FILE):
    apt = find_appointment(appointments, apt_id)
    if apt.status != "Scheduled":
        raise HospitalError("Only a Scheduled appointment can be cancelled.")
    old_status = apt.status
    apt.status = "Cancelled"
    try:
        save_appointments(appointments, filepath)
    except OSError:
        apt.status = old_status
        raise
    return apt


def complete_appointment(appointments, bills, apt_id, notes=None,
                         appointments_path=APPOINTMENTS_FILE, billing_path=BILLING_FILE):
    apt = find_appointment(appointments, apt_id)
    if apt.status != "Scheduled":
        raise HospitalError("Only a Scheduled appointment can be completed.")
    bill = Bill(generate_id(bills, "BIL"), apt.id, apt.patient_id,
                CATEGORY_FEES[apt.category], apt.date)
    old_status, old_notes = apt.status, apt.notes
    apt.status = "Completed"
    if notes is not None:
        apt.notes = notes.strip()
    try:
        save_appointments(appointments, appointments_path)
    except OSError:
        apt.status, apt.notes = old_status, old_notes
        raise
    try:
        save_bills(bills + [bill], billing_path)
    except OSError:
        apt.status, apt.notes = old_status, old_notes
        try:
            save_appointments(appointments, appointments_path)
        except OSError:
            # the file may still say Completed, so tell the user to check it
            raise HospitalError("Bill was not saved and appointments.json could not be reset. "
                                "Check the file before continuing.")
        raise
    bills.append(bill)
    return apt, bill


def appointments_on_date(appointments, date_str):
    if not validate_date(date_str):
        raise HospitalError("Date must be a real date in DD-MM-YYYY format.")
    for apt in appointments:
        if apt.date == date_str.strip():
            yield apt


def get_doctor_counts(appointments):
    """
    >>> a = Appointment("APT001", "PAT001", "Mehta", "Cardiology", "20-12-2026", "10:00")
    >>> b = Appointment("APT002", "PAT001", "Mehta", "Cardiology", "20-12-2026", "11:00", "Cancelled")
    >>> get_doctor_counts([a, b])
    [('Mehta', 1)]
    """
    active = [a for a in appointments if a.status != "Cancelled"]
    # doctor names are grouped without case, the first spelling is shown
    shown = {a.doctor_name.lower(): a.doctor_name for a in reversed(active)}
    counts = Counter(a.doctor_name.lower() for a in active)
    pairs = [(shown[key], n) for key, n in counts.items()]
    pairs.sort(key=lambda p: (-p[1], p[0].lower()))
    return pairs


def get_top_doctors(appointments, n=3):
    return get_doctor_counts(appointments)[:n]


def get_total_revenue(bills):
    return sum(b.amount for b in bills)


def get_most_common_category(appointments):
    counts = Counter(a.category for a in appointments if a.status != "Cancelled")
    if not counts:
        return None, 0
    return counts.most_common(1)[0]


def get_average_billing(bills):
    # average of the total billed to each patient who has a bill
    patient_ids = {b.patient_id for b in bills}
    if not patient_ids:
        return 0.0
    totals = {pid: sum(b.amount for b in bills if b.patient_id == pid) for pid in patient_ids}
    return sum(totals.values()) / len(totals)


def get_daily_and_monthly_stats(appointments):
    active = [a for a in appointments if a.status != "Cancelled"]
    daily = Counter(a.date for a in active)
    monthly = Counter(a.date[3:] for a in active)
    daily_list = sorted(daily.items(), key=lambda p: datetime.strptime(p[0], "%d-%m-%Y"))
    monthly_list = sorted(monthly.items(), key=lambda p: datetime.strptime(p[0], "%m-%Y"))
    return daily_list, monthly_list


def get_doctor_performance(appointments, bills):
    bill_by_apt = {b.appointment_id: b.amount for b in bills}
    shown = {a.doctor_name.lower(): a.doctor_name for a in reversed(appointments)}
    result = {name: {"appointments": 0, "completed": 0, "cancelled": 0, "revenue": 0.0}
              for name in shown.values()}
    for a in appointments:
        row = result[shown[a.doctor_name.lower()]]
        if a.status == "Cancelled":
            row["cancelled"] += 1
        else:
            row["appointments"] += 1
            if a.status == "Completed":
                row["completed"] += 1
        row["revenue"] += bill_by_apt.get(a.id, 0.0)
    return result


def make_report_text(patients, appointments, bills):
    daily, monthly = get_daily_and_monthly_stats(appointments)
    category, category_count = get_most_common_category(appointments)
    status_counts = Counter(a.status for a in appointments)
    lines = ["MediCare+ Hospital Report", "Generated: " + datetime.now().strftime("%d-%m-%Y %H:%M"), ""]
    lines.append("Patients registered: " + str(len(patients)))
    lines.append("Appointments total: " + str(len(appointments)))
    for status in ("Scheduled", "Completed", "Cancelled"):
        lines.append("  " + status + ": " + str(status_counts.get(status, 0)))
    lines.append("")
    lines.append("Bills issued: " + str(len(bills)))
    lines.append("Total revenue: Rs." + format(get_total_revenue(bills), ".2f"))
    lines.append("Average billing per patient: Rs." + format(get_average_billing(bills), ".2f"))
    if category:
        lines.append("Most common category: " + category + " (" + str(category_count) + ")")
    else:
        lines.append("Most common category: none")
    lines.append("")
    lines.append("Top 3 doctors by appointments:")
    for name, n in get_top_doctors(appointments):
        lines.append("  " + name + ": " + str(n))
    lines.append("")
    lines.append("Doctor performance (appointments, completed, cancelled, revenue):")
    for name, row in get_doctor_performance(appointments, bills).items():
        lines.append("  " + name + ": " + str(row["appointments"]) + ", " + str(row["completed"])
                     + ", " + str(row["cancelled"]) + ", Rs." + format(row["revenue"], ".2f"))
    lines.append("")
    lines.append("Appointments per day:")
    for day, n in daily:
        lines.append("  " + day + ": " + str(n))
    lines.append("Appointments per month:")
    for month, n in monthly:
        lines.append("  " + month + ": " + str(n))
    return "\n".join(lines) + "\n"


def generate_report(patients, appointments, bills, filepath=REPORT_FILE):
    text = make_report_text(patients, appointments, bills)
    with open(filepath, "w") as f:
        f.write(text)
    return filepath, text