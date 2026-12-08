from collections import Counter


def add_points(rows):
    """Return the total points of each driver."""
    totals = {}
    for row in rows:
        driver = row["driver_id"]
        totals[driver] = totals.get(driver, 0) + float(row["points"])
    return totals


def count_wins(rows):
    """Return the number of race wins of each driver."""
    wins = {}
    for row in rows:
        driver = row["driver_id"]
        if row["session"] == "race" and row["position"] == "1":
            wins[driver] = wins.get(driver, 0) + 1
    return wins


def sort_drivers(totals, finishes):
    """Return driver ids, best first."""

    def score(driver):
        return (totals[driver], [finishes[driver][p] for p in range(1, 31)])

    return sorted(totals, key=score, reverse=True)


def count_finishes(rows):
    """Return how often each driver finished in each race position."""
    finishes = {}
    for row in rows:
        driver = row["driver_id"]
        if driver not in finishes:
            finishes[driver] = Counter()
        if row["session"] == "race" and row["is_classified"] == "true":
            finishes[driver][int(row["position"])] += 1
    return finishes


def count_podiums(finishes, driver):
    """Return how many times a driver finished in the top three."""
    return finishes[driver][1] + finishes[driver][2] + finishes[driver][3]
