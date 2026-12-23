import json
import os
from collections import Counter
from datetime import datetime

DATA_FILE = "hospital.json"
FEES = {"General Medicine": 300, "Cardiology": 800, "Orthopedics": 600,
        "Pediatrics": 400, "Dermatology": 500, "Other": 350}


def load():
    """Reads hospital.json, or returns empty lists if it is missing or bad.
    A bad file is renamed to hospital.bak so it is not overwritten."""
    empty = {"patients": [], "doctors": [], "appointments": [], "bills": []}
    if not os.path.exists(DATA_FILE):
        return empty
    try:
        with open(DATA_FILE) as f:
            return json.load(f)
    except ValueError:
        os.replace(DATA_FILE, "hospital.bak")
        print("hospital.json was bad. Moved to hospital.bak. Starting empty.")
        return empty


def save(data):
    """Writes all the data to hospital.json."""
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)


def ask(text):
    """Shows a prompt and returns what the user typed, without extra spaces."""
    return input(text + ": ").strip()


def next_id(items, prefix):
    """Returns the next ID for a list, such as PAT004 after three patients."""
    return prefix + str(len(items) + 1).zfill(3)


def find(items, item_id):
    """Returns the record with this ID, ignoring case, or None if not found."""
    for item in items:
        if item["id"] == item_id.upper():
            return item
    return None


def register_patient(data):
    """Asks for patient details, checks them, and saves a new patient."""
    name = ask("Name")
    age = ask("Age")
    contact = ask("Contact (10 digits)")
    if not name or not age.isdigit() or len(contact) != 10 or not contact.isdigit():
        print("Invalid name, age, or contact.")
        return
    patient = {"id": next_id(data["patients"], "PAT"), "name": name,
               "age": int(age), "contact": contact}
    data["patients"].append(patient)
    save(data)
    print("Patient registered. ID:", patient["id"])


def register_doctor(data):
    """Asks for doctor details, checks the specialty, and saves a new doctor.
    A leading "Dr. " is removed so the display can add it once."""
    name = ask("Doctor name (e.g. Mehta)")
    if name.lower().startswith("dr. "):
        name = name[4:]
    print("Specialties:", ", ".join(FEES))
    specialty = ask("Specialty")
    room = ask("Room (e.g. Room 3)")
    hours = ask("Hours (e.g. 09:00-13:00)")
    if not name or specialty not in FEES or not room or not hours:
        print("Invalid doctor details.")
        return
    doctor = {"id": next_id(data["doctors"], "DOC"), "name": name,
              "specialty": specialty, "room": room, "hours": hours}
    data["doctors"].append(doctor)
    save(data)
    print("Doctor registered. ID:", doctor["id"])


def show_doctors(data):
    """Prints every doctor on one line each."""
    if not data["doctors"]:
        print("No doctors yet.")
    for d in data["doctors"]:
        print(d["id"], "Dr.", d["name"], "|", d["specialty"], "|", d["room"], "|", d["hours"])


def book_appointment(data):
    """Books an appointment after checking the patient, doctor, date, and free time slot."""
    show_doctors(data)
    patient_id = ask("Patient ID")
    doctor_id = ask("Doctor ID")
    date = ask("Date (DD-MM-YYYY)")
    time = ask("Time (HH:MM)")
    patient = find(data["patients"], patient_id)
    doctor = find(data["doctors"], doctor_id)
    if patient is None or doctor is None:
        print("Unknown patient or doctor.")
        return
    try:
        datetime.strptime(date + " " + time, "%d-%m-%Y %H:%M")
    except ValueError:
        print("Invalid date or time.")
        return
    for a in data["appointments"]:
        if (a["doctor_id"] == doctor["id"] and a["date"] == date and a["time"] == time
                and a["status"] != "Cancelled"):
            print("This doctor already has an appointment at", time, "on", date + ".")
            return
    apt = {"id": next_id(data["appointments"], "APT"), "patient_id": patient["id"],
           "doctor_id": doctor["id"], "category": doctor["specialty"],
           "date": date, "time": time, "status": "Scheduled", "notes": ""}
    data["appointments"].append(apt)
    save(data)
    print("Appointment booked. ID:", apt["id"])


def find_scheduled(data):
    """Asks for an appointment ID and returns it only if it is still Scheduled."""
    apt = find(data["appointments"], ask("Appointment ID"))
    if apt is None or apt["status"] != "Scheduled":
        print("No scheduled appointment with that ID.")
        return None
    return apt


def cancel_appointment(data):
    """Marks a Scheduled appointment as Cancelled."""
    apt = find_scheduled(data)
    if apt:
        apt["status"] = "Cancelled"
        save(data)
        print("Appointment cancelled.")


def complete_appointment(data):
    """Marks a Scheduled appointment as Completed and creates its bill."""
    apt = find_scheduled(data)
    if apt is None:
        return
    notes = ask("Notes (optional)")
    apt["status"] = "Completed"
    if notes:
        apt["notes"] = notes
    bill = {"id": next_id(data["bills"], "BIL"), "appointment_id": apt["id"],
            "patient_id": apt["patient_id"], "amount": FEES[apt["category"]],
            "date": apt["date"]}
    data["bills"].append(bill)
    save(data)
    print("Completed. Bill", bill["id"], "amount Rs.", bill["amount"])


def daily_appointments(data):
    """Prints all appointments on one date, sorted by time."""
    date = ask("Date (DD-MM-YYYY)")
    rows = [a for a in data["appointments"] if a["date"] == date]
    for a in sorted(rows, key=lambda a: a["time"]):
        print(a["time"], a["id"], a["patient_id"], a["doctor_id"], a["status"], a["notes"])
    if not rows:
        print("No appointments on that date.")


def patient_history(data):
    """Prints one patient's details, appointments, and bills."""
    patient = find(data["patients"], ask("Patient ID"))
    if patient is None:
        print("Unknown patient.")
        return
    print(patient["id"], patient["name"], patient["age"], "years")
    for a in data["appointments"]:
        if a["patient_id"] == patient["id"]:
            print(" ", a["date"], a["time"], a["id"], a["status"], a["notes"])
    for b in data["bills"]:
        if b["patient_id"] == patient["id"]:
            print(" ", b["date"], b["id"], "Rs.", b["amount"])


def report(data):
    """Prints totals, appointment counts by status, revenue, and the top 3 doctors."""
    print("Patients:", len(data["patients"]))
    print("Appointments by status:", dict(Counter(a["status"] for a in data["appointments"])))
    print("Total revenue: Rs.", sum(b["amount"] for b in data["bills"]))
    counts = Counter(a["doctor_id"] for a in data["appointments"] if a["status"] != "Cancelled")
    print("Top doctors (not cancelled):")
    for doctor_id, n in counts.most_common(3):
        doctor = find(data["doctors"], doctor_id)
        print(" ", doctor_id, doctor["name"] if doctor else "?", n)


ACTIONS = {
    "1": register_patient,
    "2": register_doctor,
    "3": show_doctors,
    "4": book_appointment,
    "5": cancel_appointment,
    "6": complete_appointment,
    "7": daily_appointments,
    "8": patient_history,
    "9": report,
}


def main():
    """Shows the menu in a loop and runs the chosen action until the user exits."""
    data = load()
    while True:
        print("\n1 Register patient   2 Register doctor   3 View doctors")
        print("4 Book appointment   5 Cancel appointment 6 Complete appointment")
        print("7 Daily appointments 8 Patient history    9 Report   0 Exit")
        choice = ask("Choose")
        if choice == "0":
            break
        if choice in ACTIONS:
            ACTIONS[choice](data)
        else:
            print("Not a valid choice.")
    print("Bye.")


if __name__ == "__main__":
    main()
