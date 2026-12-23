import csv
import json
import os
from collections import Counter
from datetime import date

DATA_FOLDER = "data"

APPOINTMENT_FILE = os.path.join(DATA_FOLDER, "appointments.json")
BILLING_FILE = os.path.join(DATA_FOLDER, "billing.csv")


class HospitalAnalytics:

    def load_appointments(self):
        with open(APPOINTMENT_FILE, "r") as file:
            return json.load(file)

    def load_bills(self):
        with open(BILLING_FILE, "r") as file:
            return list(csv.DictReader(file))

    def top_three_doctors(self):
        appointments = self.load_appointments()

        doctors = Counter(
            a["Doctor"]
            for a in appointments
            if a["Status"] == "Booked"
        )

        print("\nTOP 3 DOCTORS")

        for doctor, count in doctors.most_common(3):
            print(f"{doctor}: {count} appointments")

    def total_revenue(self):
        bills = self.load_bills()

        total = sum(
            float(b["Amount"])
            for b in bills
        )

        print(f"Total Revenue: Rs. {total:.2f}")

    def common_category(self):
        appointments = self.load_appointments()

        categories = Counter(
            a["Category"]
            for a in appointments
            if a["Status"] == "Booked"
        )

        if categories:
            print(
                "Most Common Category:",
                categories.most_common(1)[0][0]
            )
        else:
            print("No appointment categories available.")

    def average_billing(self):
        bills = self.load_bills()

        if not bills:
            print("No billing records available.")
            return

        average = sum(
            float(b["Amount"])
            for b in bills
        ) / len(bills)

        print(f"Average Patient Billing: Rs. {average:.2f}")

    def daily_statistics(self):
        appointments = self.load_appointments()

        today = date.today().isoformat()

        count = sum(
            1 for a in appointments
            if a["Date"] == today
            and a["Status"] == "Booked"
        )

        print(f"Today's Appointments: {count}")

    def monthly_statistics(self):
        appointments = self.load_appointments()

        month = date.today().strftime("%Y-%m")

        count = sum(
            1 for a in appointments
            if a["Date"].startswith(month)
            and a["Status"] == "Booked"
        )

        print(f"This Month's Appointments: {count}")

    def doctor_performance(self):
        appointments = self.load_appointments()

        performance = {}

        for a in appointments:
            if a["Status"] == "Booked":
                doctor = a["Doctor"]

                performance[doctor] = (
                    performance.get(doctor, 0) + 1
                )

        print("\nDOCTOR PERFORMANCE")

        for doctor, count in sorted(
            performance.items(),
            key=lambda x: x[1],
            reverse=True
        ):
            print(f"{doctor}: {count} appointments")
