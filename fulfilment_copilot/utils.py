"""Pure helpers (no Odoo imports) so they can be unit-tested anywhere."""


def pick_incoming_date(needed, incoming):
    """Date on which cumulative incoming supply first covers `needed`.

    incoming: iterable of (date, qty). Returns None if supply never covers it.
    """
    covered = 0.0
    for date, qty in sorted(incoming, key=lambda x: x[0]):
        covered += qty
        if covered >= needed:
            return date
    return None
