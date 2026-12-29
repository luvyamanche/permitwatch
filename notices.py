from datetime import date

notices = [
    {"name": "Lake Mohegan", "county": "Westchester", "deadline": date(2026, 12, 4)},
    {"name": "Slate Hill Mine", "county": "Orange", "deadline": date(2026, 9, 4)},
    {"name": "Tonawanda Engine Plant", "county": "Erie", "deadline": date(2026, 9, 18)},
    {"name": "SEQR Rule Changes", "county": "Statewide", "deadline": date(2027, 1, 11)},
]

for notice in notices:
    days_left = (notice["deadline"] - date.today()).days
    if days_left >= 0:
        print(notice["name"], "- open,", days_left, "days left")