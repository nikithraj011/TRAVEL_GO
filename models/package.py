"""Travel package queries."""
from database import execute, query_all, query_one

BASE_SELECT = (
    "SELECT p.*, d.name AS destination_name, d.location AS destination_location, "
    "d.image AS destination_image, d.best_time_to_visit AS destination_best_time, "
    "(SELECT ROUND(AVG(r.rating), 1) FROM reviews r WHERE r.package_id = p.id) AS avg_rating, "
    "(SELECT COUNT(*) FROM reviews r WHERE r.package_id = p.id) AS review_count "
    "FROM packages p JOIN destinations d ON d.id = p.destination_id"
)

# Budget / duration filter options shown in the UI: key -> (min, max) ; None = unbounded
BUDGET_RANGES = {
    "under-15000": (0, 15000),
    "15000-30000": (15000, 30000),
    "30000-60000": (30000, 60000),
    "60000-plus": (60000, None),
}
DURATION_RANGES = {
    "1-3": (1, 3),
    "4-5": (4, 5),
    "6-7": (6, 7),
    "8-plus": (8, None),
}


def list_packages(search="", destination_id=None, budget="", duration="", category="", limit=None):
    sql = BASE_SELECT + " WHERE 1=1"
    params = []
    if search:
        sql += " AND (p.package_name LIKE %s OR d.name LIKE %s OR p.description LIKE %s)"
        like = f"%{search}%"
        params += [like, like, like]
    if destination_id:
        sql += " AND p.destination_id = %s"
        params.append(destination_id)
    if budget in BUDGET_RANGES:
        low, high = BUDGET_RANGES[budget]
        sql += " AND p.price >= %s"
        params.append(low)
        if high is not None:
            sql += " AND p.price < %s"
            params.append(high)
    if duration in DURATION_RANGES:
        low, high = DURATION_RANGES[duration]
        sql += " AND p.duration >= %s"
        params.append(low)
        if high is not None:
            sql += " AND p.duration <= %s"
            params.append(high)
    if category:
        sql += " AND p.category = %s"
        params.append(category)
    sql += " ORDER BY p.price"
    if limit:
        sql += " LIMIT %s"
        params.append(int(limit))
    return query_all(sql, tuple(params))


def get_package(package_id):
    return query_one(BASE_SELECT + " WHERE p.id = %s", (package_id,))


def packages_for_destination(dest_id):
    return query_all(BASE_SELECT + " WHERE p.destination_id = %s ORDER BY p.price", (dest_id,))


def list_categories():
    return [r["category"] for r in query_all("SELECT DISTINCT category FROM packages ORDER BY category")]


def create_package(p):
    new_id, _ = execute(
        "INSERT INTO packages (destination_id, package_name, category, description, duration, price, image, "
        "inclusions, exclusions, itinerary, accommodation, transportation) "
        "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
        (p["destination_id"], p["package_name"], p["category"], p["description"], p["duration"], p["price"],
         p["image"], p["inclusions"], p["exclusions"], p["itinerary"], p["accommodation"], p["transportation"]),
    )
    return new_id


def update_package(package_id, p):
    execute(
        "UPDATE packages SET destination_id=%s, package_name=%s, category=%s, description=%s, duration=%s, "
        "price=%s, image=%s, inclusions=%s, exclusions=%s, itinerary=%s, accommodation=%s, transportation=%s "
        "WHERE id=%s",
        (p["destination_id"], p["package_name"], p["category"], p["description"], p["duration"], p["price"],
         p["image"], p["inclusions"], p["exclusions"], p["itinerary"], p["accommodation"], p["transportation"],
         package_id),
    )


def delete_package(package_id):
    execute("DELETE FROM packages WHERE id = %s", (package_id,))


def count_packages():
    return query_one("SELECT COUNT(*) AS n FROM packages")["n"]
