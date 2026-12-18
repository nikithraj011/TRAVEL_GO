"""Booking queries."""
from database import execute, query_all, query_one


def create_booking(b):
    new_id, _ = execute(
        "INSERT INTO bookings (booking_reference, user_id, package_id, package_name, destination_name, "
        "customer_name, email, phone, number_of_travelers, travel_date, total_price, special_requests) "
        "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
        (b["reference"], b["user_id"], b["package_id"], b["package_name"], b["destination_name"],
         b["customer_name"], b["email"], b["phone"], b["travelers"], b["travel_date"], b["total_price"],
         b["special_requests"]),
    )
    return new_id


def reference_exists(reference):
    return query_one("SELECT id FROM bookings WHERE booking_reference = %s", (reference,)) is not None


def get_by_reference(reference, user_id=None):
    sql = (
        "SELECT b.*, p.duration, p.image AS package_image, d.image AS destination_image "
        "FROM bookings b LEFT JOIN packages p ON p.id = b.package_id "
        "LEFT JOIN destinations d ON d.id = p.destination_id WHERE b.booking_reference = %s"
    )
    params = [reference]
    if user_id is not None:
        sql += " AND b.user_id = %s"
        params.append(user_id)
    return query_one(sql, tuple(params))


def get_by_id(booking_id):
    return query_one(
        "SELECT b.*, p.duration, u.full_name AS account_name, u.email AS account_email "
        "FROM bookings b LEFT JOIN packages p ON p.id = b.package_id "
        "LEFT JOIN users u ON u.id = b.user_id WHERE b.id = %s",
        (booking_id,),
    )


def list_for_user(user_id):
    return query_all(
        "SELECT b.*, d.image AS destination_image FROM bookings b "
        "LEFT JOIN packages p ON p.id = b.package_id LEFT JOIN destinations d ON d.id = p.destination_id "
        "WHERE b.user_id = %s ORDER BY b.created_at DESC",
        (user_id,),
    )


def list_all(search="", status=""):
    sql = "SELECT * FROM bookings WHERE 1=1"
    params = []
    if search:
        sql += (" AND (booking_reference LIKE %s OR customer_name LIKE %s OR email LIKE %s "
                "OR package_name LIKE %s OR destination_name LIKE %s)")
        like = f"%{search}%"
        params += [like] * 5
    if status:
        sql += " AND booking_status = %s"
        params.append(status)
    return query_all(sql + " ORDER BY created_at DESC LIMIT 500", tuple(params))


def update_status(booking_id, status):
    execute("UPDATE bookings SET booking_status = %s WHERE id = %s", (status, booking_id))


def update_status_for_user(booking_id, user_id, status):
    execute("UPDATE bookings SET booking_status = %s WHERE id = %s AND user_id = %s",
            (status, booking_id, user_id))


def count_by_status():
    rows = query_all("SELECT booking_status, COUNT(*) AS n FROM bookings GROUP BY booking_status")
    counts = {r["booking_status"]: r["n"] for r in rows}
    counts["Total"] = sum(counts.values())
    return counts
