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
DOCTORS_FILE = os.path.join(BASE_DIR, "doctors.csv")
REPORT_FILE = os.path.join(BASE_DIR, "hospital_report.txt")

GENDERS = ["Male", "Female", "Other"]
STATUSES = ["Scheduled", "Completed", "Cancelled"]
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
DOCTOR_FIELDS = ["id", "name", "specialty", "contact", "room", "days", "hours"]


class HospitalError(Exception):
    """Signals a validation or business rule error."""
    pass


def clean_doctor_name(name):
    """Strips extra spaces and any leading Dr. prefix from a doctor name."""
    # remove leading "Dr." or "Dr" (any case) and extra spaces
    text = name.strip()
    while True:
        cleaned = re.sub(r"^dr\.?(?:\s+|$)", "", text, flags=re.IGNORECASE).strip()
        if cleaned == text:
            return cleaned
        text = cleaned


class Record:
    """Represents a hospital record with an ID and a short description."""
    def __init__(self, record_id):
        """Initializes the record with its unique ID."""
        self.id = record_id

    def describe(self):
        """Returns a short text label for the record."""
        return "Record " + self.id


class Patient(Record):
    """Stores a registered patient's personal details."""
    def __init__(self, patient_id, name, age, gender, contact, address):
        """Initializes a patient with ID, name, age, gender, contact, and address."""
        super().__init__(patient_id)
        self.name = name
        self.age = int(age)
        self.gender = gender
        self.contact = contact
        self.address = address

    def describe(self):
        """Returns a one-line summary of the patient."""
        return "Patient " + self.id + ": " + self.name + " (" + str(self.age) + ", " + self.gender + ")"

    def to_dict(self):
        """Converts the patient record to a dictionary for CSV storage."""
        return {"id": self.id, "name": self.name, "age": self.age, "gender": self.gender,
                "contact": self.contact, "address": self.address}

    @classmethod
    def from_dict(cls, d):
        """Creates a Patient object from a dictionary row."""
        return cls(d["id"], d["name"], d["age"], d["gender"], d["contact"], d["address"])


class Appointment(Record):
    """Stores a scheduled, completed, or cancelled appointment."""
    def __init__(self, apt_id, patient_id, doctor_name, category, date, time,
                 status="Scheduled", notes="", doctor_id=""):
        """Initializes an appointment with patient, doctor, schedule, status, and notes."""
        super().__init__(apt_id)
        self.patient_id = patient_id
        self.doctor_id = doctor_id
        self.doctor_name = clean_doctor_name(doctor_name)
        self.category = category
        self.date = date
        self.time = time
        self.status = status
        self.notes = notes

    def describe(self):
        """Returns a one-line summary of the appointment and any notes."""
        text = ("Appointment " + self.id + ": Dr. " + clean_doctor_name(self.doctor_name)
                + " (" + self.category + ") on " + self.date + " " + self.time
                + " [" + self.status + "]")
        if self.notes:
            text += " Notes: " + self.notes
        return text

    def to_dict(self):
        """Converts the appointment record to a dictionary for JSON storage."""
        return {"id": self.id, "patient_id": self.patient_id, "doctor_id": self.doctor_id,
                "doctor_name": self.doctor_name, "category": self.category, "date": self.date,
                "time": self.time, "status": self.status, "notes": self.notes}

    @classmethod
    def from_dict(cls, d):
        """Creates an Appointment object from a JSON dictionary."""
        return cls(d["id"], d["patient_id"], d["doctor_name"], d["category"], d["date"],
                   d["time"], d.get("status", "Scheduled"), d.get("notes", ""),
                   d.get("doctor_id", ""))


class Bill(Record):
    """Stores a billing record generated when an appointment is completed."""
    def __init__(self, bill_id, appointment_id, patient_id, amount, date):
        """Initializes a bill with ID, appointment, patient, amount, and date."""
        super().__init__(bill_id)
        self.appointment_id = appointment_id
        self.patient_id = patient_id
        self.amount = float(amount)
        self.date = date

    def describe(self):
        """Returns a one-line summary of the bill amount and date."""
        return ("Bill " + self.id + ": Rs." + format(self.amount, ".0f") + " for "
                + self.appointment_id + " on " + self.date)

    def to_dict(self):
        """Converts the bill record to a dictionary for CSV storage."""
        return {"id": self.id, "appointment_id": self.appointment_id,
                "patient_id": self.patient_id, "amount": self.amount, "date": self.date}

    @classmethod
    def from_dict(cls, d):
        """Creates a Bill object from a dictionary row."""
        return cls(d["id"], d["appointment_id"], d["patient_id"], d["amount"], d["date"])


class Doctor(Record):
    """Stores a registered doctor's specialty, contact, and schedule."""
    def __init__(self, doctor_id, name, specialty, contact, room, days, hours):
        """Initializes a doctor with ID, cleaned name, specialty, contact, and schedule."""
        super().__init__(doctor_id)
        self.name = clean_doctor_name(name)
        self.specialty = specialty
        self.contact = contact
        self.room = room
        self.days = days
        self.hours = hours

    def describe(self):
        """Returns a one-line summary of the doctor for display and dropdowns."""
        return (self.id + " Dr. " + clean_doctor_name(self.name) + ", " + self.specialty
                + ", " + self.room + ", " + self.days + " " + self.hours)

    def to_dict(self):
        """Converts the doctor record to a dictionary for CSV storage."""
        return {"id": self.id, "name": self.name, "specialty": self.specialty,
                "contact": self.contact, "room": self.room,
                "days": self.days, "hours": self.hours}

    @classmethod
    def from_dict(cls, d):
        """Creates a Doctor object from a dictionary row."""
        return cls(d["id"], d["name"], d["specialty"], d["contact"],
                   d["room"], d["days"], d["hours"])


def backup_bad_file(filepath):
    """Renames a broken data file to .bak and returns a warning message."""
    backup = os.path.splitext(filepath)[0] + ".bak"
    try:
        os.replace(filepath, backup)
    except OSError:
        return "Bad file " + os.path.basename(filepath) + " could not be backed up."
    return (os.path.basename(filepath) + " had bad content. Moved to "
            + os.path.basename(backup) + ". Starting empty.")


def save_csv(records, fields, filepath):
    """Writes a list of records to a CSV file with a header row."""
    with open(filepath, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for r in records:
            writer.writerow(r.to_dict())


def validate_loaded(record):
    """Checks that a loaded record has valid IDs, dates, times, and fields."""
    if isinstance(record, Patient):
        if (not validate_patient_id(record.id) or not record.name.strip()
                or record.age < 0 or record.age > 120 or record.gender not in GENDERS
                or not validate_contact(record.contact) or not record.address.strip()):
            raise ValueError("bad patient row")
    elif isinstance(record, Appointment):
        if (not validate_appointment_id(record.id) or not validate_patient_id(record.patient_id)
                or (record.doctor_id and not validate_doctor_id(record.doctor_id))
                or not record.doctor_name.strip() or record.category not in CATEGORIES
                or not validate_date(record.date) or not validate_time(record.time)
                or record.status not in STATUSES):
            raise ValueError("bad appointment row")
    elif isinstance(record, Bill):
        if (not validate_bill_id(record.id) or not validate_appointment_id(record.appointment_id)
                or not validate_patient_id(record.patient_id)
                or record.amount < 0 or not validate_date(record.date)):
            raise ValueError("bad bill row")
    elif isinstance(record, Doctor):
        if (not validate_doctor_id(record.id) or not record.name.strip()
                or record.specialty not in CATEGORIES or not validate_contact(record.contact)
                or not record.room.strip() or not record.days.strip()
                or not validate_hours(record.hours)):
            raise ValueError("bad doctor row")
    return record


def load_csv(filepath, fields, cls):
    """Loads and validates records from a CSV file, backing up broken files."""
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
            return [validate_loaded(cls.from_dict(row)) for row in reader], None
    except OSError:
        return [], "Could not read " + os.path.basename(filepath) + ". Starting empty."
    except (csv.Error, ValueError, KeyError, TypeError):
        return [], backup_bad_file(filepath)


def save_patients(patients, filepath=PATIENTS_FILE):
    """Saves all patient records to the patients CSV file."""
    save_csv(patients, PATIENT_FIELDS, filepath)


def load_patients(filepath=PATIENTS_FILE):
    """Loads all patient records from the patients CSV file."""
    return load_csv(filepath, PATIENT_FIELDS, Patient)


def save_bills(bills, filepath=BILLING_FILE):
    """Saves all bill records to the billing CSV file."""
    save_csv(bills, BILL_FIELDS, filepath)


def load_bills(filepath=BILLING_FILE):
    """Loads all bill records from the billing CSV file."""
    return load_csv(filepath, BILL_FIELDS, Bill)


def save_doctors(doctors, filepath=DOCTORS_FILE):
    """Saves all doctor records to the doctors CSV file."""
    save_csv(doctors, DOCTOR_FIELDS, filepath)


def load_doctors(filepath=DOCTORS_FILE):
    """Loads all doctor records from the doctors CSV file."""
    return load_csv(filepath, DOCTOR_FIELDS, Doctor)


def save_appointments(appointments, filepath=APPOINTMENTS_FILE):
    """Saves all appointment records to the appointments JSON file."""
    with open(filepath, "w") as f:
        json.dump([a.to_dict() for a in appointments], f, indent=2)


def load_appointments(filepath=APPOINTMENTS_FILE):
    """Loads and validates appointments from JSON, backing up broken files."""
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
        return [validate_loaded(Appointment.from_dict(d)) for d in raw], None
    except OSError:
        return [], "Could not read " + os.path.basename(filepath) + ". Starting empty."
    except (json.JSONDecodeError, ValueError, KeyError, TypeError):
        return [], backup_bad_file(filepath)


def load_all(patients_path=PATIENTS_FILE, appointments_path=APPOINTMENTS_FILE,
             billing_path=BILLING_FILE, doctors_path=DOCTORS_FILE):
    """Loads patients, appointments, bills, and doctors and collects warnings."""
    patients, w1 = load_patients(patients_path)
    appointments, w2 = load_appointments(appointments_path)
    bills, w3 = load_bills(billing_path)
    doctors, w4 = load_doctors(doctors_path)
    warnings = [w for w in (w1, w2, w3, w4) if w]
    return patients, appointments, bills, doctors, warnings


def validate_patient_id(pid):
    """Checks whether a string matches the PAT001 ID format."""
    return re.fullmatch(r"PAT\d{3}", pid.strip()) is not None


def validate_appointment_id(aid):
    """Checks whether a string matches the APT001 ID format."""
    return re.fullmatch(r"APT\d{3}", aid.strip()) is not None


def validate_doctor_id(did):
    """Checks whether a string matches the DOC001 ID format."""
    return re.fullmatch(r"DOC\d{3}", did.strip()) is not None


def validate_bill_id(bid):
    """Checks whether a string matches the BIL001 ID format."""
    return re.fullmatch(r"BIL\d{3}", bid.strip()) is not None


def validate_hours(hours_str):
    """Checks whether working hours match 24-hour HH:MM-HH:MM format."""
    return re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d-([01]\d|2[0-3]):[0-5]\d", hours_str.strip()) is not None


def validate_contact(contact):
    """Checks whether a contact number has exactly 10 digits."""
    return re.fullmatch(r"\d{10}", contact.strip()) is not None


def validate_date(date_str):
    """
    Checks whether a string is a real calendar date in DD-MM-YYYY format.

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
    Checks whether a string is a valid 24-hour HH:MM time.

    >>> validate_time("09:30")
    True
    >>> validate_time("24:00")
    False
    >>> validate_time("9:30")
    False
    """
    return re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", time_str.strip()) is not None


def parse_age(age):
    """Converts an age value to an integer between 0 and 120."""
    try:
        value = int(str(age).strip())
    except ValueError:
        raise HospitalError("Age must be a whole number.")
    if value < 0 or value > 120:
        raise HospitalError("Age must be from 0 to 120.")
    return value


def get_words(text):
    """Extracts lowercase alphanumeric words from text as a set."""
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def generate_id(records, prefix):
    """Returns the next 3-digit ID for a prefix and blocks overflow past 999."""
    nums = [int(r.id[len(prefix):]) for r in records
            if r.id.startswith(prefix) and r.id[len(prefix):].isdigit()]
    next_num = max(nums) + 1 if nums else 1
    if next_num >= 1000:
        raise HospitalError("No more IDs left for " + prefix + ". Contact the admin.")
    return prefix + format(next_num, "03d")


def find_patient(patients, patient_id):
    """Looks up a patient by ID without case sensitivity."""
    target = patient_id.strip().upper()
    for p in patients:
        if p.id == target:
            return p
    raise HospitalError("Unknown patient: " + patient_id.strip())


def find_doctor(doctors, doctor_id):
    """Looks up a doctor by ID without case sensitivity."""
    target = doctor_id.strip().upper()
    for d in doctors:
        if d.id == target:
            return d
    raise HospitalError("Unknown doctor: " + doctor_id.strip())


def register_doctor(doctors, name, specialty, contact, room, days, hours, doctor_id=None,
                    filepath=DOCTORS_FILE):
    """Validates and saves a new doctor record before adding it to memory."""
    clean_name = clean_doctor_name(name)
    if not clean_name:
        raise HospitalError("Doctor name is required.")
    if any(clean_doctor_name(d.name).lower() == clean_name.lower() for d in doctors):
        raise HospitalError("Doctor already registered.")
    if specialty not in CATEGORIES:
        raise HospitalError("Choose a specialty.")
    if not validate_contact(contact):
        raise HospitalError("Contact must be exactly 10 digits.")
    if not room.strip():
        raise HospitalError("Room is required.")
    if not days.strip():
        raise HospitalError("Days are required.")
    if not validate_hours(hours):
        raise HospitalError("Hours must be HH:MM-HH:MM (24 hour).")
    if doctor_id:
        doctor_id = doctor_id.strip().upper()
        if not validate_doctor_id(doctor_id):
            raise HospitalError("Doctor ID must look like DOC001.")
        if any(d.id == doctor_id for d in doctors):
            raise HospitalError("Doctor ID already exists.")
    else:
        doctor_id = generate_id(doctors, "DOC")
    doctor = Doctor(doctor_id, clean_name, specialty, contact.strip(),
                    room.strip(), days.strip(), hours.strip())
    save_doctors(doctors + [doctor], filepath)
    doctors.append(doctor)
    return doctor


def get_doctor_choices(doctors):
    """
    Returns formatted description strings for the doctor dropdown.

    >>> d = Doctor("DOC001", "Mehta", "Cardiology", "9876543210", "Room 3", "Mon-Fri", "09:00-13:00")
    >>> get_doctor_choices([d])
    ['DOC001 Dr. Mehta, Cardiology, Room 3, Mon-Fri 09:00-13:00']
    """
    return [d.describe() for d in doctors]


def check_patient_fields(name, age, gender, contact, address):
    """Validates patient fields and returns the parsed integer age."""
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
    """Validates and saves a new patient before adding it to memory."""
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
    """Filters patients whose ID or name matches a search query."""
    words = get_words(query)
    q = query.strip().lower()
    match = lambda p: (q in p.id.lower() or q in p.name.lower()
                       or (words and words <= get_words(p.name)))
    return list(filter(match, patients))


def update_patient(patients, patient_id, name, age, gender, contact, address,
                   filepath=PATIENTS_FILE):
    """Validates and saves changes to an existing patient record."""
    patient = find_patient(patients, patient_id)
    age = check_patient_fields(name, age, gender, contact, address)
    updated = Patient(patient.id, name.strip(), age, gender, contact.strip(), address.strip())
    save_patients([updated if p is patient else p for p in patients], filepath)
    patient.name = updated.name
    patient.age = updated.age
    patient.gender = updated.gender
    patient.contact = updated.contact
    patient.address = updated.address
    return patient


def delete_patient(patients, appointments, patient_id, filepath=PATIENTS_FILE):
    """Removes a patient if they have no appointments and saves the CSV."""
    patient = find_patient(patients, patient_id)
    count = len([a for a in appointments if a.patient_id == patient.id])
    if count:
        raise HospitalError("Cannot delete " + patient.id + ": the patient has "
                            + str(count) + " appointment(s) on record.")
    remaining = [p for p in patients if p.id != patient.id]
    save_patients(remaining, filepath)
    patients.remove(patient)


def history_key(record):
    """Returns a sort key placing appointments and bills in chronological order."""
    # appointments sort by time, a bill goes after the appointments of its day
    day = datetime.strptime(record.date, "%d-%m-%Y")
    if isinstance(record, Appointment):
        return (day, 0, record.time)
    return (day, 1, "")


def get_patient_history(patients, appointments, bills, patient_id):
    """Returns a patient and their appointments and bills sorted by date."""
    patient = find_patient(patients, patient_id)
    records = [a for a in appointments if a.patient_id == patient.id]
    records += [b for b in bills if b.patient_id == patient.id]
    records.sort(key=history_key)
    return patient, records


def is_duplicate_slot(appointments, doctor_name, date_str, time_str, exclude_id=None, doctor_id=""):
    """
    Checks if an active appointment already exists for that doctor and slot.

    >>> a = Appointment("APT001", "PAT001", "Mehta", "Cardiology", "20-12-2026", "10:30")
    >>> is_duplicate_slot([a], "MEHTA", "20-12-2026", "10:30")
    True
    >>> is_duplicate_slot([a], "Mehta", "20-12-2026", "11:00")
    False
    >>> is_duplicate_slot([a], "Mehta", "20-12-2026", "10:30", exclude_id="APT001")
    False
    """
    doctor = clean_doctor_name(doctor_name).lower()
    target_id = doctor_id.strip().upper()
    for a in appointments:
        if a.status == "Cancelled" or a.id == exclude_id:
            continue
        if a.date != date_str.strip() or a.time != time_str.strip():
            continue
        if target_id and a.doctor_id:
            if a.doctor_id.upper() == target_id:
                return True
        elif clean_doctor_name(a.doctor_name).lower() == doctor:
            return True
    return False


def find_appointment(appointments, apt_id):
    """Looks up an appointment by ID without case sensitivity."""
    target = apt_id.strip().upper()
    for a in appointments:
        if a.id == target:
            return a
    raise HospitalError("Unknown appointment: " + apt_id.strip())


def check_appointment_fields(doctor_name, category, date_str, time_str):
    """Validates doctor name, category, date, and time for an appointment."""
    if not doctor_name.strip():
        raise HospitalError("Doctor name is required.")
    if category not in CATEGORIES:
        raise HospitalError("Choose a category.")
    if not validate_date(date_str):
        raise HospitalError("Date must be a real date in DD-MM-YYYY format.")
    if not validate_time(time_str):
        raise HospitalError("Time must be 24-hour HH:MM.")


def book_appointment(patients, appointments, doctors, patient_id, doctor_id, category, date_str,
                     time_str, notes="", apt_id=None, filepath=APPOINTMENTS_FILE):
    """Validates and saves a new appointment after checking for slot conflicts."""
    patient = find_patient(patients, patient_id)
    doctor = find_doctor(doctors, doctor_id)
    check_appointment_fields(doctor.name, category, date_str, time_str)
    if apt_id:
        apt_id = apt_id.strip()
        if not validate_appointment_id(apt_id):
            raise HospitalError("Appointment ID must look like APT001.")
        if any(a.id == apt_id for a in appointments):
            raise HospitalError("Appointment ID already exists.")
    else:
        apt_id = generate_id(appointments, "APT")
    if is_duplicate_slot(appointments, doctor.name, date_str, time_str, doctor_id=doctor.id):
        raise HospitalError("This doctor already has an appointment at "
                            + time_str.strip() + " on " + date_str.strip() + ".")
    apt = Appointment(apt_id, patient.id, doctor.name, category, date_str.strip(),
                      time_str.strip(), "Scheduled", notes.strip(), doctor.id)
    save_appointments(appointments + [apt], filepath)
    appointments.append(apt)
    return apt


def update_appointment(appointments, doctors, apt_id, doctor_id, category, date_str, time_str,
                       notes="", filepath=APPOINTMENTS_FILE):
    """Validates and saves updates to a scheduled appointment."""
    apt = find_appointment(appointments, apt_id)
    if apt.status != "Scheduled":
        raise HospitalError("Only a Scheduled appointment can be updated.")
    doctor = find_doctor(doctors, doctor_id)
    check_appointment_fields(doctor.name, category, date_str, time_str)
    if is_duplicate_slot(appointments, doctor.name, date_str, time_str,
                         exclude_id=apt.id, doctor_id=doctor.id):
        raise HospitalError("This doctor already has an appointment at "
                            + time_str.strip() + " on " + date_str.strip() + ".")
    updated = Appointment(apt.id, apt.patient_id, doctor.name, category, date_str.strip(),
                          time_str.strip(), apt.status, notes.strip(), doctor.id)
    save_appointments([updated if a is apt else a for a in appointments], filepath)
    apt.doctor_id = updated.doctor_id
    apt.doctor_name = updated.doctor_name
    apt.category = updated.category
    apt.date = updated.date
    apt.time = updated.time
    apt.notes = updated.notes
    return apt


def cancel_appointment(appointments, apt_id, filepath=APPOINTMENTS_FILE):
    """Marks a scheduled appointment as Cancelled and saves the file."""
    apt = find_appointment(appointments, apt_id)
    if apt.status != "Scheduled":
        raise HospitalError("Only a Scheduled appointment can be cancelled.")
    updated = Appointment(apt.id, apt.patient_id, apt.doctor_name, apt.category, apt.date,
                          apt.time, "Cancelled", apt.notes, apt.doctor_id)
    save_appointments([updated if a is apt else a for a in appointments], filepath)
    apt.status = "Cancelled"
    return apt


def complete_appointment(appointments, bills, apt_id, notes=None,
                         appointments_path=APPOINTMENTS_FILE, billing_path=BILLING_FILE):
    """Marks an appointment Completed, creates its bill, and saves both files."""
    apt = find_appointment(appointments, apt_id)
    if apt.status != "Scheduled":
        raise HospitalError("Only a Scheduled appointment can be completed.")
    bill = Bill(generate_id(bills, "BIL"), apt.id, apt.patient_id,
                CATEGORY_FEES[apt.category], apt.date)
    new_notes = notes.strip() if (notes is not None and notes.strip()) else apt.notes
    updated = Appointment(apt.id, apt.patient_id, apt.doctor_name, apt.category, apt.date,
                          apt.time, "Completed", new_notes, apt.doctor_id)
    save_appointments([updated if a is apt else a for a in appointments], appointments_path)
    try:
        save_bills(bills + [bill], billing_path)
    except OSError:
        try:
            save_appointments(appointments, appointments_path)
        except OSError:
            # the file may still say Completed, so tell the user to check it
            raise HospitalError("Bill was not saved and appointments.json could not be reset. "
                                "Check the file before continuing.")
        raise
    apt.status = "Completed"
    apt.notes = new_notes
    bills.append(bill)
    return apt, bill


def appointments_on_date(appointments, date_str):
    """Yields all appointments scheduled on a given DD-MM-YYYY date."""
    if not validate_date(date_str):
        raise HospitalError("Date must be a real date in DD-MM-YYYY format.")
    for apt in appointments:
        if apt.date == date_str.strip():
            yield apt


def doctor_group_key(apt):
    """Returns the grouping key for a doctor using ID or cleaned name."""
    if apt.doctor_id:
        return apt.doctor_id.upper()
    return clean_doctor_name(apt.doctor_name).lower()


def get_doctor_counts(appointments):
    """
    Counts non-cancelled appointments per doctor, sorted highest first.

    >>> a = Appointment("APT001", "PAT001", "Mehta", "Cardiology", "20-12-2026", "10:00")
    >>> b = Appointment("APT002", "PAT001", "Mehta", "Cardiology", "20-12-2026", "11:00", "Cancelled")
    >>> get_doctor_counts([a, b])
    [('Mehta', 1)]
    """
    active = [a for a in appointments if a.status != "Cancelled"]
    # group by doctor_id when present, otherwise by name without case
    shown = {doctor_group_key(a): a.doctor_name for a in reversed(active)}
    counts = Counter(doctor_group_key(a) for a in active)
    pairs = [(shown[key], n) for key, n in counts.items()]
    pairs.sort(key=lambda p: (-p[1], p[0].lower()))
    return pairs


def get_top_doctors(appointments, n=3):
    """Returns the top doctors by non-cancelled appointment count."""
    return get_doctor_counts(appointments)[:n]


def get_total_revenue(bills):
    """Returns the sum of all bill amounts."""
    return sum(b.amount for b in bills)


def get_most_common_category(appointments):
    """Returns the most common non-cancelled appointment category and its count."""
    counts = Counter(a.category for a in appointments if a.status != "Cancelled")
    if not counts:
        return None, 0
    return counts.most_common(1)[0]


def get_average_billing(bills):
    """Returns the average total billed per patient who has at least one bill."""
    # average of the total billed to each patient who has a bill
    patient_ids = {b.patient_id for b in bills}
    if not patient_ids:
        return 0.0
    totals = {pid: sum(b.amount for b in bills if b.patient_id == pid) for pid in patient_ids}
    return sum(totals.values()) / len(totals)


def get_daily_and_monthly_stats(appointments):
    """Returns chronological daily and monthly non-cancelled appointment counts."""
    active = [a for a in appointments if a.status != "Cancelled"]
    daily = Counter(a.date for a in active)
    monthly = Counter(a.date[3:] for a in active)
    daily_list = sorted(daily.items(), key=lambda p: datetime.strptime(p[0], "%d-%m-%Y"))
    monthly_list = sorted(monthly.items(), key=lambda p: datetime.strptime(p[0], "%m-%Y"))
    return daily_list, monthly_list


def get_doctor_performance(appointments, bills):
    """Builds per-doctor totals for appointments, completed, cancelled, and revenue."""
    bill_by_apt = {b.appointment_id: b.amount for b in bills}
    shown = {doctor_group_key(a): a.doctor_name for a in reversed(appointments)}
    result = {name: {"appointments": 0, "completed": 0, "cancelled": 0, "revenue": 0.0}
              for name in shown.values()}
    for a in appointments:
        row = result[shown[doctor_group_key(a)]]
        if a.status == "Cancelled":
            row["cancelled"] += 1
        else:
            row["appointments"] += 1
            if a.status == "Completed":
                row["completed"] += 1
        row["revenue"] += bill_by_apt.get(a.id, 0.0)
    return result


def make_report_text(patients, appointments, bills):
    """Builds the plain-text hospital activity and revenue report."""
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
    """Writes the hospital report to a text file and returns its path and text."""
    text = make_report_text(patients, appointments, bills)
    with open(filepath, "w") as f:
        f.write(text)
    return filepath, text