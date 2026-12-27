"""ExpiryEye - A simple medicine inventory desktop project."""

import tkinter as tk
from tkinter import ttk, messagebox

from medicine_data import (
    setup_files, check_expiry, add_medicine,
    sell_medicine, stock_report, load_medicines,
)


setup_files()
root = tk.Tk()
root.title("ExpiryEye - Medicine Expiry and Stock Manager")
root.geometry("1030x650")

heading = tk.Label(root, text="ExpiryEye", font=("Arial", 23, "bold"))
heading.pack(pady=(15, 2))
tk.Label(root, text="Medicine Expiry and Stock Management System").pack(pady=(0, 12))

notebook = ttk.Notebook(root)
notebook.pack(fill="both", expand=True, padx=18, pady=10)

inventory_tab = ttk.Frame(notebook)
add_tab = ttk.Frame(notebook)
sale_tab = ttk.Frame(notebook)
report_tab = ttk.Frame(notebook)

notebook.add(inventory_tab, text="Inventory")
notebook.add(add_tab, text="Add Medicine")
notebook.add(sale_tab, text="Record Sale")
notebook.add(report_tab, text="Stock Report")


def make_table(parent, columns):
    frame = ttk.Frame(parent)
    frame.pack(fill="both", expand=True, padx=12, pady=12)
    table = ttk.Treeview(frame, columns=columns, show="headings")
    for column in columns:
        table.heading(column, text=column.replace("_", " ").title())
        table.column(column, width=125, anchor="center")
    scrollbar = ttk.Scrollbar(frame, orient="vertical", command=table.yview)
    table.configure(yscrollcommand=scrollbar.set)
    table.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")
    return table


def fill_table(table, data, columns):
    for item in table.get_children():
        table.delete(item)
    for _, row in data.iterrows():
        values = [row[column] for column in columns]
        table.insert("", "end", values=values)


# ----- Inventory tab -----
inventory_top = ttk.Frame(inventory_tab)
inventory_top.pack(fill="x", padx=12, pady=12)

summary = ttk.Label(inventory_top, text="", font=("Arial", 11, "bold"))
summary.pack(side="left")

inventory_columns = [
    "id", "name", "batch", "quantity", "expiry_date", "days_left", "status"
]
inventory_table = make_table(inventory_tab, inventory_columns)


def refresh_inventory():
    df = check_expiry()
    fill_table(inventory_table, df, inventory_columns)
    expiring = len(df[df["status"] == "Expiring Soon"])
    expired = len(df[df["status"] == "Expired"])
    summary.config(text=f"Medicine batches: {len(df)}     Expiring soon: {expiring}     Expired: {expired}")


ttk.Button(inventory_top, text="Refresh", command=refresh_inventory).pack(side="right")


# ----- Add medicine tab -----
form = ttk.Frame(add_tab)
form.pack(pady=32)

fields = [
    ("Medicine Name", "name"),
    ("Batch Number", "batch"),
    ("Quantity", "quantity"),
    ("Expiry Date (YYYY-MM-DD)", "expiry_date"),
    ("Price (PKR)", "price"),
    ("Minimum Stock", "min_stock"),
]

entries = {}
for row_number, (label_text, key) in enumerate(fields):
    ttk.Label(form, text=label_text).grid(row=row_number, column=0, sticky="w", padx=12, pady=9)
    entry = ttk.Entry(form, width=32)
    entry.grid(row=row_number, column=1, padx=12, pady=9)
    entries[key] = entry


def save_medicine():
    try:
        add_medicine(
            entries["name"].get(),
            entries["batch"].get(),
            entries["quantity"].get(),
            entries["expiry_date"].get(),
            entries["price"].get(),
            entries["min_stock"].get(),
        )
        messagebox.showinfo("Saved", "Medicine added successfully")
        for entry in entries.values():
            entry.delete(0, tk.END)
        refresh_all()
        notebook.select(inventory_tab)
    except (ValueError, TypeError) as error:
        messagebox.showerror("Invalid Input", str(error))


ttk.Button(form, text="Save Medicine", command=save_medicine).grid(
    row=len(fields), column=0, columnspan=2, pady=20
)


# ----- Sale tab -----
sale_form = ttk.Frame(sale_tab)
sale_form.pack(pady=70)

ttk.Label(sale_form, text="Medicine Name").grid(row=0, column=0, padx=12, pady=12)
medicine_choice = ttk.Combobox(sale_form, width=30, state="readonly")
medicine_choice.grid(row=0, column=1, padx=12, pady=12)

ttk.Label(sale_form, text="Quantity to Sell").grid(row=1, column=0, padx=12, pady=12)
sale_quantity = ttk.Entry(sale_form, width=32)
sale_quantity.grid(row=1, column=1, padx=12, pady=12)


def record_sale():
    try:
        if not medicine_choice.get():
            raise ValueError("Select a medicine")
        sell_medicine(medicine_choice.get(), sale_quantity.get())
        messagebox.showinfo("Sale Saved", "Sale recorded and stock updated")
        sale_quantity.delete(0, tk.END)
        refresh_all()
    except (ValueError, TypeError) as error:
        messagebox.showerror("Sale Error", str(error))


ttk.Button(sale_form, text="Record Sale", command=record_sale).grid(
    row=2, column=0, columnspan=2, pady=20
)
ttk.Label(sale_tab, text="Expired batches are not sold. The earliest valid batch is used first.").pack()


# ----- Stock report tab -----
report_top = ttk.Frame(report_tab)
report_top.pack(fill="x", padx=12, pady=12)

ttk.Label(report_top, text="Estimated demand based on the last 7 days of sales").pack(side="left")
report_columns = ["medicine", "available", "daily_average", "next_7_days", "order"]
report_table = make_table(report_tab, report_columns)


def refresh_report():
    fill_table(report_table, stock_report(), report_columns)


ttk.Button(report_top, text="Refresh Report", command=refresh_report).pack(side="right")


def refresh_all():
    refresh_inventory()
    refresh_report()
    names = load_medicines()["name"].drop_duplicates().tolist()
    medicine_choice["values"] = names
    if medicine_choice.get() not in names:
        medicine_choice.set("")


refresh_all()
root.mainloop()
