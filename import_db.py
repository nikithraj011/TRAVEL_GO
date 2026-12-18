"""Imports database/travelgo_db.sql using the settings in .env (no mysql command needed).
Run:  python import_db.py
WARNING: drops and recreates the TravelGo tables."""
import os
import mysql.connector
from config import Config


def split_sql(text):
    """Split a SQL script into statements, ignoring ';' inside quotes and '--' comments."""
    statements, buf, quote, i = [], [], None, 0
    while i < len(text):
        ch = text[i]
        if quote:
            buf.append(ch)
            if ch == "\\" and i + 1 < len(text):
                buf.append(text[i + 1]); i += 1
            elif ch == quote:
                quote = None
        elif ch in ("'", '"', "`"):
            quote = ch; buf.append(ch)
        elif text.startswith("--", i):
            while i < len(text) and text[i] != "\n":
                i += 1
            continue
        elif ch == ";":
            stmt = "".join(buf).strip()
            if stmt:
                statements.append(stmt)
            buf = []
        else:
            buf.append(ch)
        i += 1
    tail = "".join(buf).strip()
    if tail:
        statements.append(tail)
    return statements


def main():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "database", "travelgo_db.sql")
    with open(path, encoding="utf-8") as f:
        statements = split_sql(f.read())
    conn = mysql.connector.connect(host=Config.DB_HOST, port=Config.DB_PORT, user=Config.DB_USER,
                                   password=Config.DB_PASSWORD, charset="utf8mb4")
    cur = conn.cursor()
    for n, stmt in enumerate(statements, 1):
        try:
            cur.execute(stmt)
        except mysql.connector.Error as exc:
            print(f"\nERROR in statement {n}:\n{stmt[:300]}\n\n{exc}")
            raise SystemExit(1)
    conn.commit()
    cur.execute("USE travelgo_db")
    cur.execute("SHOW TABLES")
    print("Import finished. Tables:", [r[0] for r in cur.fetchall()])
    cur.execute("SELECT COUNT(*) FROM destinations")
    print("Destinations:", cur.fetchone()[0])
    conn.close()


if __name__ == "__main__":
    main()
