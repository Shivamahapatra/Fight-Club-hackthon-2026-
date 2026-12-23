import os
import sys
import tkinter as tk
from tkinter import ttk, messagebox, font as tkfont

import logic

BG = "#f4f6f8"
ACCENT = "#1f6f78"
TITLE_FONT = ("Segoe UI", 13, "bold") if sys.platform == "win32" else ("Helvetica", 13, "bold")
FONT_FAMILY = "Segoe UI" if sys.platform == "win32" else "Helvetica"

root = tk.Tk()
root.title("MediCare+ Hospital")
root.geometry("1080x620")
root.configure(bg=BG)

style = ttk.Style()
style.configure("TFrame", background=BG)
style.configure("TLabel", background=BG)
table_font = tkfont.Font(family=FONT_FAMILY, size=10)
row_height = max(26, table_font.metrics("linespace") + 10)
style.configure("Treeview", font=table_font, rowheight=row_height)
style.configure("Treeview.Heading", font=table_font)

patients, appointments, bills, doctors, warnings = logic.load_all()
for w in warnings:
    messagebox.showwarning("Warning", w)

current_view = None
content = ttk.Frame(root)


def clear_content():
    """Removes all widgets from the right-side content area."""
    for w in content.winfo_children():
        w.destroy()


def make_table(columns, widths, parent=None):
    """Creates a scrollable Treeview table with headings and column widths."""
    frame = ttk.Frame(parent or content)
    frame.pack(fill="both", expand=True, padx=10, pady=10)
    table = ttk.Treeview(frame, columns=columns, show="headings", height=15)
    scroll = ttk.Scrollbar(frame, orient="vertical", command=table.yview)
    table.configure(yscrollcommand=scroll.set)
    for col, width in zip(columns, widths):
        table.heading(col, text=col)
        table.column(col, width=width, anchor="w")
    table.pack(side="left", fill="both", expand=True)
    scroll.pack(side="right", fill="y")
    return table


def fill_table(table, rows):
    """Replaces all rows in a Treeview table with new data."""
    for row in table.get_children():
        table.delete(row)
    for r in rows:
        table.insert("", "end", values=r)


def start_view(view, title):
    """Clears the content area and shows a new screen heading."""
    global current_view
    current_view = view
    clear_content()
    ttk.Label(content, text=title, font=TITLE_FONT, foreground=ACCENT).pack(
        anchor="w", padx=10, pady=(10, 0))


def refresh_view():
    """Reloads the currently active screen."""
    if current_view:
        current_view()


def make_form(title, fields):
    """Builds a Toplevel form window with labelled entry and dropdown fields."""
    # fields: (key, label, values, hint). values is a list for a dropdown
    win = tk.Toplevel(root)
    win.title(title)
    win.configure(bg=BG)
    win.resizable(False, False)
    widgets = {}
    for row, (key, label, values, hint) in enumerate(fields):
        ttk.Label(win, text=label).grid(row=row, column=0, sticky="w", padx=10, pady=5)
        if values:
            widget = ttk.Combobox(win, values=values, state="readonly", width=27)
            widget.current(0)
        else:
            widget = ttk.Entry(win, width=30)
        widget.grid(row=row, column=1, padx=10, pady=5)
        if hint:
            ttk.Label(win, text=hint, foreground="#666666").grid(row=row, column=2, padx=(0, 10))
        widgets[key] = widget
    return win, widgets


def add_button(win, text, command, row):
    """Places a submit button at the bottom of a form window."""
    ttk.Button(win, text=text, command=command).grid(row=row, column=1, pady=10, sticky="e")


def patient_row(p):
    """Formats a patient object as a tuple of table column values."""
    return (p.id, p.name, p.age, p.gender, p.contact, p.address)


PATIENT_COLS = ("ID", "Name", "Age", "Gender", "Contact", "Address")
PATIENT_WIDTHS = (70, 160, 50, 70, 110, 250)


def open_register_patient():
    """Opens the form window to register a new patient."""
    fields = [
        ("name", "Name", None, ""),
        ("age", "Age", None, "0 to 120"),
        ("gender", "Gender", logic.GENDERS, ""),
        ("contact", "Contact", None, "10 digits"),
        ("address", "Address", None, ""),
    ]
    win, f = make_form("Register Patient", fields)

    def submit():
        """Validates the form and registers the new patient."""
        try:
            p = logic.register_patient(patients, f["name"].get(), f["age"].get(), f["gender"].get(),
                                       f["contact"].get(), f["address"].get())
        except (logic.HospitalError, OSError) as e:
            messagebox.showerror("Error", str(e), parent=win)
            return
        messagebox.showinfo("Done", "Patient registered. ID: " + p.id, parent=win)
        win.destroy()
        refresh_view()

    add_button(win, "Register", submit, len(fields))


def show_patients():
    """Displays all registered patients in a table."""
    start_view(show_patients, "Registered Patients")
    table = make_table(PATIENT_COLS, PATIENT_WIDTHS)
    fill_table(table, [patient_row(p) for p in patients])


DOCTOR_COLS = ("ID", "Name", "Specialty", "Contact", "Room", "Days", "Hours")
DOCTOR_WIDTHS = (70, 140, 125, 105, 80, 90, 110)


def open_register_doctor():
    """Opens the form window to register a new doctor."""
    fields = [
        ("name", "Name", None, "e.g. Dr. Mehta"),
        ("specialty", "Specialty", logic.CATEGORIES, ""),
        ("contact", "Contact", None, "10 digits"),
        ("room", "Room", None, "e.g. Room 3"),
        ("days", "Days", None, "e.g. Mon-Fri"),
        ("hours", "Hours", None, "09:00-13:00"),
    ]
    win, f = make_form("Register Doctor", fields)

    def submit():
        """Validates the form and registers the new doctor."""
        try:
            d = logic.register_doctor(doctors, f["name"].get(), f["specialty"].get(),
                                      f["contact"].get(), f["room"].get(),
                                      f["days"].get(), f["hours"].get())
        except (logic.HospitalError, OSError) as e:
            messagebox.showerror("Error", str(e), parent=win)
            return
        messagebox.showinfo("Done", "Doctor registered. ID: " + d.id, parent=win)
        win.destroy()
        refresh_view()

    add_button(win, "Register", submit, len(fields))


def show_doctors():
    """Displays all registered doctors in a table."""
    start_view(show_doctors, "Registered Doctors")
    table = make_table(DOCTOR_COLS, DOCTOR_WIDTHS)
    fill_table(table, [(d.id, d.name, d.specialty, d.contact, d.room, d.days, d.hours) for d in doctors])


def show_search_patients():
    """Displays the patient search bar and matching results table."""
    start_view(show_search_patients, "Search Patients")
    bar = ttk.Frame(content)
    bar.pack(fill="x", padx=10, pady=5)
    ttk.Label(bar, text="ID or name").pack(side="left")
    query = ttk.Entry(bar, width=30)
    query.pack(side="left", padx=5)
    table = make_table(PATIENT_COLS, PATIENT_WIDTHS)
    fill_table(table, [patient_row(p) for p in patients])

    def run_search(event=None):
        """Searches patients by the entered query and updates the table."""
        results = logic.search_patients(patients, query.get())
        fill_table(table, [patient_row(p) for p in results])
        if not results:
            messagebox.showinfo("Search", "No patients found.")

    ttk.Button(bar, text="Search", command=run_search).pack(side="left", padx=5)
    query.bind("<Return>", run_search)


def open_update_patient():
    """Opens the form window to load and edit an existing patient."""
    fields = [
        ("id", "Patient ID", None, ""),
        ("name", "Name", None, ""),
        ("age", "Age", None, "0 to 120"),
        ("gender", "Gender", logic.GENDERS, ""),
        ("contact", "Contact", None, "10 digits"),
        ("address", "Address", None, ""),
    ]
    win, f = make_form("Update Patient", fields)

    def load():
        """Loads an existing patient's details into the update form."""
        try:
            p = logic.find_patient(patients, f["id"].get())
        except logic.HospitalError as e:
            messagebox.showerror("Error", str(e), parent=win)
            return
        for key, value in (("name", p.name), ("age", p.age), ("contact", p.contact), ("address", p.address)):
            f[key].delete(0, "end")
            f[key].insert(0, str(value))
        f["gender"].set(p.gender)

    def submit():
        """Saves the updated patient details from the form."""
        try:
            p = logic.update_patient(patients, f["id"].get(), f["name"].get(), f["age"].get(),
                                     f["gender"].get(), f["contact"].get(), f["address"].get())
        except (logic.HospitalError, OSError) as e:
            messagebox.showerror("Error", str(e), parent=win)
            return
        messagebox.showinfo("Done", "Patient updated. ID: " + p.id, parent=win)
        win.destroy()
        refresh_view()

    ttk.Button(win, text="Load", command=load).grid(row=0, column=2, padx=(0, 10))
    add_button(win, "Update", submit, len(fields))


def open_delete_patient():
    """Opens the dialog window to delete a patient by ID."""
    win, f = make_form("Delete Patient", [("id", "Patient ID", None, "")])

    def submit():
        """Confirms and deletes the entered patient ID."""
        pid = f["id"].get().strip()
        if not messagebox.askyesno("Delete", "Delete patient " + pid + "?", parent=win):
            return
        try:
            logic.delete_patient(patients, appointments, pid)
        except (logic.HospitalError, OSError) as e:
            messagebox.showerror("Error", str(e), parent=win)
            return
        messagebox.showinfo("Done", "Patient deleted. ID: " + pid, parent=win)
        win.destroy()
        refresh_view()

    add_button(win, "Delete", submit, 1)


def add_doctor_picker(win, f, row, choices, current_id="", current_name=""):
    """Configures the doctor dropdown and live detail label on a form."""
    box = f["doctor"]
    box.configure(width=70)
    selected = choices[0]
    for choice in choices:
        if current_id and choice.startswith(current_id + " "):
            selected = choice
            break
        if current_name and current_name.lower() in choice.lower():
            selected = choice
            break
    box.set(selected)
    info = ttk.Label(win, text=selected, foreground="#444444")
    info.grid(row=row, column=1, columnspan=2, sticky="w", padx=10, pady=(0, 6))
    box.bind("<<ComboboxSelected>>", lambda e: info.configure(text=box.get()))


def open_book_appointment():
    """Opens the form window to book a new appointment."""
    if not doctors:
        messagebox.showinfo("No Doctors", "Register a doctor first.")
        return
    choices = logic.get_doctor_choices(doctors)
    fields = [
        ("patient", "Patient ID", None, "e.g. PAT001"),
        ("doctor", "Doctor", choices, ""),
        ("category", "Category", logic.CATEGORIES, ""),
        ("date", "Date", None, "DD-MM-YYYY"),
        ("time", "Time", None, "HH:MM, 24 hour"),
        ("notes", "Notes", None, "optional"),
    ]
    win, f = make_form("Book Appointment", fields)
    add_doctor_picker(win, f, len(fields), choices)

    def submit():
        """Validates the form and books the new appointment."""
        doc_code = f["doctor"].get().split()[0]
        try:
            a = logic.book_appointment(patients, appointments, doctors, f["patient"].get(),
                                       doc_code, f["category"].get(), f["date"].get(),
                                       f["time"].get(), f["notes"].get())
        except (logic.HospitalError, OSError) as e:
            messagebox.showerror("Error", str(e), parent=win)
            return
        messagebox.showinfo("Done", "Appointment booked. ID: " + a.id, parent=win)
        win.destroy()
        refresh_view()

    add_button(win, "Book", submit, len(fields) + 1)


APT_COLS = ("ID", "Patient", "Doctor", "Category", "Date", "Time", "Status", "Notes")
APT_WIDTHS = (70, 75, 120, 120, 90, 60, 80, 220)


def apt_row(a):
    """Formats an appointment object as a tuple of table column values."""
    return (a.id, a.patient_id, a.doctor_name, a.category, a.date, a.time, a.status, a.notes)


def show_daily():
    """Displays appointments for a chosen date using the date generator."""
    start_view(show_daily, "Daily Appointments")
    bar = ttk.Frame(content)
    bar.pack(fill="x", padx=10, pady=5)
    ttk.Label(bar, text="Date").pack(side="left")
    date = ttk.Entry(bar, width=15)
    date.pack(side="left", padx=5)
    ttk.Label(bar, text="DD-MM-YYYY", foreground="#666666").pack(side="left")
    table = make_table(APT_COLS, APT_WIDTHS)

    def run_show(event=None):
        """Fetches and displays appointments for the entered date."""
        try:
            rows = [apt_row(a) for a in logic.appointments_on_date(appointments, date.get())]
        except logic.HospitalError as e:
            messagebox.showerror("Error", str(e))
            return
        rows.sort(key=lambda r: r[5])
        fill_table(table, rows)
        if not rows:
            messagebox.showinfo("Daily", "No appointments on that date.")

    ttk.Button(bar, text="Show", command=run_show).pack(side="left", padx=5)
    date.bind("<Return>", run_show)


def open_edit_appointment(apt):
    """Opens the form window to update a scheduled appointment."""
    if not doctors:
        messagebox.showinfo("No Doctors", "Register a doctor first.")
        return
    choices = logic.get_doctor_choices(doctors)
    fields = [
        ("doctor", "Doctor", choices, ""),
        ("category", "Category", logic.CATEGORIES, ""),
        ("date", "Date", None, "DD-MM-YYYY"),
        ("time", "Time", None, "HH:MM, 24 hour"),
        ("notes", "Notes", None, ""),
    ]
    win, f = make_form("Update Appointment " + apt.id, fields)
    add_doctor_picker(win, f, len(fields), choices, apt.doctor_id, apt.doctor_name)
    f["category"].set(apt.category)
    f["date"].insert(0, apt.date)
    f["time"].insert(0, apt.time)
    f["notes"].insert(0, apt.notes)

    def submit():
        """Saves the updated appointment details from the form."""
        doc_code = f["doctor"].get().split()[0]
        try:
            logic.update_appointment(appointments, doctors, apt.id, doc_code, f["category"].get(),
                                     f["date"].get(), f["time"].get(), f["notes"].get())
        except (logic.HospitalError, OSError) as e:
            messagebox.showerror("Error", str(e), parent=win)
            return
        messagebox.showinfo("Done", "Appointment updated. ID: " + apt.id, parent=win)
        win.destroy()
        refresh_view()

    add_button(win, "Update", submit, len(fields) + 1)


def selected_appointment(table):
    """Returns the appointment currently selected in a table."""
    selected = table.selection()
    if not selected:
        messagebox.showinfo("Select", "Select an appointment first.")
        return None
    apt_id = str(table.item(selected[0])["values"][0])
    try:
        return logic.find_appointment(appointments, apt_id)
    except logic.HospitalError as e:
        messagebox.showerror("Error", str(e))
        return None


def show_edit_appointments():
    """Displays all appointments with buttons to update or cancel one."""
    start_view(show_edit_appointments, "Update or Cancel Appointment")
    table = make_table(APT_COLS, APT_WIDTHS)
    fill_table(table, [apt_row(a) for a in appointments])

    def update_selected():
        """Opens the edit form for the selected scheduled appointment."""
        apt = selected_appointment(table)
        if apt is None:
            return
        if apt.status != "Scheduled":
            messagebox.showerror("Error", "Only a Scheduled appointment can be updated.")
            return
        open_edit_appointment(apt)

    def cancel_selected():
        """Confirms and cancels the selected scheduled appointment."""
        apt = selected_appointment(table)
        if apt is None:
            return
        if not messagebox.askyesno("Cancel", "Cancel appointment " + apt.id + "?"):
            return
        try:
            logic.cancel_appointment(appointments, apt.id)
        except (logic.HospitalError, OSError) as e:
            messagebox.showerror("Error", str(e))
            return
        messagebox.showinfo("Done", "Appointment cancelled. ID: " + apt.id)
        show_edit_appointments()

    bar = ttk.Frame(content)
    bar.pack(anchor="e", padx=10, pady=(0, 10))
    ttk.Button(bar, text="Update Selected", command=update_selected).pack(side="left", padx=5)
    ttk.Button(bar, text="Cancel Selected", command=cancel_selected).pack(side="left")


def show_complete():
    """Displays scheduled appointments so one can be completed and billed."""
    start_view(show_complete, "Complete Appointment")
    table = make_table(APT_COLS, APT_WIDTHS)
    fill_table(table, [apt_row(a) for a in appointments if a.status == "Scheduled"])
    bar = ttk.Frame(content)
    bar.pack(anchor="e", padx=10, pady=(0, 10))
    ttk.Label(bar, text="Diagnosis notes").pack(side="left")
    notes = ttk.Entry(bar, width=40)
    notes.pack(side="left", padx=5)

    def complete_selected():
        """Marks the selected appointment completed and creates its bill."""
        apt = selected_appointment(table)
        if apt is None:
            return
        try:
            clean_notes = notes.get().strip() or None
            apt, bill = logic.complete_appointment(appointments, bills, apt.id, clean_notes)
        except (logic.HospitalError, OSError) as e:
            messagebox.showerror("Error", str(e))
            return
        messagebox.showinfo("Done", "Appointment completed. " + bill.describe())
        show_complete()

    ttk.Button(bar, text="Complete Selected", command=complete_selected).pack(side="left")


def show_history():
    """Displays a patient's appointments and bills searched by ID or name."""
    start_view(show_history, "Patient History")
    bar = ttk.Frame(content)
    bar.pack(fill="x", padx=10, pady=5)
    ttk.Label(bar, text="Patient ID or name").pack(side="left")
    pid = ttk.Entry(bar, width=22)
    pid.pack(side="left", padx=5)
    table = make_table(("ID", "Details"), (80, 800))

    def run_show(event=None):
        """Finds the matching patient and displays their chronological history."""
        query = pid.get().strip()
        if not query:
            fill_table(table, [])
            messagebox.showinfo("History", "No patient found.")
            return
        matches = logic.search_patients(patients, query)
        if not matches:
            fill_table(table, [])
            messagebox.showinfo("History", "No patient found.")
            return
        exact = [p for p in matches if p.id == query.upper()]
        if len(matches) > 1 and not exact:
            lines = [p.id + " - " + p.name for p in matches]
            messagebox.showinfo("Multiple Patients",
                                "Several patients match. Type the ID:\n" + "\n".join(lines))
            return
        target = exact[0] if exact else matches[0]
        try:
            patient, history = logic.get_patient_history(patients, appointments, bills, target.id)
        except logic.HospitalError as e:
            messagebox.showerror("Error", str(e))
            return
        # patient, appointments and bills are in one list, describe() is called on each
        records = [patient] + history
        fill_table(table, [(r.id, r.describe()) for r in records])

    ttk.Button(bar, text="Show", command=run_show).pack(side="left", padx=5)
    pid.bind("<Return>", run_show)


def show_doctor_counts():
    """Displays doctors ranked by their non-cancelled appointment count."""
    start_view(show_doctor_counts, "Doctors by Number of Appointments")
    table = make_table(("Rank", "Doctor", "Appointments"), (60, 220, 110))
    pairs = logic.get_doctor_counts(appointments)
    fill_table(table, [(i + 1, name, n) for i, (name, n) in enumerate(pairs)])
    if pairs:
        top = [name for name, n in pairs if n == pairs[0][1]]
        ttk.Label(content, text="Most appointments: " + ", ".join(top)).pack(anchor="w", padx=10, pady=(0, 10))


def show_analytics():
    """Displays hospital revenue, top doctors, trends, and doctor performance."""
    start_view(show_analytics, "Hospital Analytics")
    category, category_count = logic.get_most_common_category(appointments)
    top_text = "none" if category is None else category + " (" + str(category_count) + ")"
    summary = [
        ("Total revenue", "Rs." + format(logic.get_total_revenue(bills), ".2f")),
        ("Average billing per patient", "Rs." + format(logic.get_average_billing(bills), ".2f")),
        ("Most common category", top_text),
    ]
    box = ttk.Frame(content)
    box.pack(anchor="w", padx=20, pady=10)
    for r, (label, value) in enumerate(summary):
        ttk.Label(box, text=label + ":").grid(row=r, column=0, sticky="w", pady=2)
        ttk.Label(box, text=value).grid(row=r, column=1, sticky="w", padx=20)
    tabs = ttk.Notebook(content)
    tabs.pack(fill="both", expand=True, padx=10, pady=(0, 10))

    top_tab = ttk.Frame(tabs)
    tabs.add(top_tab, text="Top 3 Doctors")
    t1 = make_table(("Rank", "Doctor", "Appointments"), (60, 220, 110), top_tab)
    fill_table(t1, [(i + 1, n, c) for i, (n, c) in enumerate(logic.get_top_doctors(appointments))])

    stats_tab = ttk.Frame(tabs)
    tabs.add(stats_tab, text="Daily and Monthly")
    t2 = make_table(("Period", "Date or month", "Appointments"), (100, 160, 110), stats_tab)
    daily, monthly = logic.get_daily_and_monthly_stats(appointments)
    fill_table(t2, [("Day", d, n) for d, n in daily] + [("Month", m, n) for m, n in monthly])

    perf_tab = ttk.Frame(tabs)
    tabs.add(perf_tab, text="Doctor Performance")
    t3 = make_table(("Doctor", "Appointments", "Completed", "Cancelled", "Revenue"), (180, 110, 90, 90, 100), perf_tab)
    perf = logic.get_doctor_performance(appointments, bills)
    fill_table(t3, [(name, row["appointments"], row["completed"], row["cancelled"],
                     format(row["revenue"], ".2f")) for name, row in perf.items()])


def show_report():
    """Generates the text report file and displays it in the window."""
    start_view(show_report, "Hospital Report")
    try:
        path, text = logic.generate_report(patients, appointments, bills)
    except OSError as e:
        messagebox.showerror("Error", "Could not write the report: " + str(e))
        return
    box = tk.Text(content, wrap="word", height=24)
    box.insert("1.0", text)
    box.configure(state="disabled")
    box.pack(fill="both", expand=True, padx=10, pady=10)
    messagebox.showinfo("Report", "Report saved. File: " + os.path.basename(path))


menu = ttk.Frame(root, padding=10)
menu.pack(side="left", fill="y")
content.pack(side="right", fill="both", expand=True)

handlers = {
    "Register Patient": open_register_patient,
    "View Patients": show_patients,
    "Search Patients": show_search_patients,
    "Update Patient": open_update_patient,
    "Delete Patient": open_delete_patient,
    "Register Doctor": open_register_doctor,
    "View Doctors": show_doctors,
    "Book Appointment": open_book_appointment,
    "Daily Appointments": show_daily,
    "Update or Cancel Appointment": show_edit_appointments,
    "Complete Appointment": show_complete,
    "Patient History": show_history,
    "Doctor Counts": show_doctor_counts,
    "Analytics": show_analytics,
    "Report": show_report,
    "Exit": root.destroy,
}
for text, command in handlers.items():
    ttk.Button(menu, text=text, command=command, width=28).pack(pady=3)

show_patients()

if __name__ == "__main__":
    root.mainloop()
