import csv
import json
import os
from datetime import date

DATA_FOLDER = "data"


class Reports:

    def generate_activity_report(self):

        with open(
            os.path.join(DATA_FOLDER, "patients.csv"), "r"
        ) as file:
            patients = list(csv.DictReader(file))

        with open(
            os.path.join(DATA_FOLDER, "appointments.json"), "r"
        ) as file:
            appointments = json.load(file)

        with open(
            os.path.join(DATA_FOLDER, "billing.csv"), "r"
        ) as file:
            bills = list(csv.DictReader(file))

        active_appointments = [
            a for a in appointments
            if a["Status"] == "Booked"
        ]

        revenue = sum(
            float(b["Amount"]) for b in bills
        )

        report = f"""
========================================
          MEDICARE+ HOSPITAL
             ACTIVITY REPORT
========================================

Report Date: {date.today()}

Total Registered Patients: {len(patients)}

Total Appointments: {len(appointments)}

Active Appointments: {len(active_appointments)}

Cancelled Appointments: {len(appointments) - len(active_appointments)}

Total Bills Generated: {len(bills)}

Total Hospital Revenue: Rs. {revenue:.2f}

========================================
"""

        os.makedirs("reports", exist_ok=True)

        filename = os.path.join(
            "reports",
            f"Hospital_Report_{date.today()}.txt"
        )

        with open(filename, "w") as file:
            file.write(report)

        print(report)
        print(f"Report saved to {filename}")

    def generate_revenue_report(self):

        with open(
            os.path.join(DATA_FOLDER, "billing.csv"), "r"
        ) as file:
            bills = list(csv.DictReader(file))

        total = sum(
            float(b["Amount"]) for b in bills
        )

        report = f"""
========================================
          MEDICARE+ HOSPITAL
             REVENUE REPORT
========================================

Total Number of Bills: {len(bills)}

Total Revenue: Rs. {total:.2f}

========================================
"""

        os.makedirs("reports", exist_ok=True)

        filename = os.path.join(
            "reports",
            f"Revenue_Report_{date.today()}.txt"
        )

        with open(filename, "w") as file:
            file.write(report)

        print(report)
        print(f"Revenue report saved to {filename}")
