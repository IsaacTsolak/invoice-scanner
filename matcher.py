import csv
import difflib
import os

MAP_FILE = "product_map.csv"


def load_map():
    if not os.path.exists(MAP_FILE):
        return {}
    with open(MAP_FILE, newline="") as f:
        return {row["item_code"]: row["product"] for row in csv.DictReader(f)}


def save_mapping(code, product):
    new_file = not os.path.exists(MAP_FILE)
    with open(MAP_FILE, "a", newline="") as f:
        writer = csv.writer(f)
        if new_file:
            writer.writerow(["item_code", "product"])
        writer.writerow([code, product])


def match_item(item, product_names, mapping):
    code = item["item_code"]

    if code in mapping and mapping[code] in product_names:
        return mapping[code]

    lower_to_name = {n.lower(): n for n in product_names}
    close = difflib.get_close_matches(item["description"].lower(), list(lower_to_name), n=3, cutoff=0.3)
    suggestions = [lower_to_name[c] for c in close]

    print(f"\nNew item: {item['description']} (code {code})")
    for i, s in enumerate(suggestions, 1):
        print(f"  {i}. {s}")

    choice = input("Pick a number, type the exact sheet name, or press Enter to skip: ").strip()

    if choice == "":
        return None
    if choice.isdigit() and 1 <= int(choice) <= len(suggestions):
        name = suggestions[int(choice) - 1]
    elif choice.lower() in lower_to_name:
        name = lower_to_name[choice.lower()]
    else:
        print("That's not a product in the sheet, so it'll be flagged for review.")
        return None

    save_mapping(code, name)
    mapping[code] = name
    return name