from getpass import getpass

from psycopg.errors import UniqueViolation

from auth import hash_password
from database import get_connection


def main():
    print("Create EstateFlow AI admin account")

    full_name = input("Full name: ").strip()
    email = input("Email: ").strip().lower()

    if not full_name or not email:
        print("Name and email are required.")
        return

    password = getpass("Create password (minimum 12 characters): ")
    confirmation = getpass("Confirm password: ")

    if len(password) < 12:
        print("Password must contain at least 12 characters.")
        return

    if password != confirmation:
        print("Passwords do not match.")
        return

    password_hash = hash_password(password)

    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO staff_users
                        (full_name, email, password_hash, role)
                    VALUES (%s, %s, %s, 'admin')
                    RETURNING staff_user_id
                    """,
                    (full_name, email, password_hash),
                )
                staff_user_id = cur.fetchone()[0]

        print(f"Admin account created successfully. ID: {staff_user_id}")

    except UniqueViolation:
        print("An account with that email already exists.")


if __name__ == "__main__":
    main()