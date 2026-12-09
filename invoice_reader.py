import json
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel

load_dotenv()
client = genai.Client()

MODEL = "gemini-3.5-flash-lite"


class InvoiceItem(BaseModel):
    item_code: str
    description: str
    qty: float
    price: float


class Invoice(BaseModel):
    invoice_number: str
    invoice_date: str
    items: list[InvoiceItem]


PROMPT = """Read this distributor invoice.
- invoice_number: the invoice number. If it's cut off or unreadable, use "UNKNOWN" instead of guessing.
- invoice_date: in YYYY-MM-DD format
- items: every product line, with the item code, description, quantity, and per-bottle price.
Only include product lines, not subtotals or totals."""

MIME_TYPES = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png",
              ".heic": "image/heic", ".webp": "image/webp"}


def read_invoice_photo(path):
    ext = "." + path.lower().rsplit(".", 1)[-1]
    with open(path, "rb") as f:
        image_bytes = f.read()

    response = client.models.generate_content(
        model=MODEL,
        contents=[types.Part.from_bytes(data=image_bytes, mime_type=MIME_TYPES[ext]), PROMPT],
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=Invoice,
        ),
    )
    return json.loads(response.text)


if __name__ == "__main__":
    data = read_invoice_photo(sys.argv[1])
    print(json.dumps(data, indent=2))