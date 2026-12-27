"""Upload Receipt Page with preview, OCR extraction, and editable review table."""

from __future__ import annotations

from datetime import date

import pandas as pd
import streamlit as st

from src.config import CATEGORIES
from src.database import get_receipts_df, save_receipt
from src.ocr import extract_receipt_data, get_demo_ocr_sample, is_tesseract_available
from src.styles import demo_banner, page_header


def render() -> None:
    """Render the receipt upload, OCR preview, and editable confirmation page."""
    page_header(
        "Upload Receipt",
        "Scan JPG, PNG, or PDF grocery bills, verify extracted items in an editable table, and save to your SQLite basket.",
        badge_text="Receipt Intelligence",
    )

    tesseract_ready = is_tesseract_available()
    if tesseract_ready:
        st.markdown(
            """<div class="bw-demo-banner">
                <span><strong>OCR Status:</strong> Local Tesseract OCR engine is detected and ready for JPG/PNG receipts. Embedded PDF text extraction via PyPDF is also active.</span>
                <span class="bw-pill bw-pill-mint">Tesseract Ready</span>
            </div>""",
            unsafe_allow_html=True,
        )
    else:
        demo_banner(
            "OCR Transparency: Local Tesseract binary is not installed on this server. "
            "PDF bills with selectable text are parsed live via PyPDF; for images you can "
            "load a clearly-labeled Demo OCR sample or enter items manually."
        )

    # Initialize session state for editable receipt review
    if "ocr_items" not in st.session_state:
        st.session_state.ocr_items = pd.DataFrame(
            columns=["product_name", "category", "quantity", "unit_price", "total_price"]
        )
    if "ocr_meta" not in st.session_state:
        st.session_state.ocr_meta = {
            "store_name": "DMart Ready",
            "receipt_date": date.today().isoformat(),
            "filename": "",
            "mode": "manual",
            "raw_text": "",
            "message": "",
        }

    up_col, preview_col = st.columns([1.1, 0.95], gap="large")

    with up_col:
        st.markdown('<div class="bw-card">', unsafe_allow_html=True)
        st.markdown("#### 1. Upload Bill or Load Sample")
        uploaded = st.file_uploader(
            "Upload grocery receipt (JPG, PNG, or PDF)",
            type=["jpg", "jpeg", "png", "pdf"],
            help="Supported formats: JPG, PNG, PDF",
        )

        sc1, sc2 = st.columns(2)
        with sc1:
            if st.button("Load Demo DMart Bill", type="secondary", width='stretch'):
                sample = get_demo_ocr_sample("dmart")
                st.session_state.ocr_items = pd.DataFrame(sample["items"])
                st.session_state.ocr_meta = {
                    "store_name": sample["store_name"],
                    "receipt_date": sample["receipt_date"],
                    "filename": "demo_dmart_receipt.png",
                    "mode": "demo_ocr",
                    "raw_text": sample["raw_text"],
                    "message": sample["message"],
                }
                st.rerun()
        with sc2:
            if st.button("Load Demo Reliance Bill", type="secondary", width='stretch'):
                sample = get_demo_ocr_sample("reliance")
                st.session_state.ocr_items = pd.DataFrame(sample["items"])
                st.session_state.ocr_meta = {
                    "store_name": sample["store_name"],
                    "receipt_date": sample["receipt_date"],
                    "filename": "demo_reliance_receipt.png",
                    "mode": "demo_ocr",
                    "raw_text": sample["raw_text"],
                    "message": sample["message"],
                }
                st.rerun()

        if uploaded is not None:
            if st.button("Run OCR Extraction", type="primary", width='stretch'):
                with st.spinner("Scanning receipt and parsing line items..."):
                    result = extract_receipt_data(uploaded.getvalue(), uploaded.name)
                st.session_state.ocr_meta = {
                    "store_name": st.session_state.ocr_meta.get("store_name", "Local Store"),
                    "receipt_date": date.today().isoformat(),
                    "filename": uploaded.name,
                    "mode": result["mode"],
                    "raw_text": result["raw_text"],
                    "message": result["message"],
                }
                if result["items"]:
                    st.session_state.ocr_items = pd.DataFrame(result["items"])
                elif result["mode"] in {"tesseract_unavailable", "empty_pdf"}:
                    st.warning(result["message"])
                elif result["mode"] == "error":
                    st.error(result["message"])
                else:
                    st.info("No structured grocery lines matched automatically. Please add items in the table below.")

        meta_msg = st.session_state.ocr_meta.get("message", "")
        if meta_msg:
            mode = st.session_state.ocr_meta.get("mode", "")
            if mode == "demo_ocr":
                st.info(meta_msg)
            elif mode in {"live_pdf", "live_tesseract"}:
                st.success(meta_msg)
            elif mode == "tesseract_unavailable":
                st.warning(meta_msg)
        st.markdown("</div>", unsafe_allow_html=True)

    with preview_col:
        st.markdown('<div class="bw-card">', unsafe_allow_html=True)
        st.markdown("#### Receipt Preview")
        if uploaded is not None:
            ext = uploaded.name.lower().rsplit(".", 1)[-1]
            if ext in {"jpg", "jpeg", "png"}:
                st.image(uploaded, caption=uploaded.name, width='stretch')
            else:
                st.markdown(
                    f"""<div style="background:#F6F3EC;border:1px solid #E5DFD3;border-radius:12px;padding:1.4rem;text-align:center;">
                        <div style="font-weight:700;color:#143D2B;font-size:1rem;">PDF Uploaded</div>
                        <div style="font-size:0.84rem;color:#55645D;margin-top:0.25rem;">{uploaded.name} ({len(uploaded.getvalue())/1024:.1f} KB)</div>
                    </div>""",
                    unsafe_allow_html=True,
                )
        elif st.session_state.ocr_meta.get("raw_text"):
            st.code(st.session_state.ocr_meta["raw_text"], language="text")
        else:
            st.markdown(
                """<div style="background:#FBF9F4;border:1px dashed #D8D0C2;border-radius:12px;padding:2.2rem 1rem;text-align:center;color:#7A8780;">
                    <div style="font-weight:700;color:#55645D;">No receipt selected yet</div>
                    <div style="font-size:0.83rem;margin-top:0.35rem;">Upload a JPG, PNG, or PDF bill on the left, or click a Demo Bill button to preview extracted OCR text.</div>
                </div>""",
                unsafe_allow_html=True,
            )
        st.markdown("</div>", unsafe_allow_html=True)

    # Editable extraction table
    st.markdown("<div style='height:1.2rem;'></div>", unsafe_allow_html=True)
    st.markdown('<div class="bw-card">', unsafe_allow_html=True)
    st.markdown("#### 2. Review & Edit Extracted Line Items")
    st.caption("Fix any product name, category, quantity, or price mistakes before saving. Saving immediately updates your Dashboard, Basket, and Inflation Analytics.")

    mc1, mc2 = st.columns(2)
    with mc1:
        store_name = st.text_input(
            "Store Name",
            value=st.session_state.ocr_meta.get("store_name", "DMart Ready"),
            key="ocr_store_input",
        )
    with mc2:
        try:
            default_dt = date.fromisoformat(st.session_state.ocr_meta.get("receipt_date", date.today().isoformat()))
        except ValueError:
            default_dt = date.today()
        receipt_date = st.date_input("Receipt Date", value=default_dt, key="ocr_date_input")

    base_df = st.session_state.ocr_items.copy()
    if base_df.empty:
        base_df = pd.DataFrame(
            [
                {
                    "product_name": "",
                    "category": "Staples & Grains",
                    "quantity": 1.0,
                    "unit_price": 0.0,
                    "total_price": 0.0,
                }
            ]
        )

    edited_df = st.data_editor(
        base_df,
        num_rows="dynamic",
        width='stretch',
        column_config={
            "product_name": st.column_config.TextColumn("Product Name", width="large", required=True),
            "category": st.column_config.SelectboxColumn("Category", options=CATEGORIES, default="Staples & Grains"),
            "quantity": st.column_config.NumberColumn("Qty", min_value=0.1, step=0.5, format="%.2f"),
            "unit_price": st.column_config.NumberColumn("Unit Price (₹)", min_value=0.0, step=1.0, format="₹%.2f"),
            "total_price": st.column_config.NumberColumn("Total Price (₹)", min_value=0.0, step=1.0, format="₹%.2f"),
        },
        key="ocr_data_editor",
    )

    clean_preview = edited_df.copy()
    clean_preview["quantity"] = pd.to_numeric(clean_preview["quantity"], errors="coerce").fillna(1.0)
    clean_preview["unit_price"] = pd.to_numeric(clean_preview["unit_price"], errors="coerce").fillna(0.0)
    clean_preview["computed_total"] = clean_preview["quantity"] * clean_preview["unit_price"]
    valid_count = int((clean_preview["product_name"].fillna("").astype(str).str.strip() != "").sum())
    bill_total = float(clean_preview.loc[clean_preview["product_name"].fillna("").astype(str).str.strip() != "", "computed_total"].sum())

    ac1, ac2, ac3 = st.columns([1.4, 0.8, 0.9])
    with ac1:
        st.markdown(
            f"""<div style="font-size:0.9rem;color:#55645D;padding-top:0.5rem;">
                Ready to save <strong style="color:#143D2B;">{valid_count} items</strong> · Computed Bill Total:
                <strong style="color:#143D2B;font-size:1.05rem;">₹{bill_total:,.2f}</strong>
            </div>""",
            unsafe_allow_html=True,
        )
    with ac2:
        if st.button("Clear Table", type="secondary", width='stretch'):
            st.session_state.ocr_items = pd.DataFrame(
                columns=["product_name", "category", "quantity", "unit_price", "total_price"]
            )
            st.session_state.ocr_meta["raw_text"] = ""
            st.session_state.ocr_meta["message"] = ""
            st.rerun()
    with ac3:
        if st.button("Save Receipt to Basket", type="primary", width='stretch'):
            try:
                rows = edited_df.to_dict(orient="records")
                rid = save_receipt(
                    store_name=store_name,
                    receipt_date=receipt_date.isoformat(),
                    items=rows,
                    filename=st.session_state.ocr_meta.get("filename", ""),
                    ocr_mode=st.session_state.ocr_meta.get("mode", "manual"),
                    raw_text=st.session_state.ocr_meta.get("raw_text", ""),
                )
                st.success(f"Saved receipt #{rid} ({store_name}) for ₹{bill_total:,.2f}! Price history and dashboard metrics are now updated.")
                st.session_state.ocr_items = pd.DataFrame(
                    columns=["product_name", "category", "quantity", "unit_price", "total_price"]
                )
                st.session_state.ocr_meta["raw_text"] = ""
                st.session_state.ocr_meta["message"] = ""
            except ValueError as exc:
                st.error(str(exc))

    st.markdown("</div>", unsafe_allow_html=True)

    # Recent receipts log
    st.markdown("<div style='height:1.2rem;'></div>", unsafe_allow_html=True)
    with st.expander("Recent Saved Receipts History", expanded=False):
        receipts_df = get_receipts_df()
        if receipts_df.empty:
            st.info("No receipts saved yet.")
        else:
            display = receipts_df[["id", "receipt_date", "store_name", "item_count", "total_amount", "ocr_mode", "is_demo"]].copy()
            display["data_label"] = display["is_demo"].map({1: "Demo", 0: "User Added"})
            display = display.drop(columns=["is_demo"]).rename(
                columns={
                    "id": "ID",
                    "receipt_date": "Date",
                    "store_name": "Store",
                    "item_count": "Items",
                    "total_amount": "Total (₹)",
                    "ocr_mode": "Source Mode",
                    "data_label": "Type",
                }
            )
            st.dataframe(display, width='stretch', hide_index=True)
