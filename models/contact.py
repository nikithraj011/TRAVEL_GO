"""Contact message queries."""
from database import execute, query_all, query_one


def create_message(name, email, subject, message):
    execute("INSERT INTO contact_messages (name, email, subject, message) VALUES (%s,%s,%s,%s)",
            (name, email, subject, message))


def list_messages(status="", search=""):
    sql = "SELECT * FROM contact_messages WHERE 1=1"
    params = []
    if status:
        sql += " AND status = %s"
        params.append(status)
    if search:
        sql += " AND (name LIKE %s OR email LIKE %s OR subject LIKE %s OR message LIKE %s)"
        params += [f"%{search}%"] * 4
    return query_all(sql + " ORDER BY created_at DESC LIMIT 500", tuple(params))


def get_message(message_id):
    return query_one("SELECT * FROM contact_messages WHERE id = %s", (message_id,))


def set_status(message_id, status):
    execute("UPDATE contact_messages SET status = %s WHERE id = %s", (status, message_id))


def delete_message(message_id):
    execute("DELETE FROM contact_messages WHERE id = %s", (message_id,))


def count_new():
    return query_one("SELECT COUNT(*) AS n FROM contact_messages WHERE status = 'New'")["n"]
