import sys
from sheet_utils import connect, load_products
from invoice_reader import read_invoice_photo
from matcher import load_map, match_item

OUTPUT_FILE = "sample_invoice.txt"

sheet, worksheet = connect()
product_names = [p["name"] for p in load_products(worksheet)]

data = read_invoice_photo(sys.argv[1])
invoice_number = data.get("invoice_number", "")
print(f"Read invoice {invoice_number} ({data.get('invoice_date')}) with {len(data['items'])} lines")

mapping = load_map()
lines = [f"# Invoice {invoice_number}, {data.get('invoice_date')}"]

for item in data["items"]:
    name = match_item(item, product_names, mapping)
    if name:
        lines.append(f"{name}, {item['qty']}")
    else:
        lines.append(f"{item['description']}, {item['qty']}")

with open(OUTPUT_FILE, "w") as f:
    f.write("\n".join(lines) + "\n")

print(f"\nWrote {OUTPUT_FILE}:")
print("\n".join(lines))
print("\nCheck it against the paper invoice, then run: python main.py")