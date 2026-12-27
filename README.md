# BasketWise AI

> **Know What Your Groceries Really Cost.**

BasketWise AI is a modern personal grocery inflation tracking platform built for Indian households. It transforms everyday supermarket and quick-commerce bills into structured SQLite price history, computes your exact personal grocery inflation rate using a fixed-base Laspeyres basket index, and compares it transparently with India’s CPI benchmark.

---

## Features

- **Landing Page** — Clean fintech-inspired startup introduction with tagline, CTA flow, key demo metrics, feature highlights, how-it-works walkthrough, and transparency note.
- **Dashboard** — Total grocery spending (₹), personal inflation percentage, average monthly expenditure, tracked products count, date-range filter, monthly spending chart, inflation trend overlay, biggest price increases, and category breakdown.
- **Upload Receipt Page** — Supports JPG, PNG, and PDF uploads with live preview, honest OCR extraction (`pypdf` for selectable PDFs + `pytesseract` when local Tesseract OCR is installed + clearly-labeled Demo OCR samples), editable review table, and instant SQLite save.
- **My Grocery Basket** — Complete product catalog with previous vs current price deltas, search & category filters, add/edit/delete CRUD workflows, and interactive product-wise price history chart.
- **Inflation Analytics** — Transparent fixed-base Laspeyres formula calculator with selectable base period, monthly trends, exact percentage-point product contribution reconciliation, category inflation breakdown, and clear distinction between Personal Inflation and illustrative India CPI demo data.
- **Insights & Recommendations** — Top risers, top inflation-driving category, deflating items, realistic swap savings in ₹/month and ₹/year, and monthly spending pattern takeaways.

---

## Inflation Methodology

BasketWise AI separates **price inflation** from buying more items by holding base-period quantities ($Q_0$) constant:

$$\text{Basket Index}_t = \frac{\sum P_{i,t} \times Q_{i,0}}{\sum P_{i,0} \times Q_{i,0}} \times 100$$

$$\text{Personal Inflation}_t = \text{Basket Index}_t - 100$$

Each product's exact percentage-point contribution sums identically to headline Personal Inflation:

$$\text{Contribution}_{i,t} = \frac{(P_{i,t} - P_{i,0}) \times Q_{i,0}}{\sum P_{j,0} \times Q_{j,0}} \times 100$$

---

## Tech Stack

- **Frontend / App Framework**: Streamlit
- **Backend & Analytics**: Python, Pandas, NumPy
- **Database**: SQLite (`data/basketwise.db`)
- **Visualizations**: Plotly
- **Receipt Scanning**: Pillow, PyPDF, PyTesseract (optional local `tesseract-ocr` binary)
- **Testing**: Pytest

---

## Quick Start

```bash
cd basketwise-ai
pip install -r requirements.txt
streamlit run app.py
```

### Optional: Enable Live Image OCR

To run real OCR on JPG/PNG receipt photos, install the Tesseract system binary:

```bash
# Ubuntu / Debian
sudo apt-get install -y tesseract-ocr

# macOS
brew install tesseract
```

When Tesseract is not installed, BasketWise AI clearly discloses it rather than simulating live OCR output.

---

## Running Tests

```bash
pytest -v
```

---

## Demo Data Disclaimer

- Pre-loaded household transactions (Jan 2026 – Dec 2026) across 18 realistic Indian grocery staples are **demo data** for presentation and evaluation.
- The India CPI headline and food index comparison series is **illustrative demo reference data**, not a live MoSPI API feed.
- Sample OCR bill loaders are explicitly labeled as **simulated demo outputs**.
