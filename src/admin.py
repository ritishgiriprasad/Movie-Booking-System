
from db import get_connection


def verify_super_admin(admin_id):
    """Check whether the requesting account is a Super Admin."""

    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT role
                FROM Admins
                WHERE admin_id = %s
                """,
                (admin_id,),
            )

            admin = cursor.fetchone()

            if not admin or admin["role"] != "SUPER_ADMIN":
                raise PermissionError(
                    "Only the Super Admin can perform this action."
                )

    finally:
        connection.close()


def get_all_admins(requesting_admin_id):
    """Return administrator details for the Super Admin."""

    verify_super_admin(requesting_admin_id)

    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    admin_id,
                    username,
                    email,
                    role
                FROM Admins
                ORDER BY admin_id
                """
            )

            return cursor.fetchall()

    finally:
        connection.close()


def create_admin(requesting_admin_id, username, email, password):
    """Create a new regular administrator account."""

    verify_super_admin(requesting_admin_id)

    if not username.strip() or not email.strip() or not password:
        raise ValueError("All fields are required.")

    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO Admins (username, email, password, role)
                VALUES (%s, %s, %s, 'ADMIN')
                """,
                (username.strip(), email.strip(), password),
            )

            connection.commit()

            return cursor.lastrowid

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def delete_admin(requesting_admin_id, target_admin_id):
    """Delete a regular administrator account."""

    verify_super_admin(requesting_admin_id)

    if requesting_admin_id == target_admin_id:
        raise ValueError("You cannot delete your own account.")

    connection = get_connection()

    try:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT role
                FROM Admins
                WHERE admin_id = %s
                """,
                (target_admin_id,),
            )

            target_admin = cursor.fetchone()

            if not target_admin:
                raise ValueError("Administrator account not found.")

            if target_admin["role"] == "SUPER_ADMIN":
                raise PermissionError(
                    "A Super Admin account cannot be deleted here."
                )

            cursor.execute(
                """
                DELETE FROM Admins
                WHERE admin_id = %s
                """,
                (target_admin_id,),
            )

            connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
