"""Package review queries."""
from database import execute, query_all, query_one


def list_for_package(package_id):
    return query_all("SELECT * FROM reviews WHERE package_id = %s ORDER BY created_at DESC", (package_id,))


def summary(package_id):
    return query_one("SELECT ROUND(AVG(rating), 1) AS avg_rating, COUNT(*) AS n FROM reviews WHERE package_id = %s",
                     (package_id,))


def get_user_review(package_id, user_id):
    return query_one("SELECT * FROM reviews WHERE package_id = %s AND user_id = %s", (package_id, user_id))


def can_review(package_id, user_id):
    """Only travellers with a confirmed booking for the package may review it."""
    return query_one("SELECT id FROM bookings WHERE package_id = %s AND user_id = %s AND booking_status = 'Confirmed' "
                     "LIMIT 1", (package_id, user_id)) is not None


def save_review(package_id, user_id, name, rating, comment):
    if get_user_review(package_id, user_id):
        execute("UPDATE reviews SET rating = %s, comment = %s, reviewer_name = %s "
                "WHERE package_id = %s AND user_id = %s", (rating, comment, name, package_id, user_id))
    else:
        execute("INSERT INTO reviews (package_id, user_id, reviewer_name, rating, comment) VALUES (%s,%s,%s,%s,%s)",
                (package_id, user_id, name, rating, comment))


def list_all():
    return query_all("SELECT r.*, p.package_name FROM reviews r LEFT JOIN packages p ON p.id = r.package_id "
                     "ORDER BY r.created_at DESC LIMIT 500")


def get_review(review_id):
    return query_one("SELECT * FROM reviews WHERE id = %s", (review_id,))


def delete_review(review_id):
    execute("DELETE FROM reviews WHERE id = %s", (review_id,))


def count_reviews():
    return query_one("SELECT COUNT(*) AS n FROM reviews")["n"]
