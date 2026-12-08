{
    "name": "Fulfilment Copilot",
    "version": "19.0.1.0.0",
    "summary": "Realistic promise dates on quotations from stock, purchases and manufacturing",
    "description": "Checks every quotation line against free stock, incoming purchase receipts "
                   "and BoM components, proposes a promise date, margin and priority, and flags "
                   "confirmed orders at risk of late delivery.",
    "category": "Sales/Sales",
    "author": "Rashminasherin",
    "license": "LGPL-3",
    "depends": ["sale_stock", "purchase", "mrp"],
    "data": [
        "security/ir.model.access.csv",
        "data/cron.xml",
        "views/sale_order_views.xml",
        "views/order_risk_views.xml",
    ],
    "installable": True,
}
