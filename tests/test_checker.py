import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from finance_agent.checker import check_event, check_line_items


def test_sub26_breaks_rule():
    items = [
        {"item": "", "vendor": "Example Supply Shop", "cost": "20", "amount": "20"}
    ]
    errors = check_line_items(items)

    assert len(errors) == 1
    assert "no item description" in errors[0]


def test_sub26_follows_rule():
    items = [
        {"item": "Dry-erase markers", "vendor": "Example Supply Shop", "cost": "20", "amount": "20"}
    ]
    errors = check_line_items(items)

    assert errors == []


def test_sub28_missing_amount():
    items = [
        {"item": "Poster printing", "vendor": "Example Print Shop", "cost": "40", "amount": ""}
    ]
    errors = check_line_items(items)

    assert any("missing Amount Requesting" in error for error in errors)


def test_sub28_missing_vendor():
    items = [
        {"item": "Club banners", "vendor": "", "cost": "60", "amount": "60"}
    ]
    errors = check_line_items(items)

    assert any("missing Vendor Name" in error for error in errors)


def test_sub28_follows_rule():
    items = [
        {"item": "Poster printing", "vendor": "Example Print Shop", "cost": "40", "amount": "40"}
    ]
    errors = check_line_items(items)

    assert errors == []


def test_evt01_follows_rule():
    proposal = {
        "location": "on-campus",
        "attendees": 30,
        "items": [
            {"item": "Catering", "vendor": "Example Catering", "section": "Food", "cost": "600", "amount": "600"}
        ],
    }
    errors = check_event(proposal)

    assert errors == []


def test_evt01_breaks_rule():
    proposal = {
        "location": "on-campus",
        "attendees": 30,
        "items": [
            {"item": "Catering", "vendor": "Example Catering", "section": "Food", "cost": "601", "amount": "601"}
        ],
    }
    errors = check_event(proposal)

    assert errors == [
        "#EVT 01:\nFood request of $601 exceeds the $600 limit for 30 attendees at $20 each by $1. "
        "Reduce the food request to $600 or less.\n"
    ]


def test_evt05_follows_rule():
    proposal = {
        "location": "online",
        "attendees": 30,
        "items": [
            {"item": "Virtual presentation", "vendor": "Example Presentation Services", "section": "Non-Food", "cost": "500", "amount": "500"}
        ],
    }
    errors = check_event(proposal)

    assert errors == []


def test_evt05_breaks_rule():
    proposal = {
        "location": "online",
        "attendees": 30,
        "items": [
            {"item": "Virtual presentation", "vendor": "Example Presentation Services", "section": "Non-Food", "cost": "501", "amount": "501"}
        ],
    }
    errors = check_event(proposal)

    assert errors == [
        "#EVT 05:\nThe online event request of $501 exceeds the $500 limit by $1. "
        "Reduce the total request to $500 or less.\n"
    ]


def test_evt07_follows_rule():
    proposal = {
        "location": "off-campus",
        "attendees": 30,
        "items": [
            {"item": "Venue rental", "vendor": "Example Venue Services", "section": "Non-Food", "cost": "500", "amount": "500"}
        ],
    }
    errors = check_event(proposal)

    assert errors == []


def test_evt07_breaks_rule():
    proposal = {
        "location": "off-campus",
        "attendees": 30,
        "items": [
            {"item": "Venue rental", "vendor": "Example Venue Services", "section": "Non-Food", "cost": "501", "amount": "501"}
        ],
    }
    errors = check_event(proposal)

    assert errors == [
        "#EVT 07:\nThe off-campus event request of $501 exceeds the $500 per-event limit by $1. "
        "Reduce the event's total request to $500 or less.\n"
    ]


def test_event_includes_line_item_errors():
    proposal = {
        "location": "on-campus",
        "attendees": 30,
        "items": [
            {"item": "Pizza", "vendor": "", "section": "Food", "cost": "180", "amount": "180"}
        ],
    }
    errors = check_event(proposal)

    assert len(errors) == 1
    assert "missing Vendor Name" in errors[0]