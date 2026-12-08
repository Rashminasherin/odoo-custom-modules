# Odoo Custom Modules

A collection of custom Odoo addons built to practice and showcase Odoo module development
(models, views, security, business logic). Targets **Odoo 19.0** (Community).

## Modules

| Module | Description |
|---|---|
| `fulfilment_copilot` | Sales + Inventory + Manufacturing: realistic promise dates on quotations (phases 1-3, see below). |
| `library_management` | Starter example: manage library books (model, list/form views, menu, access rights). |

## Module structure

```
library_management/
├── __init__.py             # imports the models package
├── __manifest__.py         # module metadata: name, version, depends, data files
├── models/
│   ├── __init__.py
│   └── library_book.py     # library.book model (fields + a computed field)
├── security/
│   └── ir.model.access.csv # access rights for the model
└── views/
    └── library_book_views.xml  # list/form views, action and menus
```

## Installing

1. Clone this repo and add its folder to your Odoo `addons_path`, e.g.
   ```
   odoo-bin -c odoo.conf --addons-path=/path/to/odoo/addons,/path/to/odoo-custom-modules
   ```
2. Restart Odoo, enable Developer Mode, go to **Apps → Update Apps List**.
3. Search for **Library Management** and click **Install**, or from the command line:
   ```
   odoo-bin -c odoo.conf -d <db> -i library_management
   ```

## Roadmap

New modules will be added here, one folder per addon.

## Fulfilment Copilot (`fulfilment_copilot`)

Full usage guide, install steps and a manual test walkthrough: [fulfilment_copilot/README.md](fulfilment_copilot/README.md). Quick start for testing: `docker compose up`, then open http://localhost:8069.

Answers "when can we really deliver this?" while the salesperson is still writing the quote.

**Phase 1 (this version)** - on a quotation click **Check Promise Date**. For each line it looks at:
1. free stock in the order's warehouse -> ready now;
2. otherwise incoming purchase receipts (after orders already waiting for the same stock, FIFO) -> receipt date + 1 day;
3. otherwise manufacturing: BoM `produce_delay` + manufacturing lead + the longest vendor lead time of any short component;
4. otherwise the product's vendor lead time + purchase security lead.

The order gets the latest line date, plus a list of other orders waiting on the same stock. **Apply as Delivery Date** copies it to the delivery date.

Known limits: no work-centre capacity yet, BoM component quantities are not UoM-converted, lead times are calendar days.

**Phase 2** - the same button also shows:
- **True margin %** per line and per order, using the cheaper of make cost (BoM materials x `Expected Scrap %` on the product + operation time x work-centre hourly cost) and buy cost (vendor price). Discounts are included. Warns below `fulfilment_copilot.min_margin` (system parameter, default 10).
- **Make or Buy** advice per line (cheaper option and the per-unit difference).
- **Priority score** (0-99) = customer tier (set on the partner: 0/10/20/35) + margin (capped 50) + urgency (up to 14 for a near delivery date). When orders compete for scarce stock, they are ranked by it. This is advice only: reservations are not changed.

**Phase 3** - **Sales > Order Risk** lists confirmed orders that still have goods to deliver, scored 0-100: overdue days (5 each, max 40) + share of units not reserved (max 30) + incoming supply arriving after the delivery date or missing (30). Levels: low < 20, medium, high >= 45, critical >= 70. A daily cron and the **Refresh** button above the list refresh it; when an order turns high or critical, the salesperson gets a to-do activity on the order. Filters: High and Critical, My Orders; grouping by level or customer; bar graph.

Limit: Refresh scans all confirmed orders, which is fine for small and medium databases; rely on the cron only for very large ones. risk score and alerts dashboard for confirmed orders.

Tests: `fulfilment_copilot/tests/test_utils.py` (pure Python, also runs under Odoo's test runner).
