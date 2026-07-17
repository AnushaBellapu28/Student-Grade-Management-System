from flask import Flask, render_template, request, redirect
import sqlite3
import os

app = Flask(__name__)


# Grade Calculation
def calculate_grade(marks):
    marks = int(marks)

    if marks >= 90:
        return "A+"
    elif marks >= 80:
        return "A"
    elif marks >= 70:
        return "B"
    elif marks >= 60:
        return "C"
    else:
        return "F"


# Create Database Table
def create_table():

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS students(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        roll TEXT,
        marks INTEGER,
        grade TEXT
    )
    """)

    conn.commit()
    conn.close()


create_table()


# Home Page
@app.route("/")
def home():
    return render_template("index.html")


# Add Student
@app.route("/add", methods=["GET", "POST"])
def add_student():

    if request.method == "POST":

        name = request.form["name"]
        roll = request.form["roll"]
        marks = int(request.form["marks"])


        # Marks Validation
        if marks < 0 or marks > 100:

            return """
            <h1>Invalid Marks!</h1>
            <p>Marks should be between 0 and 100.</p>
            <br>
            <a href="/add">Go Back</a>
            """


        grade = calculate_grade(marks)


        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()


        cursor.execute(
            """
            INSERT INTO students(name, roll, marks, grade)
            VALUES (?, ?, ?, ?)
            """,
            (name, roll, marks, grade)
        )


        conn.commit()
        conn.close()


        return redirect("/students")


    return render_template("add_student.html")



# View Students
@app.route("/students")
def view_students():

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()


    cursor.execute("SELECT * FROM students")

    students = cursor.fetchall()


    conn.close()


    return render_template("students.html", students=students)



# Search Student
@app.route("/search", methods=["POST"])
def search_student():

    search = request.form["search"]


    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()


    cursor.execute(
        """
        SELECT * FROM students
        WHERE name LIKE ? OR roll LIKE ?
        """,
        ('%' + search + '%', '%' + search + '%')
    )


    students = cursor.fetchall()


    conn.close()


    return render_template("students.html", students=students)



# Delete Student
@app.route("/delete/<int:id>")
def delete_student(id):

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()


    cursor.execute(
        "DELETE FROM students WHERE id=?",
        (id,)
    )


    conn.commit()
    conn.close()


    return redirect("/students")



# Edit Student
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_student(id):

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()


    if request.method == "POST":

        name = request.form["name"]
        roll = request.form["roll"]
        marks = int(request.form["marks"])


        if marks < 0 or marks > 100:

            return """
            <h1>Invalid Marks!</h1>
            <p>Marks should be between 0 and 100.</p>
            <a href="/students">Go Back</a>
            """


        grade = calculate_grade(marks)


        cursor.execute(
            """
            UPDATE students
            SET name=?, roll=?, marks=?, grade=?
            WHERE id=?
            """,
            (name, roll, marks, grade, id)
        )


        conn.commit()
        conn.close()


        return redirect("/students")



    cursor.execute(
        "SELECT * FROM students WHERE id=?",
        (id,)
    )


    student = cursor.fetchone()


    conn.close()


    return render_template("edit_student.html", student=student)



if __name__ == "__main__":
    app.run(host="0.0.0.0",
port = int(os.environ.get("PORT",5000)))