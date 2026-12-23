from patient_management import PatientManagement
from appointment_management import AppointmentManagement
from billing import Billing
from analytics import HospitalAnalytics
from reports import Reports


patients = PatientManagement()
appointments = AppointmentManagement()
billing = Billing()
analytics = HospitalAnalytics()
reports = Reports()


def patient_menu():

    while True:

        print("\n========== PATIENT MANAGEMENT ==========")
        print("1. Register Patient")
        print("2. Display All Patients")
        print("3. Search Patient")
        print("4. Update Patient")
        print("5. Delete Patient")
        print("6. Add Medical Record")
        print("7. Display Medical History")
        print("8. Back")

        choice = input("Enter Choice: ")

        if choice == "1":
            patients.register_patient()

        elif choice == "2":
            patients.display_patients()

        elif choice == "3":
            patients.search_patient()

        elif choice == "4":
            patients.update_patient()

        elif choice == "5":
            patients.delete_patient()

        elif choice == "6":
            patients.add_medical_record()

        elif choice == "7":
            patients.display_medical_history()

        elif choice == "8":
            break

        else:
            print("Invalid Choice!")


def appointment_menu():

    while True:

        print("\n========== APPOINTMENT MANAGEMENT ==========")
        print("1. Add Appointment")
        print("2. Set Doctor Schedule")
        print("3. Display Daily Appointments")
        print("4. Update Appointment")
        print("5. Cancel Appointment")
        print("6. Back")

        choice = input("Enter Choice: ")

        if choice == "1":
            appointments.add_appointment()

        elif choice == "2":
            appointments.set_doctor_schedule()

        elif choice == "3":
            appointments.display_daily_appointments()

        elif choice == "4":
            appointments.update_appointment()

        elif choice == "5":
            appointments.cancel_appointment()

        elif choice == "6":
            break

        else:
            print("Invalid Choice!")


def billing_menu():

    while True:

        print("\n========== BILLING MANAGEMENT ==========")
        print("1. Generate Bill")
        print("2. Display Bills")
        print("3. Total Revenue")
        print("4. Back")

        choice = input("Enter Choice: ")

        if choice == "1":
            billing.generate_bill()

        elif choice == "2":
            billing.display_bills()

        elif choice == "3":
            billing.total_revenue()

        elif choice == "4":
            break

        else:
            print("Invalid Choice!")


def analytics_menu():

    while True:

        print("\n========== HOSPITAL ANALYTICS ==========")
        print("1. Top 3 Doctors")
        print("2. Total Revenue")
        print("3. Most Common Appointment Category")
        print("4. Average Patient Billing")
        print("5. Daily Appointment Statistics")
        print("6. Monthly Appointment Statistics")
        print("7. Doctor Performance Summary")
        print("8. Back")

        choice = input("Enter Choice: ")

        if choice == "1":
            analytics.top_three_doctors()

        elif choice == "2":
            analytics.total_revenue()

        elif choice == "3":
            analytics.common_category()

        elif choice == "4":
            analytics.average_billing()

        elif choice == "5":
            analytics.daily_statistics()

        elif choice == "6":
            analytics.monthly_statistics()

        elif choice == "7":
            analytics.doctor_performance()

        elif choice == "8":
            break

        else:
            print("Invalid Choice!")


def reports_menu():

    while True:

        print("\n========== REPORTS MANAGEMENT ==========")
        print("1. Generate Hospital Activity Report")
        print("2. Generate Revenue Report")
        print("3. Back")

        choice = input("Enter Choice: ")

        if choice == "1":
            reports.generate_activity_report()

        elif choice == "2":
            reports.generate_revenue_report()

        elif choice == "3":
            break

        else:
            print("Invalid Choice!")


def main():

    while True:

        print("\n")
        print("=" * 50)
        print("       MEDICARE+ HOSPITAL MANAGEMENT SYSTEM")
        print("=" * 50)

        print("1. Patient Management")
        print("2. Appointment Management")
        print("3. Billing Management")
        print("4. Hospital Analytics")
        print("5. Reports and Data Management")
        print("6. Exit")

        choice = input("\nEnter Your Choice: ")

        if choice == "1":
            patient_menu()

        elif choice == "2":
            appointment_menu()

        elif choice == "3":
            billing_menu()

        elif choice == "4":
            analytics_menu()

        elif choice == "5":
            reports_menu()

        elif choice == "6":
            print("\nThank you for using MediCare+!")
            break

        else:
            print("Invalid Choice! Please try again.")


if __name__ == "__main__":
    main()
