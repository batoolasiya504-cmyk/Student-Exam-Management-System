import json
import csv
import tkinter as tk
from tkinter import ttk, messagebox

# -------------------- BASIC SETTINGS --------------------
DATA_FILE = "students.json"

# The six courses requested
COURSES = [
    "Functional English",
    "Discrete",
    "Linear Algebra",
    "AICT",
    "Programming Fundamentals",
    "Pak Studies"
]

# Five mark entries for every course
ASSESSMENTS = [
    "Assessment 1",
    "Assessment 2",
    "Assessment 3",
    "Assessment 4",
    "Assessment 5"
]


# -------------------- DATA FUNCTIONS --------------------
def load_data():
    """Load saved students from the JSON file."""
    try:
        with open(DATA_FILE, "r") as file:
            return json.load(file)
    except FileNotFoundError:
        return {}
    except json.JSONDecodeError:
        messagebox.showerror("File Error", "students.json contains invalid data.")
        return {}


def save_data():
    """Save all student records in the JSON file."""
    with open(DATA_FILE, "w") as file:
        json.dump(students, file, indent=4)


students = load_data()


# -------------------- RESULT FUNCTIONS --------------------
def get_grade_and_gpa(obtained, total):
    """Convert marks into a letter grade and grade points."""
    if total <= 0:
        return "F", 0.0

    marks = (obtained / total) * 100

    # Simple grading scale for the viva
    if marks >= 90:
        return "A+", 4.0
    elif marks >= 80:
        return "A", 3.7
    elif marks >= 70:
        return "B", 3.0
    elif marks >= 60:
        return "C", 2.0
    elif marks >= 50:
        return "D", 1.0
    else:
        return "F", 0.0


def get_course_result(course_marks):
    """Add the five assessments and calculate the course GPA."""
    obtained = 0
    total = 0

    for assessment in ASSESSMENTS:
        if assessment in course_marks:
            score = course_marks[assessment]
            obtained += score["obtained"]
            total += score["total"]

    if total == 0:
        return 0, 0, "-", 0.0

    grade, gpa = get_grade_and_gpa(obtained, total)
    return obtained, total, grade, gpa


def get_cgpa(student):
    """Calculate CGPA by taking the average of completed course GPAs."""
    course_gpas = []

    for course in COURSES:
        marks = student["courses"].get(course, {})
        obtained, total, grade, gpa = get_course_result(marks)

        if total > 0:
            course_gpas.append(gpa)

    if not course_gpas:
        return 0.0, 0

    cgpa = sum(course_gpas) / len(course_gpas)
    return cgpa, len(course_gpas)


# -------------------- MAIN WINDOW --------------------
root = tk.Tk()
root.title("Student Examination Management System")
root.geometry("1050x780")
root.minsize(900, 700)

style = ttk.Style()
style.configure("Title.TLabel", font=("Arial", 18, "bold"))
style.configure("Heading.TLabel", font=("Arial", 11, "bold"))
style.configure("TButton", padding=6)

# Current student selected in the program
current_roll = ""


# -------------------- HELPER FUNCTIONS --------------------
def get_student_roll():
    return roll_entry.get().strip().upper()


def show_course_marks():
    """Show saved marks when the user selects a course."""
    if not current_roll or current_roll not in students:
        return

    course = course_box.get()
    saved_marks = students[current_roll]["courses"].get(course, {})

    for assessment in ASSESSMENTS:
        obtained_entry, total_entry = mark_entries[assessment]
        obtained_entry.delete(0, tk.END)
        total_entry.delete(0, tk.END)

        if assessment in saved_marks:
            obtained_entry.insert(0, str(saved_marks[assessment]["obtained"]))
            total_entry.insert(0, str(saved_marks[assessment]["total"]))


def clear_mark_entries():
    for obtained_entry, total_entry in mark_entries.values():
        obtained_entry.delete(0, tk.END)
        total_entry.delete(0, tk.END)


def save_student():
    """Add a new student or update an existing student's details."""
    global current_roll

    roll = get_student_roll()
    name = name_entry.get().strip()

    if not roll or not name:
        messagebox.showwarning("Missing Information", "Enter the roll number and student name.")
        return

    # Keep old course marks when updating student information
    old_courses = students.get(roll, {}).get("courses", {})

    students[roll] = {
        "name": name,
        "department": department_entry.get().strip(),
        "section": section_entry.get().strip(),
        "semester": semester_entry.get().strip(),
        "courses": old_courses
    }

    current_roll = roll
    save_data()
    current_student_label.config(text="Current Student: " + roll + " - " + name)
    messagebox.showinfo("Saved", "Student information saved successfully.")


def load_student():
    """Find a student and show their saved information."""
    global current_roll

    roll = get_student_roll()

    if roll not in students:
        messagebox.showerror("Not Found", "No student found with this roll number.")
        return

    student = students[roll]
    name_entry.delete(0, tk.END)
    name_entry.insert(0, student.get("name", ""))
    department_entry.delete(0, tk.END)
    department_entry.insert(0, student.get("department", ""))
    section_entry.delete(0, tk.END)
    section_entry.insert(0, student.get("section", ""))
    semester_entry.delete(0, tk.END)
    semester_entry.insert(0, student.get("semester", ""))

    current_roll = roll
    current_student_label.config(text="Current Student: " + roll + " - " + student.get("name", ""))
    show_course_marks()
    messagebox.showinfo("Loaded", "Student record loaded successfully.")


def save_course_marks():
    """Save five assessment marks for the selected course."""
    if not current_roll or current_roll not in students:
        messagebox.showwarning("Select Student", "Save or load a student first.")
        return

    course = course_box.get()
    new_marks = {}

    # Read and check all five assessment entries
    for assessment in ASSESSMENTS:
        obtained_text = mark_entries[assessment][0].get().strip()
        total_text = mark_entries[assessment][1].get().strip()

        if not obtained_text or not total_text:
            messagebox.showwarning(
                "Missing Marks",
                "Enter obtained marks and total marks for all five assessments."
            )
            return

        try:
            obtained = float(obtained_text)
            total = float(total_text)
        except ValueError:
            messagebox.showerror("Invalid Marks", "Please enter numbers only.")
            return

        if total <= 0 or obtained < 0 or obtained > total:
            messagebox.showerror(
                "Invalid Marks",
                "Obtained marks must be between 0 and total marks, and total must be above 0."
            )
            return

        new_marks[assessment] = {
            "obtained": obtained,
            "total": total
        }

    students[current_roll]["courses"][course] = new_marks
    save_data()

    obtained, total, grade, gpa = get_course_result(new_marks)
    messagebox.showinfo(
        "Marks Saved",
        course + " saved.\nTotal: " + str(obtained) + "/" + str(total)
        + "\nGrade: " + grade + "\nCourse GPA: " + str(round(gpa, 2))
    )


def generate_transcript():
    """Create, display, and save a student's transcript."""
    if not current_roll or current_roll not in students:
        messagebox.showwarning("Select Student", "Save or load a student first.")
        return

    student = students[current_roll]
    lines = []
    lines.append("=" * 64)
    lines.append("                 STUDENT ACADEMIC TRANSCRIPT")
    lines.append("=" * 64)
    lines.append("Student Name : " + student.get("name", ""))
    lines.append("Roll Number  : " + current_roll)
    lines.append("Department   : " + student.get("department", ""))
    lines.append("Section      : " + student.get("section", ""))
    lines.append("Semester     : " + student.get("semester", ""))
    lines.append("-" * 64)
    lines.append("COURSE RESULTS")
    lines.append("-" * 64)

    overall_obtained = 0
    overall_total = 0

    for course in COURSES:
        course_marks = student["courses"].get(course, {})
        obtained, total, grade, gpa = get_course_result(course_marks)

        if total == 0:
            lines.append(course + ": Marks not entered")
            continue

        overall_obtained += obtained
        overall_total += total
        lines.append(course)
        for assessment in ASSESSMENTS:
            score = course_marks.get(assessment)
            if score:
                lines.append(
                    "  " + assessment + ": "
                    + str(score["obtained"]) + "/" + str(score["total"])
                )

        lines.append("  Course Total : " + str(obtained) + "/" + str(total))
        lines.append("  Grade        : " + grade)
        lines.append("  Course GPA   : " + str(round(gpa, 2)))
        lines.append("")

    cgpa, completed_courses = get_cgpa(student)
    lines.append("=" * 64)
    lines.append("FINAL SUMMARY")
    lines.append("Total Marks: " + str(overall_obtained) + "/" + str(overall_total))
    lines.append("Courses Completed: " + str(completed_courses) + " out of " + str(len(COURSES)))
    lines.append("CGPA: " + str(round(cgpa, 2)) + " / 4.00")
    lines.append("=" * 64)
    lines.append("Note: CGPA is the average of completed course GPAs.")
    lines.append("Each course has equal weight because credit hours were not provided.")

    transcript = "\n".join(lines)

    transcript_box.config(state="normal")
    transcript_box.delete("1.0", tk.END)
    transcript_box.insert(tk.END, transcript)
    transcript_box.config(state="disabled")

    file_name = "Transcript_" + current_roll + ".txt"
    with open(file_name, "w") as file:
        file.write(transcript)

    messagebox.showinfo("Transcript Ready", "Transcript displayed and saved as " + file_name)


def view_students():
    """Display all saved students in a small table."""
    if not students:
        messagebox.showinfo("Students", "No student records found.")
        return

    window = tk.Toplevel(root)
    window.title("All Students")
    window.geometry("750x400")

    columns = ("roll", "name", "department", "section", "semester", "cgpa")
    table = ttk.Treeview(window, columns=columns, show="headings")

    headings = {
        "roll": "Roll Number",
        "name": "Student Name",
        "department": "Department",
        "section": "Section",
        "semester": "Semester",
        "cgpa": "CGPA"
    }

    for column in columns:
        table.heading(column, text=headings[column])
        table.column(column, width=115)

    for roll, student in students.items():
        cgpa, completed = get_cgpa(student)
        cgpa_text = str(round(cgpa, 2)) if completed else "Not available"
        table.insert("", tk.END, values=(
            roll,
            student.get("name", ""),
            student.get("department", ""),
            student.get("section", ""),
            student.get("semester", ""),
            cgpa_text
        ))

    table.pack(fill="both", expand=True, padx=10, pady=10)


def export_marks():
    """Export assessment marks and course GPAs to a CSV file."""
    with open("student_marks.csv", "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([
            "Roll Number", "Student Name", "Course", "Assessment",
            "Obtained Marks", "Total Marks", "Course Grade", "Course GPA"
        ])

        for roll, student in students.items():
            for course in COURSES:
                course_marks = student["courses"].get(course, {})
                obtained, total, grade, gpa = get_course_result(course_marks)

                for assessment in ASSESSMENTS:
                    if assessment in course_marks:
                        score = course_marks[assessment]
                        writer.writerow([
                            roll,
                            student.get("name", ""),
                            course,
                            assessment,
                            score["obtained"],
                            score["total"],
                            grade,
                            round(gpa, 2)
                        ])

    messagebox.showinfo("Export Complete", "Marks exported to student_marks.csv")


def delete_student():
    """Delete the student whose roll number is entered."""
    global current_roll

    roll = get_student_roll()

    if roll not in students:
        messagebox.showerror("Not Found", "No student found with this roll number.")
        return

    confirm = messagebox.askyesno(
        "Confirm Delete",
        "Are you sure you want to delete " + students[roll].get("name", roll) + "?"
    )

    if confirm:
        del students[roll]
        save_data()

        if current_roll == roll:
            current_roll = ""
            current_student_label.config(text="Current Student: None")
            transcript_box.config(state="normal")
            transcript_box.delete("1.0", tk.END)
            transcript_box.config(state="disabled")
            clear_mark_entries()

        messagebox.showinfo("Deleted", "Student record deleted.")


# -------------------- USER INTERFACE --------------------
main_frame = ttk.Frame(root, padding=12)
main_frame.pack(fill="both", expand=True)

title_label = ttk.Label(
    main_frame,
    text="STUDENT EXAMINATION MANAGEMENT SYSTEM  |  6 COURSES",
    style="Title.TLabel"
)
title_label.pack(pady=(0, 10))

# Student details section
details_frame = ttk.LabelFrame(main_frame, text="Student Information", padding=10)
details_frame.pack(fill="x", pady=5)

roll_entry = tk.Entry(details_frame, width=25)
name_entry = tk.Entry(details_frame, width=25)
department_entry = tk.Entry(details_frame, width=25)
section_entry = tk.Entry(details_frame, width=25)
semester_entry = tk.Entry(details_frame, width=25)

fields = [
    ("Roll Number", roll_entry),
    ("Student Name", name_entry),
    ("Department", department_entry),
    ("Section", section_entry),
    ("Semester", semester_entry)
]

for index, (label_text, entry) in enumerate(fields):
    row = index // 3
    column = (index % 3) * 2
    ttk.Label(details_frame, text=label_text).grid(row=row, column=column, sticky="w", padx=5, pady=5)
    entry.grid(row=row, column=column + 1, sticky="ew", padx=5, pady=5)

for column in range(6):
    details_frame.columnconfigure(column, weight=1)

student_buttons = ttk.Frame(details_frame)
student_buttons.grid(row=2, column=0, columnspan=6, sticky="w", padx=5, pady=7)

ttk.Button(student_buttons, text="Save Student", command=save_student).pack(side="left", padx=4)
ttk.Button(student_buttons, text="Load Student", command=load_student).pack(side="left", padx=4)
ttk.Button(student_buttons, text="View Students", command=view_students).pack(side="left", padx=4)
ttk.Button(student_buttons, text="Delete Student", command=delete_student).pack(side="left", padx=4)

current_student_label = ttk.Label(main_frame, text="Current Student: None", style="Heading.TLabel")
current_student_label.pack(anchor="w", pady=7)

# Marks section
marks_frame = ttk.LabelFrame(main_frame, text="Course Marks (5 Assessments for Each Course)", padding=10)
marks_frame.pack(fill="x", pady=5)

ttk.Label(marks_frame, text="Choose Course:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
course_box = ttk.Combobox(marks_frame, values=COURSES, state="readonly", width=30)
course_box.grid(row=0, column=1, sticky="w", padx=5, pady=5)
course_box.current(0)
course_box.bind("<<ComboboxSelected>>", lambda event: show_course_marks())

ttk.Label(marks_frame, text="Assessment", style="Heading.TLabel").grid(row=1, column=0, sticky="w", padx=5, pady=5)
ttk.Label(marks_frame, text="Obtained Marks", style="Heading.TLabel").grid(row=1, column=1, sticky="w", padx=5, pady=5)
ttk.Label(marks_frame, text="Total Marks", style="Heading.TLabel").grid(row=1, column=2, sticky="w", padx=5, pady=5)

mark_entries = {}
for row_number, assessment in enumerate(ASSESSMENTS, start=2):
    ttk.Label(marks_frame, text=assessment).grid(row=row_number, column=0, sticky="w", padx=5, pady=3)

    obtained_entry = tk.Entry(marks_frame, width=18)
    total_entry = tk.Entry(marks_frame, width=18)

    obtained_entry.grid(row=row_number, column=1, sticky="w", padx=5, pady=3)
    total_entry.grid(row=row_number, column=2, sticky="w", padx=5, pady=3)
    mark_entries[assessment] = (obtained_entry, total_entry)

marks_buttons = ttk.Frame(marks_frame)
marks_buttons.grid(row=7, column=0, columnspan=3, sticky="w", padx=5, pady=8)
ttk.Button(marks_buttons, text="Save Course Marks", command=save_course_marks).pack(side="left", padx=4)
ttk.Button(marks_buttons, text="Generate Transcript", command=generate_transcript).pack(side="left", padx=4)
ttk.Button(marks_buttons, text="Export CSV", command=export_marks).pack(side="left", padx=4)

# Transcript section
transcript_frame = ttk.LabelFrame(main_frame, text="Transcript", padding=8)
transcript_frame.pack(fill="both", expand=True, pady=5)

transcript_box = tk.Text(transcript_frame, height=13, wrap="word", font=("Courier New", 9))
transcript_scroll = ttk.Scrollbar(transcript_frame, orient="vertical", command=transcript_box.yview)
transcript_box.configure(yscrollcommand=transcript_scroll.set, state="disabled")
transcript_box.pack(side="left", fill="both", expand=True)
transcript_scroll.pack(side="right", fill="y")

# Start the application
root.mainloop()
