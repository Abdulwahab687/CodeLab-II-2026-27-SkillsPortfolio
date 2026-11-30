
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from pathlib import Path

# AI acknowledgement:
# ChatGPT assisted with code generation, GUI design,
# file handling and programming explanations.

file_path = (
    Path(__file__).resolve().parent.parent
    / "A1 - Resources"
    / "studentMarks.txt"
)

students = []
data_loaded = False

# Colours used throughout the application
background = "#F1F5F4"
sidebar_colour = "#102E29"
green = "#166534"
white = "#FFFFFF"
text_colour = "#1E293B"
muted = "#64748B"


# Read student information from the text file
def loadStudents():
    records = []

    try:
        with open(file_path, "r", encoding="utf-8-sig") as file:
            student_count = int(file.readline().strip())

            for line in file:
                if not line.strip():
                    continue

                details = line.strip().split(",")

                if len(details) != 6:
                    raise ValueError("Invalid student record.")

                student = {
                    "code": int(details[0]),
                    "name": details[1].strip(),
                    "mark1": int(details[2]),
                    "mark2": int(details[3]),
                    "mark3": int(details[4]),
                    "exam": int(details[5])
                }

                validateStudent(student, records)
                records.append(student)

            if student_count != len(records):
                raise ValueError("Student count does not match the file.")

        return records

    except (OSError, ValueError) as error:
        messagebox.showerror(
            "File Error",
            f"Unable to load student records.\n{error}"
        )
        return None


# Save student records back into the text file
def saveStudents(records):
    if not data_loaded:
        messagebox.showerror(
            "Error", "The original file has not been loaded."
        )
        return False

    temp_file = file_path.with_suffix(".tmp")

    try:
        with open(temp_file, "w", encoding="utf-8") as file:
            file.write(str(len(records)) + "\n")

            for student in records:
                file.write(
                    f"{student['code']},"
                    f"{student['name']},"
                    f"{student['mark1']},"
                    f"{student['mark2']},"
                    f"{student['mark3']},"
                    f"{student['exam']}\n"
                )

        temp_file.replace(file_path)
        return True

    except OSError as error:
        messagebox.showerror(
            "Save Error",
            f"Unable to save the records.\n{error}"
        )
        return False


# Calculate the total coursework mark
def courseworkTotal(student):
    return (
        student["mark1"]
        + student["mark2"]
        + student["mark3"]
    )


# Calculate the total score out of 160
def totalScore(student):
    return courseworkTotal(student) + student["exam"]


# Calculate the overall percentage
def getPercentage(student):
    return totalScore(student) / 160 * 100


# Work out the student's grade
def getGrade(percentage):
    if percentage >= 70:
        return "A"
    elif percentage >= 60:
        return "B"
    elif percentage >= 50:
        return "C"
    elif percentage >= 40:
        return "D"
    else:
        return "F"


# Calculate the average percentage of the class
def classAverage():
    if not students:
        return 0

    total = 0

    for student in students:
        total += getPercentage(student)

    return total / len(students)


# Check that the student details are valid
def validateStudent(student, records, old_code=None):

    if not 1000 <= student["code"] <= 9999:
        raise ValueError("Student code must contain four digits.")

    if not student["name"].strip():
        raise ValueError("Student name cannot be empty.")

    if "," in student["name"]:
        raise ValueError("Student name cannot contain commas.")

    for record in records:
        if record["code"] == student["code"]:
            if record["code"] != old_code:
                raise ValueError("Student code already exists.")

    for mark in ["mark1", "mark2", "mark3"]:
        if not 0 <= student[mark] <= 20:
            raise ValueError("Coursework marks must be between 0 and 20.")

    if not 0 <= student["exam"] <= 100:
        raise ValueError("Exam mark must be between 0 and 100.")


# Update the dashboard summary
def updateSummary():
    count_label.config(text=str(len(students)))

    if students:
        average_label.config(text=f"{classAverage():.2f}%")

        highest = max(students, key=totalScore)
        lowest = min(students, key=totalScore)

        highest_label.config(
            text=f"{getPercentage(highest):.2f}%"
        )

        lowest_label.config(
            text=f"{getPercentage(lowest):.2f}%"
        )

    else:
        average_label.config(text="N/A")
        highest_label.config(text="N/A")
        lowest_label.config(text="N/A")


# Display records inside the table
def displayRecords(records, heading):

    for row in student_table.get_children():
        student_table.delete(row)

    page_title.config(text=heading)

    for student in records:
        percentage = getPercentage(student)
        grade = getGrade(percentage)

        student_table.insert(
            "",
            tk.END,
            values=(
                student["name"],
                student["code"],
                courseworkTotal(student),
                student["exam"],
                f"{percentage:.2f}%",
                grade
            ),
            tags=(grade,)
        )

    updateSummary()

    if students:
        status_label.config(
            text=f"Showing {len(records)} of {len(students)} students"
                 f"  |  Class average: {classAverage():.2f}%"
        )
    else:
        status_label.config(text="No student records available.")


# Option 1 - View all student records
def viewAllStudents():
    displayRecords(students, "All Student Records")


# Find a student by their code
def findStudent():

    if not students:
        messagebox.showwarning("Warning", "No students available.")
        return None

    selected = student_table.selection()

    if selected:
        values = student_table.item(selected[0], "values")
        code = int(values[1])

    else:
        code = simpledialog.askinteger(
            "Find Student",
            "Enter the student code:",
            minvalue=1000,
            maxvalue=9999,
            parent=root
        )

    if code is None:
        return None

    for student in students:
        if student["code"] == code:
            return student

    messagebox.showwarning(
        "Not Found", "Student record not found."
    )

    return None


# Option 2 - View an individual student
def viewIndividualStudent():
    student = findStudent()

    if student is not None:
        displayRecords([student], "Individual Student Record")


# Option 3 - Display the highest scoring student
def showHighestStudent():

    if not students:
        messagebox.showwarning("Warning", "No students available.")
        return

    highest = max(students, key=totalScore)
    records = []

    for student in students:
        if totalScore(student) == totalScore(highest):
            records.append(student)

    displayRecords(records, "Highest Scoring Student")


# Option 4 - Display the lowest scoring student
def showLowestStudent():

    if not students:
        messagebox.showwarning("Warning", "No students available.")
        return

    lowest = min(students, key=totalScore)
    records = []

    for student in students:
        if totalScore(student) == totalScore(lowest):
            records.append(student)

    displayRecords(records, "Lowest Scoring Student")


# Option 5 - Sort student records
def sortStudents():

    if not students:
        messagebox.showwarning("Warning", "No students available.")
        return

    sort_window = tk.Toplevel(root)
    sort_window.title("Sort Records")
    sort_window.geometry("360x230")
    sort_window.configure(bg=white)
    sort_window.transient(root)
    sort_window.grab_set()

    tk.Label(
        sort_window,
        text="Sort by Overall Mark",
        font=("Arial", 17, "bold"),
        bg=white,
        fg=green
    ).pack(pady=20)

    def ascending():
        records = sorted(students, key=totalScore)
        displayRecords(records, "Lowest to Highest")
        sort_window.destroy()

    def descending():
        records = sorted(
            students, key=totalScore, reverse=True
        )
        displayRecords(records, "Highest to Lowest")
        sort_window.destroy()

    tk.Button(
        sort_window,
        text="Ascending Order",
        command=ascending,
        bg=green,
        fg=white,
        width=25,
        font=("Arial", 11)
    ).pack(pady=8, ipady=5)

    tk.Button(
        sort_window,
        text="Descending Order",
        command=descending,
        bg=sidebar_colour,
        fg=white,
        width=25,
        font=("Arial", 11)
    ).pack(pady=8, ipady=5)


# Form used for adding and updating students
def studentForm(existing_student=None):

    if not data_loaded:
        messagebox.showerror(
            "Error", "Load the student file before editing records."
        )
        return

    form = tk.Toplevel(root)
    form.geometry("470x460")
    form.configure(bg=white)
    form.transient(root)
    form.grab_set()

    if existing_student is None:
        heading = "Add Student Record"
    else:
        heading = "Update Student Record"

    form.title(heading)

    tk.Label(
        form,
        text=heading,
        font=("Arial", 20, "bold"),
        bg=white,
        fg=green
    ).pack(pady=20)

    fields = [
        ("Student Code", "code"),
        ("Student Name", "name"),
        ("Coursework 1 /20", "mark1"),
        ("Coursework 2 /20", "mark2"),
        ("Coursework 3 /20", "mark3"),
        ("Exam Mark /100", "exam")
    ]

    entries = {}

    input_frame = tk.Frame(form, bg=white)
    input_frame.pack(pady=5)

    for row, field in enumerate(fields):

        label, key = field

        tk.Label(
            input_frame,
            text=label,
            font=("Arial", 11),
            bg=white,
            fg=text_colour
        ).grid(
            row=row,
            column=0,
            sticky="w",
            padx=10,
            pady=10
        )

        entry = ttk.Entry(
            input_frame,
            width=25,
            font=("Arial", 11)
        )

        entry.grid(
            row=row,
            column=1,
            padx=10,
            pady=10
        )

        entries[key] = entry

        if existing_student is not None:
            entry.insert(0, str(existing_student[key]))

    entries["code"].focus_set()

    # Read, validate and save the entered details
    def saveRecord():

        try:
            student = {
                "code": int(entries["code"].get()),
                "name": entries["name"].get().strip(),
                "mark1": int(entries["mark1"].get()),
                "mark2": int(entries["mark2"].get()),
                "mark3": int(entries["mark3"].get()),
                "exam": int(entries["exam"].get())
            }

        except ValueError:
            messagebox.showerror(
                "Invalid Input",
                "Student code and marks must be whole numbers.",
                parent=form
            )
            return

        try:
            old_code = None

            if existing_student is not None:
                old_code = existing_student["code"]

            validateStudent(student, students, old_code)

        except ValueError as error:
            messagebox.showerror(
                "Invalid Input", str(error), parent=form
            )
            return

        updated_records = students.copy()

        if existing_student is None:
            updated_records.append(student)
            message = "Student added successfully."

        else:
            index = students.index(existing_student)
            updated_records[index] = student
            message = "Student updated successfully."

        if saveStudents(updated_records):
            students[:] = updated_records

            viewAllStudents()

            messagebox.showinfo(
                "Success", message, parent=form
            )

            form.destroy()

    button_frame = tk.Frame(form, bg=white)
    button_frame.pack(pady=15)

    tk.Button(
        button_frame,
        text="Save Record",
        command=saveRecord,
        bg=green,
        fg=white,
        width=15,
        font=("Arial", 11)
    ).pack(side="left", padx=8, ipady=5)

    tk.Button(
        button_frame,
        text="Cancel",
        command=form.destroy,
        bg="#E2E8F0",
        width=12,
        font=("Arial", 11)
    ).pack(side="left", padx=8, ipady=5)


# Option 6 - Add a new student
def addStudent():
    studentForm()


# Option 7 - Delete a student
def deleteStudent():

    student = findStudent()

    if student is None:
        return

    confirm = messagebox.askyesno(
        "Delete Student",
        f"Are you sure you want to delete {student['name']}?"
    )

    if confirm:
        updated_records = students.copy()
        updated_records.remove(student)

        if saveStudents(updated_records):
            students[:] = updated_records
            viewAllStudents()

            messagebox.showinfo(
                "Success", "Student deleted successfully."
            )


# Option 8 - Update a student
def updateStudent():
    student = findStudent()

    if student is not None:
        studentForm(student)


# Main application window
root = tk.Tk()
root.title("Student Manager | Academic Records")
root.geometry("1150x720")
root.minsize(1000, 650)
root.configure(bg=background)


# Table styling
style = ttk.Style()
style.theme_use("clam")

style.configure(
    "Treeview",
    background=white,
    fieldbackground=white,
    foreground=text_colour,
    rowheight=34,
    font=("Arial", 11)
)

style.configure(
    "Treeview.Heading",
    background="#E2E8E5",
    foreground=sidebar_colour,
    font=("Arial", 10, "bold"),
    padding=8
)

style.map(
    "Treeview",
    background=[("selected", "#D1FAE5")],
    foreground=[("selected", sidebar_colour)]
)


# Navigation sidebar
sidebar = tk.Frame(
    root,
    bg=sidebar_colour,
    width=235
)

sidebar.pack(side="left", fill="y")
sidebar.pack_propagate(False)


# Draw a simple graduation cap
logo = tk.Canvas(
    sidebar,
    width=80,
    height=65,
    bg=sidebar_colour,
    highlightthickness=0
)

logo.pack(pady=(15, 5))

logo.create_polygon(
    5, 25, 40, 8, 75, 25, 40, 42,
    fill="#A7F3D0"
)

logo.create_polygon(
    20, 35, 40, 45, 60, 35,
    60, 49, 40, 58, 20, 49,
    fill="#A7F3D0"
)

logo.create_line(
    73, 25, 73, 48,
    fill="#A7F3D0",
    width=3
)

tk.Label(
    sidebar,
    text="Student Manager",
    font=("Arial", 18, "bold"),
    bg=sidebar_colour,
    fg=white
).pack(pady=5)

tk.Label(
    sidebar,
    text="ACADEMIC PORTAL",
    font=("Arial", 10),
    bg=sidebar_colour,
    fg="#A7F3D0"
).pack(pady=(0, 15))


# Reusable function for navigation buttons
def menuButton(text, command):

    tk.Button(
        sidebar,
        text=text,
        command=command,
        bg=sidebar_colour,
        fg=white,
        activebackground="#23634F",
        activeforeground=white,
        font=("Arial", 11),
        relief="flat",
        anchor="w",
        cursor="hand2",
        padx=12
    ).pack(
        fill="x",
        padx=10,
        pady=3,
        ipady=7
    )


tk.Label(
    sidebar,
    text="STUDENT RECORDS",
    font=("Arial", 9, "bold"),
    bg=sidebar_colour,
    fg="#A7F3D0"
).pack(anchor="w", padx=22, pady=5)

menuButton("1. View All Records", viewAllStudents)
menuButton("2. Individual Record", viewIndividualStudent)
menuButton("3. Highest Score", showHighestStudent)
menuButton("4. Lowest Score", showLowestStudent)

tk.Label(
    sidebar,
    text="RECORD MANAGEMENT",
    font=("Arial", 9, "bold"),
    bg=sidebar_colour,
    fg="#A7F3D0"
).pack(anchor="w", padx=22, pady=(15, 5))

menuButton("5. Sort Records", sortStudents)
menuButton("6. Add Student", addStudent)
menuButton("7. Delete Student", deleteStudent)
menuButton("8. Update Student", updateStudent)

tk.Button(
    sidebar,
    text="Quit Application",
    command=root.destroy,
    bg="#23483F",
    fg=white,
    relief="flat",
    font=("Arial", 11),
    cursor="hand2"
).pack(
    side="bottom",
    fill="x",
    padx=15,
    pady=15,
    ipady=7
)


# Main dashboard
main_frame = tk.Frame(root, bg=background)

main_frame.pack(
    side="left",
    fill="both",
    expand=True,
    padx=25,
    pady=20
)

tk.Label(
    main_frame,
    text="ACADEMIC MANAGEMENT / DASHBOARD",
    font=("Arial", 9, "bold"),
    bg=background,
    fg=muted
).pack(anchor="w")

tk.Label(
    main_frame,
    text="Student Overview",
    font=("Arial", 26, "bold"),
    bg=background,
    fg=sidebar_colour
).pack(anchor="w", pady=(5, 20))


# Summary cards
summary_frame = tk.Frame(main_frame, bg=background)
summary_frame.pack(fill="x", pady=(0, 20))


def summaryCard(title, colour):

    card = tk.Frame(
        summary_frame,
        bg=white,
        highlightbackground="#DCE5E1",
        highlightthickness=1
    )

    card.pack(
        side="left",
        fill="both",
        expand=True,
        padx=4
    )

    tk.Label(
        card,
        text=title,
        font=("Arial", 10),
        bg=white,
        fg=muted
    ).pack(anchor="w", padx=12, pady=(12, 5))

    value = tk.Label(
        card,
        text="0",
        font=("Arial", 23, "bold"),
        bg=white,
        fg=colour
    )

    value.pack(anchor="w", padx=12, pady=(0, 12))

    return value


count_label = summaryCard("Total Students", green)
average_label = summaryCard("Class Average", green)
highest_label = summaryCard("Highest Mark", green)
lowest_label = summaryCard("Lowest Mark", "#B45309")


# Student records panel
records_frame = tk.Frame(
    main_frame,
    bg=white,
    highlightbackground="#DCE5E1",
    highlightthickness=1
)

records_frame.pack(fill="both", expand=True)

page_title = tk.Label(
    records_frame,
    text="All Student Records",
    font=("Arial", 17, "bold"),
    bg=white,
    fg=sidebar_colour
)

page_title.pack(anchor="w", padx=15, pady=(15, 5))

tk.Label(
    records_frame,
    text="Select a student row or enter a student code "
         "to view, update or delete a record.",
    font=("Arial", 10),
    bg=white,
    fg=muted,
    wraplength=650,
    justify="left"
).pack(anchor="w", padx=15, pady=(0, 12))


# Student table
table_frame = tk.Frame(records_frame, bg=white)

table_frame.pack(
    fill="both",
    expand=True,
    padx=15,
    pady=5
)

columns = (
    "name",
    "code",
    "coursework",
    "exam",
    "percentage",
    "grade"
)

student_table = ttk.Treeview(
    table_frame,
    columns=columns,
    show="headings",
    selectmode="browse"
)

headings = [
    "Student Name",
    "Student No.",
    "Coursework /60",
    "Exam /100",
    "Overall %",
    "Grade"
]

widths = [160, 90, 120, 90, 90, 60]

for i in range(len(columns)):
    student_table.heading(columns[i], text=headings[i])

    student_table.column(
        columns[i],
        width=widths[i],
        minwidth=widths[i] - 10,
        anchor="w" if i == 0 else "center"
    )


# Grade colours
student_table.tag_configure("A", foreground="#15803D")
student_table.tag_configure("B", foreground="#0369A1")
student_table.tag_configure("C", foreground="#475569")
student_table.tag_configure("D", foreground="#B45309")
student_table.tag_configure("F", foreground="#B91C1C")


# Table scrollbars
vertical_scrollbar = ttk.Scrollbar(
    table_frame,
    orient="vertical",
    command=student_table.yview
)

horizontal_scrollbar = ttk.Scrollbar(
    table_frame,
    orient="horizontal",
    command=student_table.xview
)

student_table.configure(
    yscrollcommand=vertical_scrollbar.set,
    xscrollcommand=horizontal_scrollbar.set
)

vertical_scrollbar.pack(side="right", fill="y")
horizontal_scrollbar.pack(side="bottom", fill="x")

student_table.pack(
    side="left",
    fill="both",
    expand=True
)


# Status message below the table
status_label = tk.Label(
    records_frame,
    text="Loading records...",
    font=("Arial", 10),
    bg=white,
    fg=muted
)

status_label.pack(anchor="w", padx=15, pady=12)

tk.Label(
    main_frame,
    text="STUDENT MANAGER | CODELAB II",
    font=("Arial", 9),
    bg=background,
    fg=muted
).pack(anchor="e", pady=(12, 0))


# Load the records when the application starts
loaded_records = loadStudents()

if loaded_records is not None:
    students = loaded_records
    data_loaded = True
    viewAllStudents()

else:
    displayRecords([], "Unable to Load Records")

    status_label.config(
        text="Please check the studentMarks.txt file."
    )

root.mainloop()
