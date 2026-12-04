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


def format_dollars(number):
    # Shows 601.0 as 601, 1001.0 as 1,001 and 600.5 as 600.50
    if number == int(number):
        return f"{int(number):,}"
    return f"{number:,.2f}"


def check_event(proposal):
    location, attendees, items = [proposal["location"], proposal["attendees"], proposal["items"]]
    list_errors = check_line_items(items)
    food_total = 0
    event_total = 0

    for line_item in items:
        section, amount = [line_item["section"], line_item["amount"]]

        # A blank amount has nothing to add
        if amount != "":
            event_total += float(amount)
            if section == "Food":
                food_total += float(amount)

    # Round to cents so adding decimals can't leave a tiny leftover
    food_total = round(food_total, 2)
    event_total = round(event_total, 2)

    # EVT 01
    food_limit = attendees * 20
    if food_total > food_limit:
        list_errors.append(f"Food request of ${format_dollars(food_total)} exceeds the ${format_dollars(food_limit)} limit for {attendees} attendees at $20 each by ${format_dollars(food_total - food_limit)}. Reduce the food request to ${format_dollars(food_limit)} or less.")

    # EVT 05
    if location == "online" and event_total > 500:
        list_errors.append(f"The online event request of ${format_dollars(event_total)} exceeds the $500 limit by ${format_dollars(event_total - 500)}. Reduce the total request to $500 or less.")

    # EVT 07
    if location == "off-campus" and event_total > 500:
        list_errors.append(f"The off-campus event request of ${format_dollars(event_total)} exceeds the $500 per-event limit by ${format_dollars(event_total - 500)}. Reduce the event's total request to $500 or less.")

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