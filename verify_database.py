from database import get_connection


with get_connection() as connection:

    # Count fictional patient records.
    patient_count = connection.execute(
        "SELECT COUNT(*) AS total FROM patients"
    ).fetchone()["total"]

    # Count login accounts.
    user_count = connection.execute(
        "SELECT COUNT(*) AS total FROM users"
    ).fetchone()["total"]

    # Retrieve patient details for verification.
    patients = connection.execute(
        """
        SELECT patient_code, full_name, email,
               is_fictional, data_classification
        FROM patients
        ORDER BY id
        """
    ).fetchall()

    print("\n--- SMILECARE DATABASE VERIFICATION ---")
    print(f"Total patients: {patient_count}")
    print(f"Total user accounts: {user_count}")

    print("\nPatient records:")

    for patient in patients:
        print(
            f"{patient['patient_code']} | "
            f"{patient['full_name']} | "
            f"{patient['email']} | "
            f"Fictional: {patient['is_fictional']} | "
            f"Classification: {patient['data_classification']}"
        )