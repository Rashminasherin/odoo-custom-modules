{
    "name": "Fulfilment Copilot",
    "version": "18.0.1.0.0",
    "summary": "Realistic promise dates on quotations from stock, purchases and manufacturing",
    "description": "Checks every quotation line against free stock, incoming purchase receipts "
                   "and BoM components, proposes a promise date and shows competing orders.",
    "category": "Sales/Sales",
    "author": "Rashminasherin",
    "license": "LGPL-3",
    "depends": ["sale_stock", "purchase", "mrp"],
    "data": ["views/sale_order_views.xml"],
    "installable": True,
}
