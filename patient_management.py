import csv
import os
import json

DATA_FOLDER = "data"
PATIENT_FILE = os.path.join(DATA_FOLDER, "patients.csv")
MEDICAL_FILE = os.path.join(DATA_FOLDER, "medical_records.json")


class PatientManagement:

    def __init__(self):
        os.makedirs(DATA_FOLDER, exist_ok=True)

        if not os.path.exists(PATIENT_FILE):
            with open(PATIENT_FILE, "w", newline="") as file:
                writer = csv.writer(file)
                writer.writerow([
                    "Patient_ID", "Name", "Age",
                    "Gender", "Contact", "Address"
                ])

        if not os.path.exists(MEDICAL_FILE):
            with open(MEDICAL_FILE, "w") as file:
                json.dump([], file)

    def load_patients(self):
        with open(PATIENT_FILE, "r") as file:
            return list(csv.DictReader(file))

    def register_patient(self):
        patients = self.load_patients()

        patient_id = input("Enter Patient ID: ").strip()

        if any(p["Patient_ID"] == patient_id for p in patients):
            print("Patient ID already exists!")
            return

        name = input("Enter Name: ").strip()
        age = input("Enter Age: ").strip()
        gender = input("Enter Gender: ").strip()
        contact = input("Enter Contact Number: ").strip()
        address = input("Enter Address: ").strip()

        if not name or not address or not patient_id:
            print("Required fields cannot be empty!")
            return

        if not age.isdigit() or not 0 < int(age) <= 130:
            print("Invalid age!")
            return

        if not contact.isdigit() or len(contact) < 7:
            print("Invalid contact number!")
            return

        with open(PATIENT_FILE, "a", newline="") as file:
            writer = csv.writer(file)
            writer.writerow([
                patient_id, name, age,
                gender, contact, address
            ])

        print("Patient registered successfully!")

    def display_patients(self):
        patients = self.load_patients()

        if not patients:
            print("No patients registered.")
            return

        for p in patients:
            print("\n----------------------------")
            for key, value in p.items():
                print(f"{key}: {value}")

    def search_patient(self):
        patients = self.load_patients()

        search = input("Enter Patient ID or Name: ").strip().lower()

        results = [
            p for p in patients
            if search == p["Patient_ID"].lower()
            or search in p["Name"].lower()
        ]

        if results:
            for p in results:
                print(p)
        else:
            print("Patient not found!")

    def update_patient(self):
        patients = self.load_patients()

        patient_id = input("Enter Patient ID to update: ").strip()

        for p in patients:
            if p["Patient_ID"] == patient_id:

                print("Leave blank to keep existing information.")

                for field in [
                    "Name", "Age", "Gender", "Contact", "Address"
                ]:
                    new_value = input(
                        f"Enter new {field} ({p[field]}): "
                    ).strip()

                    if new_value:
                        if field == "Age":
                            if not new_value.isdigit() or not (
                                0 < int(new_value) <= 130
                            ):
                                print("Invalid age. Keeping old value.")
                                continue

                        if field == "Contact":
                            if not new_value.isdigit() or len(new_value) < 7:
                                print("Invalid contact. Keeping old value.")
                                continue

                        p[field] = new_value

                self.save_patients(patients)
                print("Patient updated successfully!")
                return

        print("Patient not found!")

    def save_patients(self, patients):
        with open(PATIENT_FILE, "w", newline="") as file:
            fields = [
                "Patient_ID", "Name", "Age",
                "Gender", "Contact", "Address"
            ]

            writer = csv.DictWriter(file, fieldnames=fields)
            writer.writeheader()
            writer.writerows(patients)

    def delete_patient(self):
        patients = self.load_patients()

        patient_id = input("Enter Patient ID to delete: ").strip()

        updated = [
            p for p in patients
            if p["Patient_ID"] != patient_id
        ]

        if len(updated) == len(patients):
            print("Patient not found!")
            return

        self.save_patients(updated)

        print("Patient deleted successfully!")

    def add_medical_record(self):
        patients = self.load_patients()

        patient_id = input("Enter Patient ID: ").strip()

        if not any(p["Patient_ID"] == patient_id for p in patients):
            print("Patient is not registered!")
            return

        diagnosis = input("Enter Diagnosis: ").strip()
        treatment = input("Enter Treatment: ").strip()
        doctor = input("Enter Doctor Name: ").strip()

        import datetime

        record = {
            "Patient_ID": patient_id,
            "Date": datetime.date.today().isoformat(),
            "Doctor": doctor,
            "Diagnosis": diagnosis,
            "Treatment": treatment
        }

        with open(MEDICAL_FILE, "r") as file:
            records = json.load(file)

        records.append(record)

        with open(MEDICAL_FILE, "w") as file:
            json.dump(records, file, indent=4)

        print("Medical record added successfully!")

    def display_medical_history(self):
        patient_id = input("Enter Patient ID: ").strip()

        with open(MEDICAL_FILE, "r") as file:
            records = json.load(file)

        history = [
            r for r in records
            if r["Patient_ID"] == patient_id
        ]

        if not history:
            print("No medical history found.")
            return

        for record in history:
            print("\n----------------------------")
            for key, value in record.items():
                print(f"{key}: {value}")
