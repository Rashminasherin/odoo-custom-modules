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


TIER_WEIGHT = {"standard": 0, "silver": 10, "gold": 20, "strategic": 35}


def margin_pct(net_total, cost_total):
    return (net_total - cost_total) / net_total * 100 if net_total else 0.0


def priority_score(tier, margin, days_to_deadline=None):
    """0-99: tier (0-35) + margin capped at 0-50 + urgency (0-14, closer deadline = higher)."""
    urgency = 0 if days_to_deadline is None else min(max(14 - days_to_deadline, 0), 14)
    return TIER_WEIGHT.get(tier, 0) + min(max(margin, 0), 50) + urgency


def risk_score(overdue_days, unreserved_ratio, supply_late):
    """0-100: overdue (5/day, max 40) + unreserved share of the order (max 30) + supply arrives after the deadline (30)."""
    return min(overdue_days * 5, 40) + 30 * min(max(unreserved_ratio, 0), 1) + (30 if supply_late else 0)


def risk_level(score):
    return "critical" if score >= 70 else "high" if score >= 45 else "medium" if score >= 20 else "low"
