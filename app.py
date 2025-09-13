from flask import Flask, render_template, request, redirect, session, url_for
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "123"  # change this to a strong secret key

# ---------------- DATABASE CONNECTION ----------------
def get_db_connection():
    return mysql.connector.connect(
        host="sql.freedb.tech",
        user="freedb_dsatarcker_db",
        password="qgX&f@J94*XTqag",   # change if needed
        database="freedb_dsa_tracker"
    )

# ---------------- HOME ----------------
@app.route("/")
def home():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))

# ---------------- SIGNUP ----------------
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        hashed_password = generate_password_hash(password)

        try:
            db = get_db_connection()
            cursor = db.cursor()
            cursor.execute(
                "INSERT INTO users (username, password) VALUES (%s, %s)",
                (username, hashed_password)
            )
            db.commit()
            cursor.close()
            db.close()
            return redirect(url_for("login"))
        except mysql.connector.IntegrityError:
            return "Username already exists!"

    return render_template("signup.html")

# ---------------- LOGIN ----------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        db = get_db_connection()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE username=%s", (username,))
        user = cursor.fetchone()
        cursor.close()
        db.close()

        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            return redirect(url_for("dashboard"))
        else:
            return "Invalid Credentials!"

    return render_template("login.html")

# ---------------- DASHBOARD ----------------
@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("login"))
    return render_template("dashboard.html", username=session["username"])

# ---------------- TRACKER ----------------
@app.route("/tracker")
def tracker():
    if "user_id" not in session:
        return redirect(url_for("login"))

    db = get_db_connection()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM problems WHERE user_id=%s ORDER BY id DESC", (session["user_id"],))
    problems = cursor.fetchall()
    cursor.close()
    db.close()

    return render_template("tracker.html", problems=problems, username=session["username"])

# ---------------- ADD PROBLEM ----------------
@app.route("/add_problem", methods=["POST"])
def add_problem():
    if "user_id" not in session:
        return redirect(url_for("login"))

    title = request.form["title"]
    topic = request.form["topic"]
    difficulty = request.form["difficulty"]
    status = request.form.get("status", "Not Started")
    link = request.form.get("link", "")

    db = get_db_connection()
    cursor = db.cursor()
    cursor.execute(
        "INSERT INTO problems (title, topic, difficulty, status, user_id, link) VALUES (%s, %s, %s, %s, %s, %s)",
        (title, topic, difficulty, status, session["user_id"], link)
    )
    db.commit()
    cursor.close()
    db.close()

    return redirect(url_for("tracker"))

# ---------------- ADD NOTE ----------------
@app.route("/add_note/<int:problem_id>", methods=["GET", "POST"])
def add_note(problem_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        note = request.form["note"]
        db = get_db_connection()
        cursor = db.cursor()
        cursor.execute(
            "INSERT INTO notes (user_id, problem_id, note) VALUES (%s, %s, %s)",
            (session["user_id"], problem_id, note)
        )
        db.commit()
        cursor.close()
        db.close()
        return redirect(url_for("view_notes", problem_id=problem_id))

    return render_template("add_note.html", problem_id=problem_id)

# ---------------- VIEW NOTES ----------------
@app.route("/notes/<int:problem_id>")
def view_notes(problem_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    cursor.execute(
        "SELECT note, created_at FROM notes WHERE user_id=%s AND problem_id=%s ORDER BY created_at DESC",
        (session["user_id"], problem_id)
    )
    notes = cursor.fetchall()

    cursor.execute("SELECT title FROM problems WHERE id=%s AND user_id=%s", (problem_id, session["user_id"]))
    problem = cursor.fetchone()

    cursor.close()
    db.close()

    if not problem:
        problem = {"title": f"Problem {problem_id}"}

    return render_template("view_notes.html", notes=notes, problem=problem, problem_id=problem_id)

# ---------------- ALL NOTES ----------------
@app.route("/all_notes")
def all_notes():
    if "user_id" not in session:
        return redirect(url_for("login"))

    db = get_db_connection()
    cursor = db.cursor(dictionary=True)
    cursor.execute("""
        SELECT n.note, n.created_at, p.title AS problem_title, n.problem_id
        FROM notes n
        JOIN problems p ON n.problem_id = p.id
        WHERE n.user_id = %s
        ORDER BY n.created_at DESC
    """, (session["user_id"],))
    notes = cursor.fetchall()
    cursor.close()
    db.close()

    return render_template("all_notes.html", notes=notes)

# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

# ---------------- RUN APP ----------------
if __name__ == "__main__":
    app.run(debug=True)

