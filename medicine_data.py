"""Medicine records and calculations for ExpiryEye."""

from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd


DATA_FOLDER = Path(__file__).parent / "data"
MEDICINE_FILE = DATA_FOLDER / "medicines.csv"
SALES_FILE = DATA_FOLDER / "sales.csv"

MEDICINE_COLUMNS = ["id", "name", "batch", "quantity", "expiry_date", "price", "min_stock"]
SALES_COLUMNS = ["date", "medicine_id", "medicine_name", "quantity"]


def setup_files():
    DATA_FOLDER.mkdir(exist_ok=True)
    if not MEDICINE_FILE.exists():
        pd.DataFrame(columns=MEDICINE_COLUMNS).to_csv(MEDICINE_FILE, index=False)
    if not SALES_FILE.exists():
        pd.DataFrame(columns=SALES_COLUMNS).to_csv(SALES_FILE, index=False)


def load_medicines():
    df = pd.read_csv(MEDICINE_FILE)
    return df


def load_sales():
    return pd.read_csv(SALES_FILE)


def add_medicine(name, batch, quantity, expiry_date, price, min_stock):
    if not name.strip() or not batch.strip():
        raise ValueError("Medicine name and batch are required")

    quantity = int(quantity)
    min_stock = int(min_stock)
    price = float(price)
    date.fromisoformat(expiry_date)  # The date should be written as YYYY-MM-DD.

    if quantity < 0 or min_stock < 0 or price < 0:
        raise ValueError("Quantity, price and minimum stock cannot be negative")

    df = load_medicines()
    new_id = 1 if df.empty else int(df["id"].max()) + 1

    new_row = {
        "id": new_id,
        "name": name.strip(),
        "batch": batch.strip(),
        "quantity": quantity,
        "expiry_date": expiry_date,
        "price": price,
        "min_stock": min_stock,
    }

    df.loc[len(df)] = new_row
    df.to_csv(MEDICINE_FILE, index=False)


def check_expiry():
    df = load_medicines()
    if df.empty:
        df["days_left"] = pd.Series(dtype=int)
        df["status"] = pd.Series(dtype=str)
        return df

    # Pandas compares the expiry dates with today's date.
    df["expiry_date"] = pd.to_datetime(df["expiry_date"])
    df["days_left"] = (df["expiry_date"] - pd.Timestamp(date.today())).dt.days
    df["status"] = "Good"

    df.loc[df["days_left"] <= 30, "status"] = "Expiring Soon"
    df.loc[df["days_left"] < 0, "status"] = "Expired"
    df.loc[df["quantity"] == 0, "status"] = "Out of Stock"

    df["expiry_date"] = df["expiry_date"].dt.strftime("%Y-%m-%d")
    return df


def sell_medicine(name, amount):
    amount = int(amount)
    if amount <= 0:
        raise ValueError("Enter a sale quantity greater than zero")

    df = load_medicines()
    today = date.today().isoformat()

    # Sell the earliest-expiring non-expired batch first (FEFO).
    matches = df[
        (df["name"].str.lower() == name.strip().lower())
        & (df["expiry_date"] >= today)
        & (df["quantity"] > 0)
    ].sort_values("expiry_date")

    if int(matches["quantity"].sum()) < amount:
        raise ValueError("There is not enough unexpired stock")

    remaining = amount
    for index, medicine in matches.iterrows():
        if remaining == 0:
            break
        sold = min(remaining, int(medicine["quantity"]))
        df.at[index, "quantity"] -= sold
        remaining -= sold

        sale = {
            "date": today,
            "medicine_id": int(medicine["id"]),
            "medicine_name": medicine["name"],
            "quantity": sold,
        }
        pd.DataFrame([sale]).to_csv(SALES_FILE, mode="a", header=False, index=False)

    df.to_csv(MEDICINE_FILE, index=False)


def stock_report():
    medicines = load_medicines()
    sales = load_sales()
    report = []
    today = date.today()

    for name in medicines["name"].drop_duplicates():
        group = medicines[medicines["name"] == name]

        # Expired medicines should not count as available stock.
        usable = group[group["expiry_date"] >= today.isoformat()]
        stock = int(usable["quantity"].sum())
        min_stock = int(group["min_stock"].max())

        daily_sales = []
        for day in range(7):
            day_date = (today - timedelta(days=day)).isoformat()
            sold = sales[
                (sales["medicine_name"] == name)
                & (sales["date"] == day_date)
            ]["quantity"].sum()
            daily_sales.append(int(sold))

        # NumPy gives a simple estimate based on the past 7 days.
        average = float(np.mean(daily_sales))
        next_week = int(np.ceil(average * 7))
        order = max(0, max(next_week, min_stock) - stock)

        report.append({
            "medicine": name,
            "available": stock,
            "daily_average": round(average, 2),
            "next_7_days": next_week,
            "order": order,
        })

    return pd.DataFrame(report, columns=[
        "medicine", "available", "daily_average", "next_7_days", "order"
    ])
