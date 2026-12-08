# Fulfilment Copilot (Odoo 19)

Helps sales answer "when can we really deliver, is it profitable, and which orders are in trouble?"
Works across Sales, Inventory, Purchase and Manufacturing.

## How it works

| Where | What you do | What it does |
|---|---|---|
| Quotation | Click **Check Promise Date** | For each line: free stock, else incoming receipts (after orders already waiting), else manufacturing (BoM time + short components), else vendor lead time. Order promise date = latest line date. |
| Quotation | Same click | True margin % (cheaper of make/buy cost, discounts included), make-or-buy advice, warning below the minimum margin, priority ranking against orders competing for the same stock. |
| Quotation | **Apply as Delivery Date** | Copies the promise date to the delivery date. |
| Sales > Order Risk | Click **Refresh** | Scores confirmed orders still to be delivered (0-100) with reasons. A daily cron refreshes it and creates a to-do for the salesperson when an order becomes High or Critical. |

Settings: customer tier on the partner (Sales & Purchase tab), **Expected Scrap %** on the product (General Information tab), system parameter `fulfilment_copilot.min_margin` (default 10).

## Install for testing

Option A, Docker: `docker compose up` in the repo root, open http://localhost:8069, create a database.
Option B, your own Odoo 19: add the repo folder to `addons_path`, restart, Apps > Update Apps List.

Then install **Fulfilment Copilot**; it installs Sales, Inventory, Purchase and Manufacturing as dependencies.
Automated tests: `odoo-bin -d <testdb> -i fulfilment_copilot --test-tags fulfilment_copilot --stop-after-init`

## Test walkthrough (manual)

Prepare: in Inventory, make sure the warehouse is set up. For every product below tick **Track Inventory**.

1. **In stock.** Product A, update on-hand to 10. Quote 5 units, click Check Promise Date. Expect: source "In stock", promise date today.
2. **Incoming receipt.** Product B, on-hand 0. Create a purchase order for 20 units with a receipt date 5 days ahead and confirm. Quote 5 units. Expect: source "Incoming receipt", date = receipt date + 1 day.
3. **Vendor lead time.** Product C, on the Purchase tab add a vendor with delay 7 days and price 3. Quote 5. Expect: source "New purchase", date = today + 7 days (+ purchase security lead), Buy Cost 3.
4. **Manufacture.** Product D with a BoM (components E and F, 1 operation of 30 min at a work centre with an hourly cost, produce delay 2 days). Leave component E at 0 stock with a vendor delay of 4 days. Quote 3. Expect: source "Manufacture", date = today + 2 + 4 days; Make Cost shows materials + operation cost.
5. **Margin.** On product D set Expected Scrap % to 5 and quote it with a 30% discount. Expect True Margin % to drop and a warning if under 10%.
6. **No supply.** Product G with no stock, no vendor, no BoM. Expect source "No supply found", no promise date, and a warning.
7. **Competition and priority.** Set partner tiers (Gold, Standard). Confirm a sale order for product B that exceeds free stock, then quote the same product for another customer and click Check Promise Date on both. Expect a ranked list "Scarce stock: N orders compete" with scores.
8. **Risk dashboard.** With the confirmed order from step 7 and a delivery date in the past, open Sales > Order Risk and click **Refresh** (the list is empty until the first refresh). Expect the order with overdue days and reason text. Run the cron from Settings > Technical > Scheduled Actions to test the to-do activity.

If something fails, copy the traceback or the screen and send it back, and it will be fixed.

## Known limits

No work-centre capacity, calendar days only, BoM line units not converted, advice only (reservations are not changed), refreshing the risk list scans all confirmed orders.
