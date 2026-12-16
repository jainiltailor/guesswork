# Guesswork ledger

Task: Add a button that exports this month's orders as a CSV file
Started: 2026-12-15 10:02

## G1: Which orders count as "this month"

- Guess: "This month" means the calendar month so far, using the UK time zone.
- Why: The request doesn't say, and order times are stored in UTC.
- Cost if wrong: 3
- Chance wrong: 2
- Status: CHANGED
- Answer: Use the last 30 days, not the calendar month. Finance reconciles on a rolling basis.
- Where: shop/export.py:18

## G2: How money is written in the file

- Guess: Amounts are written in pounds with two decimal places and no currency sign, for example 12.00.
- Why: The screen shows "£12.00", but spreadsheets treat the £ sign as text.
- Cost if wrong: 2
- Chance wrong: 2
- Status: CONFIRMED
- Where: shop/export.py:31

## G3: Who can use the export

- Guess: Only staff with the admin role can see the export button.
- Why: Orders include customer names and addresses, and the other admin pages check this role.
- Cost if wrong: 3
- Chance wrong: 1
- Status: CONFIRMED
- Where: shop/views.py:72, shop/templates/orders.html:9

## G4: Cancelled orders

- Guess: Cancelled orders are left out of the file.
- Why: The orders page hides them by default.
- Cost if wrong: 2
- Chance wrong: 3
- Status: CHANGED
- Answer: Include them, with a "status" column, so refunds can be matched.
- Where: shop/export.py:22

## G5: File name

- Guess: The file is named orders-YYYY-MM.csv.
- Why: Nothing specified; this sorts well in a folder.
- Cost if wrong: 1
- Chance wrong: 2
- Status: ASSUMED
- Where: shop/export.py:12

## G6: Column order

- Guess: Columns follow the order shown on the orders page.
- Why: Users already know that layout.
- Cost if wrong: 1
- Chance wrong: 1
- Status: ASSUMED
- Where: shop/export.py:25
