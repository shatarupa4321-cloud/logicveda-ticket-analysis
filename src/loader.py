
import csv
from src.db_connection import get_connection


def load_month(csv_file, month):

    columns = [
        "TICKET_ID", "CREATED", "CLOSED", "ISSUE",
        "AREA", "STATE", "VIA", "CUST_ID", "PLAN"
    ]

    rows = []

    with open(csv_file, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            values = tuple(row[col] or None for col in columns)
            rows.append(values + (month,))

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tickets (
                id BIGINT AUTO_INCREMENT PRIMARY KEY,
                TICKET_ID VARCHAR(100),
                CREATED VARCHAR(100),
                CLOSED VARCHAR(100),
                ISSUE VARCHAR(150),
                AREA VARCHAR(150),
                STATE VARCHAR(100),
                VIA VARCHAR(100),
                CUST_ID VARCHAR(100),
                PLAN VARCHAR(100),
                source_month VARCHAR(7)
            )
        """)

        # Remove only this month's previous records
        cursor.execute(
            "DELETE FROM tickets WHERE source_month = %s",
            (month,)
        )

        query = """
            INSERT INTO tickets (
                TICKET_ID, CREATED, CLOSED, ISSUE,
                AREA, STATE, VIA, CUST_ID, PLAN, source_month
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        cursor.executemany(query, rows)
        conn.commit()

        cursor.execute(
          "SELECT COUNT(*) FROM tickets WHERE source_month = %s",
          (month,)
        )

        count = cursor.fetchone()[0]

        return count

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()
