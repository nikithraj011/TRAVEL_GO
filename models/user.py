"""User queries."""
from database import execute, query_all, query_one


def create_user(full_name, email, phone, password_hash):
    user_id, _ = execute(
        "INSERT INTO users (full_name, email, phone, password) VALUES (%s, %s, %s, %s)",
        (full_name, email, phone, password_hash),
    )
    return user_id


def get_by_email(email):
    return query_one("SELECT * FROM users WHERE email = %s", (email,))


def get_by_id(user_id):
    return query_one("SELECT * FROM users WHERE id = %s", (user_id,))


def update_profile(user_id, full_name, phone):
    execute("UPDATE users SET full_name = %s, phone = %s WHERE id = %s", (full_name, phone, user_id))


def update_password(user_id, password_hash):
    execute("UPDATE users SET password = %s WHERE id = %s", (password_hash, user_id))


def list_users(search=""):
    sql = (
        "SELECT u.*, (SELECT COUNT(*) FROM bookings b WHERE b.user_id = u.id) AS booking_count "
        "FROM users u"
    )
    params = ()
    if search:
        sql += " WHERE u.full_name LIKE %s OR u.email LIKE %s OR u.phone LIKE %s"
        like = f"%{search}%"
        params = (like, like, like)
    return query_all(sql + " ORDER BY u.created_at DESC LIMIT 500", params)


def set_active(user_id, active):
    execute("UPDATE users SET is_active = %s WHERE id = %s", (1 if active else 0, user_id))


def delete_user(user_id):
    execute("DELETE FROM users WHERE id = %s", (user_id,))


def count_users():
    return query_one("SELECT COUNT(*) AS n FROM users")["n"]
