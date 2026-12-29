"""Read every saved page and store its details in notices.db."""
import re
import sqlite3
from datetime import datetime
from pathlib import Path

from bs4 import BeautifulSoup

BASE = "https://dec.ny.gov/news/environmental-notice-bulletin/"


def get_lines(html):
    """Return the page's main text as a list of tidy lines."""
    main = BeautifulSoup(html, "html.parser").find("main")
    return [" ".join(text.split()) for text in main.stripped_strings]


def value_after(lines, label):
    """Return the line that follows a label, or None if it isn't there."""
    if label in lines[:-1]:
        return lines[lines.index(label) + 1]
    return None


def find_county(lines):
    """Permit notices label the location; other notices start with the county."""
    location = value_after(lines, "Project is Located:")
    if location:
        lines = [location.split(",")[-1].strip()]
    for line in lines:
        match = re.fullmatch(r"(.+) County", line, re.IGNORECASE)
        if match:
            return match.group(1).title()
    return None


def find_deadline(lines):
    """Return the comment deadline as YYYY-MM-DD, or None if there isn't one."""
    match = re.search(r"no later than ([A-Z][a-z]{2} \d{1,2}, \d{4})", " ".join(lines))
    if match:
        return datetime.strptime(match.group(1), "%b %d, %Y").date().isoformat()
    return None


def read_notice(path):
    lines = get_lines(path.read_text(encoding="utf-8"))
    published, kind, _ = path.stem.split("__", 2)
    return {
        "url": BASE + path.stem.replace("__", "/"),
        "name": value_after(lines, value_after(lines, "ENB Publish Date:")),
        "kind": kind,
        "published": published,
        "county": find_county(lines),
        "deadline": find_deadline(lines),
    }


def main():
    db = sqlite3.connect("notices.db")
    db.execute(
        """CREATE TABLE IF NOT EXISTS notices (
            url TEXT PRIMARY KEY,
            name TEXT, kind TEXT, published TEXT, county TEXT, deadline TEXT
        )"""
    )

    for path in sorted(Path("pages").glob("*.html")):
        notice = read_notice(path)
        db.execute(
            """INSERT OR REPLACE INTO notices
            VALUES (:url, :name, :kind, :published, :county, :deadline)""",
            notice,
        )
        print(notice["name"], "|", notice["county"], "|", notice["deadline"])
        if notice["kind"] == "completed-application" and not notice["deadline"]:
            print("  CHECK THIS ONE: permit notice with no deadline found")

    db.commit()
    count = db.execute("SELECT COUNT(*) FROM notices").fetchone()[0]
    print("Notices in database:", count)
    db.close()


if __name__ == "__main__":
    main()
