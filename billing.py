import csv
import os
from datetime import date

DATA_FOLDER = "data"
BILLING_FILE = os.path.join(DATA_FOLDER, "billing.csv")
PATIENT_FILE = os.path.join(DATA_FOLDER, "patients.csv")
APPOINTMENT_FILE = os.path.join(DATA_FOLDER, "appointments.json")


class Billing:

    def __init__(self):
        os.makedirs(DATA_FOLDER, exist_ok=True)

        if not os.path.exists(BILLING_FILE):
            with open(BILLING_FILE, "w", newline="") as file:
                writer = csv.writer(file)
                writer.writerow([
                    "Bill_ID", "Patient_ID",
                    "Appointment_ID", "Category",
                    "Amount", "Date"
                ])

    def generate_bill(self):
        bill_id = input("Enter Bill ID: ").strip()
        patient_id = input("Enter Patient ID: ").strip()
        appointment_id = input("Enter Appointment ID: ").strip()

        with open(PATIENT_FILE, "r") as file:
            patients = list(csv.DictReader(file))

        if not any(p["Patient_ID"] == patient_id for p in patients):
            print("Patient not registered!")
            return

        import json

        with open(APPOINTMENT_FILE, "r") as file:
            appointments = json.load(file)

        appointment = next(
            (
                a for a in appointments
                if a["Appointment_ID"] == appointment_id
                and a["Patient_ID"] == patient_id
                and a["Status"] == "Booked"
            ),
            None
        )

        if not appointment:
            print("No matching active appointment found!")
            return

        with open(BILLING_FILE, "r") as file:
            bills = list(csv.DictReader(file))

        if any(b["Bill_ID"] == bill_id for b in bills):
            print("Bill ID already exists!")
            return

        if any(
            b["Appointment_ID"] == appointment_id
            for b in bills
        ):
            print("This appointment has already been billed!")
            return

        category = input("Enter Billing Category: ").strip()

        try:
            amount = float(input("Enter Amount: "))

            if amount <= 0:
                print("Amount must be greater than zero!")
                return

        except ValueError:
            print("Invalid amount!")
            return

        with open(BILLING_FILE, "a", newline="") as file:
            writer = csv.writer(file)

            writer.writerow([
                bill_id,
                patient_id,
                appointment_id,
                category,
                amount,
                date.today().isoformat()
            ])

        print("Bill generated successfully!")

    def display_bills(self):
        with open(BILLING_FILE, "r") as file:
            bills = list(csv.DictReader(file))

        for bill in bills:
            print(bill)

    def total_revenue(self):
        with open(BILLING_FILE, "r") as file:
            bills = list(csv.DictReader(file))

        total = sum(float(b["Amount"]) for b in bills)

        print(f"Total Hospital Revenue: Rs. {total:.2f}")
