
import streamlit as st
import pandas as pd
import sqlite3

# ---------------- DATABASE ----------------

conn = sqlite3.connect("students.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    roll_no INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    course TEXT,
    semester INTEGER,
    marks REAL,
    grade TEXT
)
""")
conn.commit()

st.set_page_config(
    page_title="Student Academic Records",
    page_icon="🎓",
    layout="wide"
)

# ---------------- UI DESIGN ----------------

st.title("🎓 Student Academic Record System")
st.write("Manage student academic information using CRUD operations.")

st.divider()

# ---------------- SIDEBAR ----------------

menu = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "Create Record", "Read Records",
     "Update Record", "Delete Record"]
)

# ---------------- DASHBOARD ----------------

if menu == "Dashboard":

    st.subheader("Academic Dashboard")

    df = pd.read_sql_query("SELECT * FROM students", conn)

    col1, col2, col3, col4 = st.columns(4)

    total = len(df)
    average = df["marks"].mean() if total else 0
    highest = df["marks"].max() if total else 0
    passed = (df["marks"] >= 40).sum() if total else 0

    col1.metric("Total Students", total)
    col2.metric("Average Marks", f"{average:.2f}")
    col3.metric("Highest Marks", f"{highest:.2f}")
    col4.metric(
        "Pass Percentage",
        f"{(passed / total * 100):.1f}%" if total else "0%"
    )

    st.subheader("Student Records")

    if not df.empty:
        st.dataframe(df, use_container_width=True)

        st.subheader("Marks Overview")
        st.bar_chart(df.set_index("name")["marks"])
    else:
        st.info("No student records available.")

# ---------------- CREATE ----------------

elif menu == "Create Record":

    st.subheader("➕ Add New Student")

    with st.form("create_form"):

        roll = st.number_input(
            "Roll Number", min_value=1, step=1
        )

        name = st.text_input("Student Name")
        course = st.selectbox(
            "Course", ["CSE", "CSE-AI", "CSE-DS", "ECE", "IT"]
        )

        semester = st.selectbox(
            "Semester", list(range(1, 9))
        )

        marks = st.number_input(
            "Marks", min_value=0.0,
            max_value=100.0, step=0.5
        )

        grade = (
            "A+" if marks >= 90 else
            "A" if marks >= 80 else
            "B" if marks >= 70 else
            "C" if marks >= 60 else
            "D" if marks >= 40 else
            "F"
        )

        submit = st.form_submit_button("Create Record")

        if submit:

            if not name.strip():
                st.error("Please enter student name.")

            else:
                try:
                    cursor.execute("""
                    INSERT INTO students
                    VALUES (?, ?, ?, ?, ?, ?)
                    """, (
                        roll, name, course,
                        semester, marks, grade
                    ))

                    conn.commit()
                    st.success("Student record created successfully!")

                except sqlite3.IntegrityError:
                    st.error("Roll number already exists.")

# ---------------- READ ----------------

elif menu == "Read Records":

    st.subheader("📖 View Student Records")

    df = pd.read_sql_query(
        "SELECT * FROM students", conn
    )

    search = st.text_input("Search by student name")

    if search:
        df = df[
            df["name"].str.contains(
                search, case=False, na=False
            )
        ]

    st.dataframe(df, use_container_width=True)

    st.write(f"Total records found: {len(df)}")

# ---------------- UPDATE ----------------

elif menu == "Update Record":

    st.subheader("✏️ Update Student Record")

    df = pd.read_sql_query(
        "SELECT * FROM students", conn
    )

    if not df.empty:

        roll = st.selectbox(
            "Select Roll Number",
            df["roll_no"].tolist()
        )

        cursor.execute(
            "SELECT * FROM students WHERE roll_no = ?",
            (roll,)
        )

        student = cursor.fetchone()

        with st.form("update_form"):

            name = st.text_input(
                "Student Name", value=student[1]
            )

            course = st.selectbox(
                "Course",
                ["CSE", "CSE-AI", "CSE-DS", "ECE", "IT"],
                index=["CSE", "CSE-AI", "CSE-DS", "ECE", "IT"].index(student[2])
            )

            semester = st.number_input(
                "Semester", min_value=1,
                max_value=8, value=student[3]
            )

            marks = st.number_input(
                "Marks", min_value=0.0,
                max_value=100.0, value=float(student[4])
            )

            update = st.form_submit_button("Update Record")

            if update:

                if not name.strip():
                    st.error("Name cannot be empty.")

                else:
                    grade = (
                        "A+" if marks >= 90 else
                        "A" if marks >= 80 else
                        "B" if marks >= 70 else
                        "C" if marks >= 60 else
                        "D" if marks >= 40 else
                        "F"
                    )

                    cursor.execute("""
                    UPDATE students
                    SET name=?, course=?, semester=?,
                        marks=?, grade=?
                    WHERE roll_no=?
                    """, (
                        name, course, semester,
                        marks, grade, roll
                    ))

                    conn.commit()
                    st.success("Record updated successfully!")

    else:
        st.warning("No records available to update.")

# ---------------- DELETE ----------------

elif menu == "Delete Record":

    st.subheader("🗑️ Delete Student Record")

    df = pd.read_sql_query(
        "SELECT * FROM students", conn
    )

    if not df.empty:

        roll = st.selectbox(
            "Select Roll Number to Delete",
            df["roll_no"].tolist()
        )

        student = df[df["roll_no"] == roll].iloc[0]

        st.write("Student Name:", student["name"])
        st.write("Course:", student["course"])

        confirm = st.checkbox(
            "I confirm that I want to delete this record."
        )

        if st.button("Delete Student", type="primary"):

            if confirm:

                cursor.execute(
                    "DELETE FROM students WHERE roll_no=?",
                    (roll,)
                )

                conn.commit()
                st.success("Student record deleted successfully!")

            else:
                st.error("Please confirm before deleting.")

    else:
        st.warning("No student records available.")

# ---------------- FOOTER ----------------

st.divider()
st.caption("Student Academic Record Management System | Built with Python + Streamlit + SQLite")
