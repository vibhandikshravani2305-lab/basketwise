"""Receipt OCR & text extraction module for BasketWise AI.

Honestly detects whether the local Tesseract binary is installed.
- For JPG/PNG uploads: uses pytesseract when Tesseract is available.
- For PDF uploads: extracts embedded text using pypdf.
- When Tesseract isn't available or a demo receipt is requested, clearly
  reports the mode as 'demo_ocr' so users are never misled about live OCR.
"""

from __future__ import annotations

import io
import re
import shutil
from typing import Any

from PIL import Image
from pypdf import PdfReader

CATEGORY_KEYWORDS = {
    "Dairy & Eggs": ["milk", "amul", "curd", "dahi", "butter", "cheese", "paneer", "ghee", "egg", "yogurt"],
    "Cooking Oils & Ghee": ["oil", "sunflower", "fortune", "saffola", "mustard", "groundnut", "ghee", "refined"],
    "Staples & Grains": ["atta", "flour", "rice", "basmati", "dal", "toor", "moong", "chana", "poha", "suji", "rava", "wheat", "sugar"],
    "Fresh Produce": ["onion", "tomato", "potato", "apple", "banana", "spinach", "coriander", "garlic", "ginger", "mango", "lemon", "veg"],
    "Packaged & Beverages": ["tea", "coffee", "salt", "biscuit", "noodle", "maggi", "sauce", "jam", "juice", "bru", "tata tea"],
    "Spices & Condiments": ["turmeric", "haldi", "chilli", "masala", "cumin", "jeera", "pepper", "coriander powder"],
    "Snacks & Household": ["soap", "detergent", "surf", "chips", "namkeen", "toothpaste", "shampoo", "cleaner"],
}

IGNORE_LINE_TOKENS = (
    "subtotal", "sub total", "total", "grand total", "gst", "cgst", "sgst",
    "tax", "discount", "round off", "net amt", "net payable", "cash", "upi",
    "card", "thank you", "invoice", "bill no", "date", "tel:", "phone", "gstin",
    "qty", "rate", "amount", "item name", "description", "mrp", "savings",
)


def is_tesseract_available() -> bool:
    """Return True only if the system tesseract executable is present."""
    return shutil.which("tesseract") is not None


def guess_category(product_name: str) -> str:
    """Infer a grocery category using lightweight keyword matching."""
    low = product_name.lower()
    # Check ghee before dairy so 'Pure Ghee' maps cleanly to Cooking Oils & Ghee
    if "ghee" in low:
        return "Cooking Oils & Ghee"
    for cat, keywords in CATEGORY_KEYWORDS.items():
        if any(k in low for k in keywords):
            return cat
    return "Packaged & Beverages"


def parse_receipt_text(raw_text: str) -> list[dict[str, Any]]:
    """Parse common Indian grocery receipt lines into structured items.

    Supports formats such as:
      - "Aashirvaad Atta 5kg   2 x 278.00   556.00"
      - "Tata Sampann Toor Dal 1kg  1  198.00  198.00"
      - "Amul Taaza Milk 1L  60.00"
    """
    items: list[dict[str, Any]] = []
    if not raw_text:
        return items

    pattern_qty_rate_total = re.compile(
        r"^(?P<name>[A-Za-z][A-Za-z0-9\s\-\.\(\)\/]{2,45}?)\s+"
        r"(?P<qty>\d+(?:\.\d+)?)\s*[xX\*]?\s+"
        r"(?:₹|Rs\.?|INR)?\s*(?P<rate>\d+(?:\.\d{1,2})?)\s+"
        r"(?:₹|Rs\.?|INR)?\s*(?P<total>\d+(?:\.\d{1,2})?)\s*$"
    )
    pattern_name_price = re.compile(
        r"^(?P<name>[A-Za-z][A-Za-z0-9\s\-\.\(\)\/]{2,48}?)\s+"
        r"(?:₹|Rs\.?|INR)?\s*(?P<total>\d+\.\d{2})\s*$"
    )

    for raw_line in raw_text.splitlines():
        line = re.sub(r"\s+", " ", raw_line).strip()
        if len(line) < 5:
            continue
        low = line.lower()
        if any(tok in low for tok in IGNORE_LINE_TOKENS):
            continue

        m1 = pattern_qty_rate_total.match(line)
        if m1:
            name = m1.group("name").strip(" -:")
            qty = float(m1.group("qty"))
            rate = float(m1.group("rate"))
            total = float(m1.group("total"))
            if qty <= 0 or qty > 50 or rate <= 0:
                continue
            items.append(
                {
                    "product_name": name,
                    "category": guess_category(name),
                    "quantity": qty,
                    "unit_price": round(rate, 2),
                    "total_price": round(total, 2),
                }
            )
            continue

        m2 = pattern_name_price.match(line)
        if m2:
            name = m2.group("name").strip(" -:")
            total = float(m2.group("total"))
            if total <= 0 or total > 15000:
                continue
            items.append(
                {
                    "product_name": name,
                    "category": guess_category(name),
                    "quantity": 1.0,
                    "unit_price": round(total, 2),
                    "total_price": round(total, 2),
                }
            )

    return items


def extract_receipt_data(file_bytes: bytes, filename: str) -> dict[str, Any]:
    """Extract text and structured line items from JPG, PNG, or PDF receipt bytes.

    Returns a dict with:
      - mode: 'live_pdf' | 'live_tesseract' | 'tesseract_unavailable' | 'error'
      - raw_text: str
      - items: list[dict]
      - message: str (honest user-facing explanation)
    """
    ext = filename.lower().rsplit(".", 1)[-1] if "." in filename else ""

    if ext == "pdf":
        try:
            reader = PdfReader(io.BytesIO(file_bytes))
            text = "\n".join((page.extract_text() or "") for page in reader.pages).strip()
            items = parse_receipt_text(text)
            if not text:
                return {
                    "mode": "empty_pdf",
                    "raw_text": "",
                    "items": [],
                    "message": (
                        "This PDF appears to be a scanned image with no selectable text layer. "
                        "Use a JPG/PNG screenshot with Tesseract OCR or load the demo receipt sample to test the workflow."
                    ),
                }
            return {
                "mode": "live_pdf",
                "raw_text": text,
                "items": items,
                "message": f"Extracted {len(items)} structured line items directly from embedded PDF text.",
            }
        except Exception as exc:
            return {
                "mode": "error",
                "raw_text": "",
                "items": [],
                "message": f"Could not read PDF file: {exc}",
            }

    if ext in {"jpg", "jpeg", "png", "webp"}:
        if not is_tesseract_available():
            return {
                "mode": "tesseract_unavailable",
                "raw_text": "",
                "items": [],
                "message": (
                    "Tesseract OCR engine is not installed in this environment. "
                    "We never fake live OCR results — install `tesseract-ocr` for live scanning, "
                    "or click 'Load Demo OCR Extraction' below to preview the full editable review flow."
                ),
            }
        try:
            import pytesseract

            img = Image.open(io.BytesIO(file_bytes)).convert("L")
            text = pytesseract.image_to_string(img)
            items = parse_receipt_text(text)
            return {
                "mode": "live_tesseract",
                "raw_text": text,
                "items": items,
                "message": (
                    f"Scanned with local Tesseract OCR and parsed {len(items)} items. "
                    "Please review and fix any OCR typos before saving."
                ),
            }
        except Exception as exc:
            return {
                "mode": "error",
                "raw_text": "",
                "items": [],
                "message": f"OCR processing failed: {exc}",
            }

    return {
        "mode": "error",
        "raw_text": "",
        "items": [],
        "message": "Unsupported file format. Please upload a JPG, PNG, or PDF receipt.",
    }


def get_demo_ocr_sample(variant: str = "dmart") -> dict[str, Any]:
    """Return a realistic Indian grocery receipt demo extraction payload."""
    if variant == "reliance":
        raw = (
            "RELIANCE SMART BAZAAR - BENGALURU\n"
            "Date: 2026-12-26 | Bill No: RSB-48291\n"
            "India Gate Classic Basmati Rice  1  592.00  592.00\n"
            "Fortune Sunlite Sunflower Oil    2  162.00  324.00\n"
            "Amul Taaza Toned Milk            6   60.00  360.00\n"
            "Fresh Tomatoes (Hybrid)          2   50.00  100.00\n"
            "Fresh Potatoes (Agra)            3   25.00   75.00\n"
            "Bru Instant Coffee               1  230.00  230.00\n"
            "TOTAL                           1681.00"
        )
        store = "Reliance Smart Bazaar"
        r_date = "2026-12-26"
    else:
        raw = (
            "DMART READY - MUMBAI\n"
            "Date: 2026-12-27 | Invoice: DMR-90412\n"
            "Aashirvaad Shudh Chakki Atta     2  282.00  564.00\n"
            "Tata Sampann Toor Dal            2  204.00  408.00\n"
            "Amul Pure Ghee                   1  362.00  362.00\n"
            "Fresh Onions (Nashik)            3   52.00  156.00\n"
            "Farm Fresh Brown Eggs            2  112.00  224.00\n"
            "Tata Tea Gold                    1  295.00  295.00\n"
            "MDH Deggi Mirch Masala           1   88.00   88.00\n"
            "TOTAL                           2097.00"
        )
        store = "DMart Ready"
        r_date = "2026-12-27"

    return {
        "mode": "demo_ocr",
        "store_name": store,
        "receipt_date": r_date,
        "raw_text": raw,
        "items": parse_receipt_text(raw),
        "message": (
            "Demo OCR Sample Loaded (Simulated Output — not scanned from an uploaded image). "
            "Edit any row below before saving to your SQLite basket."
        ),
    }
