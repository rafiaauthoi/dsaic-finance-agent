from decimal import Decimal


def check_line_items(items):
    accumulator = 0
    list_errors = []
    for line_item in items:
        item, vendor, cost, amount = [line_item["item"], line_item["vendor"], line_item["cost"], line_item["amount"]]
        accumulator += 1

        # SUB 26
        if item == "" and amount != "":
            list_errors.append(f"#SUB 26:\nLine {accumulator} requests ${amount} but has no item description. Fill in Item Requesting to explain what this amount is for, or remove the request.\n")
        
        #SUB 28
        elif item != "":
            if vendor == "" and amount == "":
                list_errors.append(f"#SUB 28:\nLine {accumulator} item '{item}' is missing Vendor Name. Enter the vendor name for this item.\n"
                                   f"Line {accumulator} item '{item}' is missing Amount Requesting. Enter the amount you want WSAAC to fund.\n")
            elif vendor == "" and amount != "":
                list_errors.append(f"#SUB 28:\nLine {accumulator} item '{item}' is missing Vendor Name. Enter the vendor name for this item.\n")
            elif amount == "" and vendor != "":
                list_errors.append(f"#SUB 28:\nLine {accumulator} item '{item}' is missing Amount Requesting. Enter the amount you want WSAAC to fund.\n")
        
    return list_errors


FOOD_LIMIT_PER_ATTENDEE = 20
ONLINE_EVENT_LIMIT = 500
OFF_CAMPUS_EVENT_LIMIT = 500


def total_amount(items):
    # Decimal keeps cents exact; blank amounts are already reported by check_line_items
    return sum((Decimal(line["amount"]) for line in items if line["amount"] != ""), Decimal(0))


def format_dollars(value):
    # $1,001 for whole dollars, $600.50 when there are cents
    if value == int(value):
        return f"${value:,.0f}"
    return f"${value:,.2f}"


def check_event(proposal):
    location, attendees, items = [proposal["location"], proposal["attendees"], proposal["items"]]
    list_errors = check_line_items(items)

    food_total = total_amount([line for line in items if line["section"] == "Food"])
    event_total = total_amount(items)

    # EVT 01
    food_limit = attendees * FOOD_LIMIT_PER_ATTENDEE
    if food_total > food_limit:
        list_errors.append(f"#EVT 01:\nFood request of {format_dollars(food_total)} exceeds the {format_dollars(food_limit)} limit "
                           f"for {attendees} attendees at {format_dollars(FOOD_LIMIT_PER_ATTENDEE)} each by {format_dollars(food_total - food_limit)}. "
                           f"Reduce the food request to {format_dollars(food_limit)} or less.\n")

    # EVT 05
    if location == "online" and event_total > ONLINE_EVENT_LIMIT:
        list_errors.append(f"#EVT 05:\nThe online event request of {format_dollars(event_total)} exceeds the {format_dollars(ONLINE_EVENT_LIMIT)} limit "
                           f"by {format_dollars(event_total - ONLINE_EVENT_LIMIT)}. "
                           f"Reduce the total request to {format_dollars(ONLINE_EVENT_LIMIT)} or less.\n")

    # EVT 07
    if location == "off-campus" and event_total > OFF_CAMPUS_EVENT_LIMIT:
        list_errors.append(f"#EVT 07:\nThe off-campus event request of {format_dollars(event_total)} exceeds the {format_dollars(OFF_CAMPUS_EVENT_LIMIT)} per-event limit "
                           f"by {format_dollars(event_total - OFF_CAMPUS_EVENT_LIMIT)}. "
                           f"Reduce the event's total request to {format_dollars(OFF_CAMPUS_EVENT_LIMIT)} or less.\n")

    return list_errors


if __name__ == "__main__":
    test_items = [
        # SUB-26: Breaks the rule
        {"item": "", "vendor": "Example Supply Shop", "cost": "20", "amount": "20"},

        # SUB-26: Follows the rule
        {"item": "Dry-erase markers", "vendor": "Example Supply Shop", "cost": "20", "amount": "20"},

        # SUB-28: Breaks the rule (missing amount)
        {"item": "Poster printing", "vendor": "Example Print Shop", "cost": "40", "amount": ""},

        # SUB-28: Follows the rule
        {"item": "Poster printing", "vendor": "Example Print Shop", "cost": "40", "amount": "40"},

        # Additional SUB-28 test: missing vendor
        {"item": "Club banners", "vendor": "", "cost": "60", "amount": "60"},
    ]
    
    errors = check_line_items(test_items)
    for error in errors:
        print(error)