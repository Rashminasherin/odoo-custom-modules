# Odoo Custom Modules

A collection of custom Odoo addons built to practice and showcase Odoo module development
(models, views, security, business logic). Targets **Odoo 19.0** (Community).

## Modules

| Module | Description |
|---|---|
| `fulfilment_copilot` | Sales + Inventory + Manufacturing: realistic promise dates on quotations (phase 1 of 3, see below). |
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

Answers "when can we really deliver this?" while the salesperson is still writing the quote.

**Phase 1 (this version)** - on a quotation click **Check Promise Date**. For each line it looks at:
1. free stock in the order's warehouse -> ready now;
2. otherwise incoming purchase receipts (after orders already waiting for the same stock, FIFO) -> receipt date + 1 day;
3. otherwise manufacturing: BoM `produce_delay` + manufacturing lead + the longest vendor lead time of any short component;
4. otherwise the product's vendor lead time + purchase security lead.

The order gets the latest line date, plus a list of other orders waiting on the same stock. **Apply as Delivery Date** copies it to the delivery date.

Known limits: no work-centre capacity yet, BoM component quantities are not UoM-converted, lead times are calendar days.

**Planned:** phase 2 - margin from BoM cost/scrap, make-or-buy, scarce-stock allocation by margin and customer tier. Phase 3 - risk score and alerts dashboard for confirmed orders.

Tests: `fulfilment_copilot/tests/test_utils.py` (pure Python, also runs under Odoo's test runner).
