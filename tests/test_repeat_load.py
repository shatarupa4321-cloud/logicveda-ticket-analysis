
from pathlib import Path
from src.loader import load_month


def test_repeat_load():

    project_path = Path(__file__).resolve().parents[1]

    csv_file = (
        project_path
        / "data"
        / "raw"
        / "TB_tickets_2025_11.csv"
    )

    month = "2025-11"

    # First load
    first_count = load_month(csv_file, month)

    # Second load
    second_count = load_month(csv_file, month)

    print("First load:", first_count)
    print("Second load:", second_count)

    assert first_count == second_count
