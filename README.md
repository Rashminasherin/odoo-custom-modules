# Odoo Custom Modules

A collection of custom Odoo addons built to practice and showcase Odoo module development
(models, views, security, business logic). Targets **Odoo 18.0** (Community).

## Modules

| Module | Description |
|---|---|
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
