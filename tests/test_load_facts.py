from load_facts import pick_checkin_time


def test_checkin_time_within_opening_hours():
    for _ in range(1000):
        t = pick_checkin_time()
        assert 5 <= t.hour <= 21, f"check-in hour outside opening hours: {t.hour}"
        