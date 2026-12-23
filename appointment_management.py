import json
import os
import csv
from datetime import datetime

DATA_FOLDER = "data"
APPOINTMENT_FILE = os.path.join(DATA_FOLDER, "appointments.json")
PATIENT_FILE = os.path.join(DATA_FOLDER, "patients.csv")
SCHEDULE_FILE = os.path.join(DATA_FOLDER, "doctor_schedules.json")


class AppointmentManagement:

    def __init__(self):
        os.makedirs(DATA_FOLDER, exist_ok=True)

        for path in [APPOINTMENT_FILE, SCHEDULE_FILE]:
            if not os.path.exists(path):
                with open(path, "w") as file:
                    json.dump([], file)

    def load_appointments(self):
        with open(APPOINTMENT_FILE, "r") as file:
            return json.load(file)

    def save_appointments(self, appointments):
        with open(APPOINTMENT_FILE, "w") as file:
            json.dump(appointments, file, indent=4)

    def verify_patient(self, patient_id):
        with open(PATIENT_FILE, "r") as file:
            patients = csv.DictReader(file)
            return any(
                p["Patient_ID"] == patient_id
                for p in patients
            )

    def set_doctor_schedule(self):
        doctor = input("Enter Doctor Name: ").strip()
        date = input("Enter Date (YYYY-MM-DD): ").strip()
        time = input("Enter Available Time (HH:MM): ").strip()

        try:
            datetime.strptime(date, "%Y-%m-%d")
            datetime.strptime(time, "%H:%M")
        except ValueError:
            print("Invalid date or time format!")
            return

        with open(SCHEDULE_FILE, "r") as file:
            schedules = json.load(file)

        schedules.append({
            "Doctor": doctor,
            "Date": date,
            "Time": time
        })

        with open(SCHEDULE_FILE, "w") as file:
            json.dump(schedules, file, indent=4)

        print("Doctor schedule added!")

    def add_appointment(self):
        appointments = self.load_appointments()

        appointment_id = input("Appointment ID: ").strip()

        if any(
            a["Appointment_ID"] == appointment_id
            for a in appointments
        ):
            print("Appointment ID already exists!")
            return

        patient_id = input("Patient ID: ").strip()

        if not self.verify_patient(patient_id):
            print("Patient is not registered!")
            return

        doctor = input("Doctor Name: ").strip()
        date = input("Date (YYYY-MM-DD): ").strip()
        time = input("Time (HH:MM): ").strip()
        category = input("Appointment Category: ").strip()

        try:
            appointment_date = datetime.strptime(
                date, "%Y-%m-%d"
            ).date()

            datetime.strptime(time, "%H:%M")

            if appointment_date < datetime.today().date():
                print("Cannot book an appointment in the past!")
                return

        except ValueError:
            print("Invalid date or time format!")
            return

        for a in appointments:
            if (
                a["Doctor"].lower() == doctor.lower()
                and a["Date"] == date
                and a["Time"] == time
                and a["Status"] == "Booked"
            ):
                print("Doctor already has an appointment at this time!")
                return

        with open(SCHEDULE_FILE, "r") as file:
            schedules = json.load(file)

        doctor_schedule = [
            s for s in schedules
            if s["Doctor"].lower() == doctor.lower()
        ]

        if doctor_schedule and not any(
            s["Date"] == date and s["Time"] == time
            for s in doctor_schedule
        ):
            print("Doctor is not available at this time!")
            return

        appointments.append({
            "Appointment_ID": appointment_id,
            "Patient_ID": patient_id,
            "Doctor": doctor,
            "Date": date,
            "Time": time,
            "Category": category,
            "Status": "Booked"
        })

        self.save_appointments(appointments)

        print("Appointment booked successfully!")

    def display_daily_appointments(self):
        date = input("Enter Date (YYYY-MM-DD): ")

        appointments = self.load_appointments()

        found = False

        for a in appointments:
            if a["Date"] == date and a["Status"] == "Booked":
                print(a)
                found = True

        if not found:
            print("No appointments found!")

    def update_appointment(self):
        appointments = self.load_appointments()

        appointment_id = input("Enter Appointment ID: ").strip()

        for a in appointments:
            if (
                a["Appointment_ID"] == appointment_id
                and a["Status"] == "Booked"
            ):

                date = input("New Date (YYYY-MM-DD): ").strip()
                time = input("New Time (HH:MM): ").strip()

                try:
                    new_date = datetime.strptime(
                        date, "%Y-%m-%d"
                    ).date()

                    datetime.strptime(time, "%H:%M")

                    if new_date < datetime.today().date():
                        print("Cannot schedule in the past!")
                        return

                except ValueError:
                    print("Invalid date or time!")
                    return

                for other in appointments:
                    if (
                        other["Appointment_ID"] != appointment_id
                        and other["Doctor"].lower() == a["Doctor"].lower()
                        and other["Date"] == date
                        and other["Time"] == time
                        and other["Status"] == "Booked"
                    ):
                        print("Time slot already occupied!")
                        return

                with open(SCHEDULE_FILE, "r") as file:
                    schedules = json.load(file)

                doctor_schedule = [
                    s for s in schedules
                    if s["Doctor"].lower() == a["Doctor"].lower()
                ]

                if doctor_schedule and not any(
                    s["Date"] == date and s["Time"] == time
                    for s in doctor_schedule
                ):
                    print("Doctor is not available at this time!")
                    return

                a["Date"] = date
                a["Time"] = time

                self.save_appointments(appointments)

                print("Appointment updated!")
                return

        print("Appointment not found!")

    def cancel_appointment(self):
        appointments = self.load_appointments()

        appointment_id = input("Enter Appointment ID: ").strip()

        for a in appointments:
            if a["Appointment_ID"] == appointment_id:
                if a["Status"] == "Cancelled":
                    print("Appointment already cancelled!")
                    return

                a["Status"] = "Cancelled"

                self.save_appointments(appointments)

                print("Appointment cancelled!")
                return

        print("Appointment not found!")
