from f1_championship_analyzer.standings import add_points, count_wins


def test_add_points():
    rows = [
        {"driver_id": "A", "points": "25"},
        {"driver_id": "A", "points": "8"},
    ]
    assert add_points(rows) == {"A": 33.0}


def test_sprint_is_not_a_win():
    rows = [
        {"driver_id": "A", "session": "sprint", "position": "1"},
    ]
    assert count_wins(rows) == {}
