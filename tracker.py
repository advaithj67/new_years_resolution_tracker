from datetime import date, timedelta


def _to_date(s):
    year, month, day = map(int, s.split("-"))
    return date(year, month, day)


def _parse_clean_date(raw_date, today_d):
    parts = raw_date.split("-")
    if len(parts) == 3:
        y_str, m_str, d_str = parts
        if len(y_str) != 4 or not (y_str.isdigit() and m_str.isdigit() and d_str.isdigit()):
            return None
        year, month, day = int(y_str), int(m_str), int(d_str)
    else:
        slash_parts = raw_date.split("/")
        if len(slash_parts) != 3:
            return None
        m_str, d_str, y_str = slash_parts
        if len(y_str) != 4 or not (y_str.isdigit() and m_str.isdigit() and d_str.isdigit()):
            return None
        year, month, day = int(y_str), int(m_str), int(d_str)

    try:
        parsed = date(year, month, day)
    except ValueError:
        return None

    if parsed > today_d:
        return None

    return parsed.isoformat()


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
    days = {_to_date(day) for day, res in checkins if res == resolution}
    if not days:
        return (0, 0)

    today_d = _to_date(today)
    start = min(days)
    end = today_d if today_d in days else today_d - timedelta(days=1)

    used_freeze_in = set()
    longest = 0
    current = 0
    d = start

    while d <= end:
        if d in days:
            current += 1
            if current > longest:
                longest = current
        else:
            month_key = (d.year, d.month)
            if month_key not in used_freeze_in:
                used_freeze_in.add(month_key)
            else:
                current = 0
        d += timedelta(days=1)

    return (longest, current)


# Level 4: Weekly goals
def weekly_streaks(checkins, resolution, per_week, today):
    days = {_to_date(day) for day, res in checkins if res == resolution}
    if not days:
        return (0, 0)

    today_d = _to_date(today)
    start_monday = min(days) - timedelta(days=min(days).weekday())
    today_monday = today_d - timedelta(days=today_d.weekday())

    counts_by_week = {}
    for d in days:
        wk = d - timedelta(days=d.weekday())
        counts_by_week[wk] = counts_by_week.get(wk, 0) + 1

    longest = 0
    current = 0
    wk = start_monday
    while wk <= today_monday:
        done_in_week = counts_by_week.get(wk, 0)
        if done_in_week >= per_week:
            current += 1
            if current > longest:
                longest = current
        elif wk != today_monday:
            current = 0
        wk += timedelta(days=7)

    return (longest, current)


# Level 5: The messy log
def clean_log(lines, goals, today):
    today_d = _to_date(today)
    checkins = []
    bad_lines = []

    for line_num, raw_line in enumerate(lines, start=1):
        stripped = raw_line.strip()
        if not stripped:
            bad_lines.append(line_num)
            continue

        parts = stripped.split(",")
        if len(parts) != 2:
            bad_lines.append(line_num)
            continue

        left = parts[0].strip().lower()
        right = parts[1].strip().lower()

        if not left or not right:
            bad_lines.append(line_num)
            continue

        if left == "undo":
            if right not in goals:
                bad_lines.append(line_num)
                continue
            removed = False
            for idx in range(len(checkins) - 1, -1, -1):
                if checkins[idx][1] == right:
                    checkins.pop(idx)
                    removed = True
                    break
            if not removed:
                bad_lines.append(line_num)
            continue

        if right not in goals:
            bad_lines.append(line_num)
            continue

        iso_day = _parse_clean_date(left, today_d)
        if iso_day is None:
            bad_lines.append(line_num)
            continue

        checkins.append((iso_day, right))

    return (checkins, bad_lines)


def report(lines, goals, today):
    checkins, _ = clean_log(lines, goals, today)
    rows = []

    for res, goal in goals.items():
        done = days_done(checkins, res)
        if goal == "daily":
            longest, current = freeze_streaks(checkins, res, today)
            unit = "days"
        else:
            longest, current = weekly_streaks(checkins, res, goal, today)
            unit = "weeks"
        rows.append((res, done, longest, current, unit))

    rows.sort(key=lambda row: (-row[1], row[0]))
    return rows
