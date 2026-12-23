from pathlib import Path
from src.loader import load_month
from src.db_connection import get_connection


def get_ticket_records(month):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT TICKET_ID, CREATED, CLOSED, ISSUE,
                   AREA, STATE, VIA, CUST_ID, PLAN
            FROM tickets
            WHERE source_month = %s
            ORDER BY TICKET_ID
        """, (month,))

        return cursor.fetchall()

    finally:
        cursor.close()
        conn.close()


def test_repeat_load():

    project_path = Path(__file__).resolve().parents[1]

    csv_file = (
        project_path / "data" / "raw" / "TB_tickets_2025_11.csv"
    )

    month = "2025-11"

    # First load
    first_count = load_month(csv_file, month)
    first_records = get_ticket_records(month)

    # Second load
    second_count = load_month(csv_file, month)
    second_records = get_ticket_records(month)

    # Print row counts
    print(f"First load: {first_count}")
    print(f"Second load: {second_count}")

    # Verify repeat loading
    assert first_count == second_count
    assert first_records == second_records