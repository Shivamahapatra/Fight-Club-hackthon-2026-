import inspect

import pytest

import logic


def make_patients():
    return [
        logic.Patient("PAT001", "Asha Rao", 30, "Female", "9876543210", "Pune"),
        logic.Patient("PAT002", "Ravi Kumar", 45, "Male", "9123456780", "Delhi"),
    ]


def apt(apt_id, doctor, date="20-12-2026", time="10:00", patient="PAT001",
        category="Cardiology", status="Scheduled"):
    return logic.Appointment(apt_id, patient, doctor, category, date, time, status)


def test_round_trip_all_files(tmp_path):
    p_file = str(tmp_path / "patients.csv")
    a_file = str(tmp_path / "appointments.json")
    b_file = str(tmp_path / "billing.csv")
    patients = make_patients()
    appointments = [apt("APT001", "Mehta", status="Completed")]
    appointments[0].notes = "fever"
    bills = [logic.Bill("BIL001", "APT001", "PAT001", 800, "20-12-2026")]
    logic.save_patients(patients, p_file)
    logic.save_appointments(appointments, a_file)
    logic.save_bills(bills, b_file)
    p, a, b, warnings = logic.load_all(p_file, a_file, b_file)
    assert warnings == []
    assert [type(x) for x in p + a + b] == [logic.Patient, logic.Patient, logic.Appointment, logic.Bill]
    assert p[1].age == 45
    assert a[0].notes == "fever" and a[0].status == "Completed"
    assert b[0].amount == 800.0
    assert p[0].describe() != a[0].describe()


def test_bad_json_makes_backup(tmp_path):
    path = tmp_path / "appointments.json"
    path.write_text("{bad json")
    items, warning = logic.load_appointments(str(path))
    assert items == []
    assert "appointments.bak" in warning
    assert (tmp_path / "appointments.bak").read_text() == "{bad json"
    assert not path.exists()


def test_bad_csv_makes_backup(tmp_path):
    path = tmp_path / "patients.csv"
    path.write_text("x,y\n1,2\n")
    items, warning = logic.load_patients(str(path))
    assert items == []
    assert "patients.bak" in warning
    assert (tmp_path / "patients.bak").read_text() == "x,y\n1,2\n"


def test_unreadable_path_is_not_renamed(tmp_path):
    items, warning = logic.load_appointments(str(tmp_path))
    assert items == []
    assert "Could not read" in warning
    assert list(tmp_path.iterdir()) == []


def test_duplicate_appointment_is_blocked(tmp_path):
    f = str(tmp_path / "a.json")
    patients = make_patients()
    appointments = []
    logic.book_appointment(patients, appointments, "PAT001", "Mehta", "Cardiology",
                           "20-12-2026", "10:30", filepath=f)
    with pytest.raises(logic.HospitalError):
        logic.book_appointment(patients, appointments, "PAT002", "MEHTA", "Cardiology",
                               "20-12-2026", "10:30", filepath=f)
    assert len(appointments) == 1
    # a cancelled slot can be booked again
    logic.cancel_appointment(appointments, "APT001", f)
    logic.book_appointment(patients, appointments, "PAT002", "Mehta", "Cardiology",
                           "20-12-2026", "10:30", filepath=f)
    assert len(appointments) == 2
    assert appointments[0].status == "Cancelled"


def test_unknown_patient_and_bad_fields(tmp_path):
    f = str(tmp_path / "a.json")
    patients = make_patients()
    for args in [("PAT099", "Mehta", "Cardiology", "20-12-2026", "10:30"),
                 ("PAT001", "Mehta", "Cardiology", "31-02-2026", "10:30"),
                 ("PAT001", "Mehta", "Cardiology", "20-12-2026", "25:00")]:
        with pytest.raises(logic.HospitalError):
            logic.book_appointment(patients, [], *args, filepath=f)
    with pytest.raises(logic.HospitalError):
        logic.register_patient(patients, "Neha", "200", "Female", "9876543210", "Goa", None,
                               str(tmp_path / "p.csv"))
    with pytest.raises(logic.HospitalError):
        logic.register_patient(patients, "Neha", "20", "Female", "12345", "Goa", None,
                               str(tmp_path / "p.csv"))


def test_billing_total_for_completed(tmp_path):
    a_file = str(tmp_path / "a.json")
    b_file = str(tmp_path / "b.csv")
    patients = make_patients()
    appointments, bills = [], []
    logic.book_appointment(patients, appointments, "PAT001", "Mehta", "Cardiology", "20-12-2026", "10:00", filepath=a_file)
    logic.book_appointment(patients, appointments, "PAT002", "Rao", "General Medicine", "20-12-2026", "11:00", filepath=a_file)
    logic.book_appointment(patients, appointments, "PAT002", "Rao", "Orthopedics", "21-12-2026", "11:00", filepath=a_file)
    logic.complete_appointment(appointments, bills, "APT001", "ok", a_file, b_file)
    logic.complete_appointment(appointments, bills, "APT002", None, a_file, b_file)
    logic.cancel_appointment(appointments, "APT003", a_file)
    assert logic.get_total_revenue(bills) == 800 + 300
    assert logic.get_average_billing(bills) == 550
    with pytest.raises(logic.HospitalError):
        logic.complete_appointment(appointments, bills, "APT001", None, a_file, b_file)
    with pytest.raises(logic.HospitalError):
        logic.complete_appointment(appointments, bills, "APT003", None, a_file, b_file)
    assert len(logic.load_bills(b_file)[0]) == 2


def test_top_3_doctors_order():
    appointments = [apt("APT001", "Rao"), apt("APT002", "Mehta", time="11:00"),
                    apt("APT003", "mehta", time="12:00"), apt("APT004", "Shah"),
                    apt("APT005", "Rao", time="13:00"), apt("APT006", "Rao", time="14:00"),
                    apt("APT007", "Iyer"), apt("APT008", "Iyer", time="15:00")]
    top = logic.get_top_doctors(appointments)
    # Iyer and Mehta tie on 2, ties are sorted by name
    assert top == [("Rao", 3), ("Iyer", 2), ("Mehta", 2)]


def test_generator_returns_only_matching_date():
    appointments = [apt("APT001", "Rao", date="20-12-2026"), apt("APT002", "Mehta", date="21-12-2026"),
                    apt("APT003", "Shah", date="20-12-2026", time="11:00")]
    assert inspect.isgeneratorfunction(logic.appointments_on_date)
    found = list(logic.appointments_on_date(appointments, "20-12-2026"))
    assert [a.id for a in found] == ["APT001", "APT003"]
    with pytest.raises(logic.HospitalError):
        list(logic.appointments_on_date(appointments, "bad"))


def test_delete_patient_with_appointments(tmp_path):
    f = str(tmp_path / "p.csv")
    patients = make_patients()
    appointments = [apt("APT001", "Mehta")]
    with pytest.raises(logic.HospitalError) as err:
        logic.delete_patient(patients, appointments, "PAT001", f)
    assert "appointment" in str(err.value)
    logic.delete_patient(patients, appointments, "PAT002", f)
    assert [p.id for p in patients] == ["PAT001"]


def test_history_is_in_date_order():
    patients = make_patients()
    appointments = [apt("APT001", "Mehta", date="21-12-2026"), apt("APT002", "Rao", date="19-12-2026"),
                    apt("APT003", "Shah", date="20-12-2026", patient="PAT002")]
    bills = [logic.Bill("BIL001", "APT001", "PAT001", 800, "21-12-2026")]
    patient, records = logic.get_patient_history(patients, appointments, bills, "PAT001")
    assert [r.id for r in records] == ["APT002", "APT001", "BIL001"]
