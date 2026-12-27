# ExpiryEye — Student Version

A beginner-friendly Python semester project for managing medicine expiry dates and inventory.

## Libraries
- **Pandas:** reads and updates CSV files, finds expiring/expired medicine batches.
- **NumPy:** calculates average daily sales and a simple 7-day demand estimate.
- **Tkinter:** creates the desktop window, tabs, forms and tables (comes with most Python installations).

## Files
- `main.py` — interface (buttons, forms, and tables).
- `medicine_data.py` — inventory calculations and CSV operations.
- `data/medicines.csv` — sample medicine batches.
- `data/sales.csv` — sample sales history.

## How to run
1. Install Python and open this folder in VS Code.
2. Open a terminal and type:

   ```bash
   pip install -r requirements.txt
   python main.py
   ```

## Try these steps in the program
1. Open **Inventory** to see expiry warnings.
2. Choose **Add Medicine** and add a new batch (date format `YYYY-MM-DD`).
3. Choose **Record Sale** and sell a few units.
4. Look again at **Inventory**; quantity should decrease.
5. Open **Stock Report** to see average daily sales, estimated demand, and how many units to order.

## How the simple calculation works
If daily sales over 7 days are `0, 3, 2, 5, 0, 4, 0`, then:

- NumPy average daily sales = `np.mean(...)` = 2
- Estimated next week's demand = `np.ceil(2 * 7)` = 14 units
- Suggested order = max(0, max(14, minimum stock) - available usable stock)

The calculation uses historical averages, **not machine learning**. It assumes sales in the next week will look like the previous week.

## Notes
- For a school project or demonstration, CSV storage is fine; it is not a real pharmacy system.
- Multiple batches of one medicine may have different expiry dates.
- A sale uses the batch that expires first, while excluding expired stock.
- The sample sales and expiry dates relate to November 2026; you can edit them to demonstrate different scenarios.
- Read and modify the functions yourself, and be ready to explain each calculation in your viva.
