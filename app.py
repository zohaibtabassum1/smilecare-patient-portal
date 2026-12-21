import os
from datetime import date
from flask import (
    Flask,
    render_template,
    redirect,
    url_for,
    flash,
    session,
)

from werkzeug.security import check_password_hash

from database import initialize_database, get_connection
from forms import LoginForm, AppointmentForm


app = Flask(__name__)

app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY")

if not app.config["SECRET_KEY"]:
    raise RuntimeError(
        "SECRET_KEY environment variable is not configured."
    )

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = False

initialize_database()


@app.route("/")
def home():
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():

    form = LoginForm()

    if form.validate_on_submit():

        username = form.username.data.strip()
        password = form.password.data

        with get_connection() as connection:

            user = connection.execute(
                """
                SELECT id, username, password_hash, patient_id
                FROM users
                WHERE username = ?
                """,
                (username,)
            ).fetchone()

        if user and check_password_hash(
            user["password_hash"], password
        ):

            session.clear()

            session["user_id"] = user["id"]
            session["patient_id"] = user["patient_id"]

            flash("Login successful!", "success")

            return redirect(url_for("dashboard"))

        flash("Invalid username or password.", "error")

    return render_template("login.html", form=form)


@app.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect(url_for("login"))

    with get_connection() as connection:

        patient = connection.execute(
            """
            SELECT patient_code, full_name, email,
                   phone, date_of_birth, dental_notes
            FROM patients
            WHERE id = ?
            """,
            (session["patient_id"],)
        ).fetchone()

        if not patient:
            session.clear()
            flash("Patient record not found. Please log in again.", "error")
            return redirect(url_for("login"))

        appointments = connection.execute(
            """
            SELECT appointment_date, appointment_time,
                   reason, status
            FROM appointments
            WHERE patient_id = ?
            ORDER BY appointment_date DESC, appointment_time DESC
            """,
            (session["patient_id"],)
        ).fetchall()

    return render_template(
        "dashboard.html",
        patient=patient,
        appointments=appointments
    )

@app.route("/logout")
def logout():

    session.clear()

    flash("You have been logged out successfully.", "success")

    return redirect(url_for("login"))

@app.route("/appointments", methods=["GET", "POST"])
def appointments():

    if "user_id" not in session:
        return redirect(url_for("login"))

    form = AppointmentForm()

    if form.validate_on_submit():

        appointment_date = form.appointment_date.data

        if appointment_date < date.today():
            flash("Please select a future appointment date.", "error")

        else:

            with get_connection() as connection:

                connection.execute(
                    """
                    INSERT INTO appointments (
                        patient_id,
                        appointment_date,
                        appointment_time,
                        reason
                    )
                    VALUES (?, ?, ?, ?)
                    """,
                    (
                        session["patient_id"],
                        appointment_date.isoformat(),
                        form.appointment_time.data.strftime("%H:%M"),
                        form.reason.data,
                    )
                )

            flash("Your appointment request was submitted successfully!", "success")

            return redirect(url_for("appointments"))

    return render_template(
        "appointments.html",
        form=form
    )
if __name__ == "__main__":
    app.run(debug=False)