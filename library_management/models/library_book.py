from odoo import api, fields, models


class LibraryBook(models.Model):
    _name = "library.book"
    _description = "Library Book"
    _order = "name"

    name = fields.Char(string="Title", required=True)
    isbn = fields.Char(string="ISBN")
    author_ids = fields.Many2many("res.partner", string="Authors")
    date_published = fields.Date(string="Published On")
    pages = fields.Integer()
    state = fields.Selection(
        [("available", "Available"), ("borrowed", "Borrowed"), ("lost", "Lost")],
        default="available",
        required=True,
    )
    active = fields.Boolean(default=True)
    display_info = fields.Char(compute="_compute_display_info")

    _sql_constraints = [
        ("isbn_unique", "UNIQUE(isbn)", "A book with this ISBN already exists."),
    ]

    @api.depends("name", "pages")
    def _compute_display_info(self):
        for book in self:
            book.display_info = f"{book.name} ({book.pages or 0} pages)"
