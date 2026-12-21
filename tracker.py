from datetime import date, timedelta


def _to_date(s):
    year, month, day = map(int, s.split("-"))
    return date(year, month, day)


# Level 1: Days done
def days_done(checkins, resolution):
    days = set()
    for day, res in checkins:
        if res == resolution:
            days.add(day)
    return len(days)


# Level 2: Daily streaks
def daily_streaks(checkins, resolution, today):
    days = {_to_date(day) for day, res in checkins if res == resolution}
    if not days:
        return (0, 0)

    today_d = _to_date(today)
    start = min(days)
    end = today_d if today_d in days else today_d - timedelta(days=1)

    longest = 0
    current = 0
    d = start
    while d <= end:
        if d in days:
            current += 1
            if current > longest:
                longest = current
        else:
            current = 0
        d += timedelta(days=1)

    return (longest, current)


# Level 3: Streak freezes
def freeze_streaks(checkins, resolution, today):
    pass


# Level 4: Weekly goals
def weekly_streaks(checkins, resolution, per_week, today):
    pass


# Level 5: The messy log
def clean_log(lines, goals, today):
    pass


def report(lines, goals, today):
    pass
