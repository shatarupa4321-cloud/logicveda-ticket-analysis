
import pandas as pd
from pathlib import Path

DATA_DIR = Path("data/raw")
OUTPUT_DIR = Path("data/dashboard")

files = sorted(DATA_DIR.glob("TB_tickets_20??_??.csv"))

if not files:
    raise FileNotFoundError("No monthly ticket files found.")

df = pd.concat(
    [pd.read_csv(file) for file in files],
    ignore_index=True
)

df["CREATED"] = pd.to_datetime(
    df["CREATED"],
    dayfirst=True,
    errors="coerce"
)

df = df.dropna(subset=["CREATED", "CUST_ID", "TICKET_ID"])

for col in ["CUST_ID", "ISSUE", "AREA", "STATE"]:
    df[col] = df[col].fillna("UNKNOWN").astype(str).str.strip()

df["ISSUE"] = df["ISSUE"].str.upper()
df["AREA"] = df["AREA"].str.upper()
df["STATE"] = df["STATE"].str.upper()

df = df.sort_values("CREATED").copy()

previous = df.groupby(
    ["CUST_ID", "ISSUE"]
)["CREATED"].shift(1)

df["IS_REPEAT"] = (
    (df["CREATED"] - previous <= pd.Timedelta(days=7))
    & previous.notna()
)

# Keep only dashboard-required fields.
# Generate new IDs instead of exposing original ticket IDs.
dashboard_df = pd.DataFrame({
    "TICKET_ID": [
        f"T{i:06d}" for i in range(1, len(df) + 1)
    ],
    "CREATED": df["CREATED"],
    "ISSUE": df["ISSUE"],
    "AREA": df["AREA"],
    "STATE": df["STATE"],
    "IS_REPEAT": df["IS_REPEAT"]
})

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

dashboard_df.to_csv(
    OUTPUT_DIR / "tickets_dashboard.csv",
    index=False
)

print("Dashboard dataset created successfully!")
print("Total records:", len(dashboard_df))
print("Repeat tickets:", dashboard_df["IS_REPEAT"].sum())
print("Columns:", dashboard_df.columns.tolist())
