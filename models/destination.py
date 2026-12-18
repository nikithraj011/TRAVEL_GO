"""Destination queries."""
from database import execute, query_all, query_one


def list_destinations(search="", country="", limit=None):
    sql = (
        "SELECT d.*, (SELECT COUNT(*) FROM packages p WHERE p.destination_id = d.id) AS package_count, "
        "(SELECT MIN(p.price) FROM packages p WHERE p.destination_id = d.id) AS min_price "
        "FROM destinations d WHERE 1=1"
    )
    params = []
    if search:
        sql += " AND (d.name LIKE %s OR d.location LIKE %s OR d.short_description LIKE %s)"
        like = f"%{search}%"
        params += [like, like, like]
    if country:
        sql += " AND d.country = %s"
        params.append(country)
    sql += " ORDER BY d.name"
    if limit:
        sql += " LIMIT %s"
        params.append(int(limit))
    return query_all(sql, tuple(params))


def get_destination(dest_id):
    return query_one("SELECT * FROM destinations WHERE id = %s", (dest_id,))


def list_countries():
    return [r["country"] for r in query_all("SELECT DISTINCT country FROM destinations ORDER BY country")]


def create_destination(d):
    new_id, _ = execute(
        "INSERT INTO destinations (name, location, country, short_description, description, image, "
        "attractions, best_time_to_visit, travel_info) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)",
        (d["name"], d["location"], d["country"], d["short_description"], d["description"], d["image"],
         d["attractions"], d["best_time_to_visit"], d["travel_info"]),
    )
    return new_id


def update_destination(dest_id, d):
    execute(
        "UPDATE destinations SET name=%s, location=%s, country=%s, short_description=%s, description=%s, "
        "image=%s, attractions=%s, best_time_to_visit=%s, travel_info=%s WHERE id=%s",
        (d["name"], d["location"], d["country"], d["short_description"], d["description"], d["image"],
         d["attractions"], d["best_time_to_visit"], d["travel_info"], dest_id),
    )


def delete_destination(dest_id):
    execute("DELETE FROM destinations WHERE id = %s", (dest_id,))


def count_destinations():
    return query_one("SELECT COUNT(*) AS n FROM destinations")["n"]
