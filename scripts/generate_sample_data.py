
from pathlib import Path

from werkzeug.security import generate_password_hash

from database import get_connection

# Find the project root directory.
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Locate the SQLite database.
DATABASE_PATH = PROJECT_ROOT / "instance" / "smilecare.db"

# Number of fictional patients to generate.
PATIENT_COUNT = 5

# Demonstration password (for local testing only).
DEMO_PASSWORD = "SmileCare-Demo-2026!"

# Artificial dental notes for our fictional patients.
DENTAL_NOTES = [
    "FICTIONAL TEST NOTE: Routine dental check-up example.",
    "FICTIONAL TEST NOTE: Demonstration of a dental cleaning record.",
    "FICTIONAL TEST NOTE: Artificial example of a tooth sensitivity record.",
    "FICTIONAL TEST NOTE: Sample record for a dental consultation.",
    "FICTIONAL TEST NOTE: Demonstration of a follow-up visit."
]


def generate_patient_records():
    """Build five obviously fictional patient records."""

    patients = []

    for number in range(1, PATIENT_COUNT + 1):
        patient_code = f"FICTIONAL-{number:03d}"
        username = f"fictional{number:03d}"

        patient = {
            "patient_code": patient_code,
            "username": username,
            "full_name": f"FICTIONAL PATIENT {number:03d}",
            "email": f"fictional{number:03d}@example.invalid",
            "phone": f"NOT-A-REAL-PHONE-{number:03d}",
            "date_of_birth": f"2000-01-{number:02d}",
            "dental_notes": DENTAL_NOTES[number - 1],
        }

        patients.append(patient)

    return patients

def save_patient_records():
    """Save fictional patients and their demonstration login accounts."""

    patients = generate_patient_records()

    with get_connection() as connection:

        for patient in patients:

            # Check whether this fictional patient already exists.
            existing_patient = connection.execute(
                "SELECT id FROM patients WHERE patient_code = ?",
                (patient["patient_code"],)
            ).fetchone()

            if existing_patient:
                patient_id = existing_patient["id"]

            else:
                cursor = connection.execute(
                    """
                    INSERT INTO patients (
                        patient_code,
                        full_name,
                        email,
                        phone,
                        date_of_birth,
                        dental_notes
                    )
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        patient["patient_code"],
                        patient["full_name"],
                        patient["email"],
                        patient["phone"],
                        patient["date_of_birth"],
                        patient["dental_notes"],
                    )
                )

                patient_id = cursor.lastrowid

            # Check whether this patient already has a login account.
            existing_user = connection.execute(
                """
                SELECT id, patient_id
                FROM users
                WHERE username = ?
                """,
                (patient["username"],)
            ).fetchone()

            if existing_user:
                if existing_user["patient_id"] != patient_id:
                    raise ValueError(
                        f"Username conflict: {patient['username']}"
                    )

                continue

            # Hash the demonstration password before storing it.
            password_hash = generate_password_hash(DEMO_PASSWORD)

            connection.execute(
                """
                INSERT INTO users (
                    username,
                    password_hash,
                    patient_id
                )
                VALUES (?, ?, ?)
                """,
                (
                    patient["username"],
                    password_hash,
                    patient_id,
                )
            )

    print(f"Successfully processed {len(patients)} fictional patients.")
    print("Their demonstration login accounts are ready.")


if __name__ == "__main__":
    save_patient_records()