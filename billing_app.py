import streamlit as st
import pandas as pd
import urllib.parse
from datetime import datetime
import os

st.set_page_config(page_title="HelpTech Systems | Smart Billing Pro", page_icon="🏪", layout="wide")

DATA_FILE = "permanent_sales.csv"

def load_data():
    if os.path.exists(DATA_FILE):
        return pd.read_csv(DATA_FILE)
    return pd.DataFrame(columns=["Date", "Shop_Name", "Customer", "Phone", "Items", "Subtotal", "Discount", "GST", "Grand_Total"])

def save_data(df):
    df.to_csv(DATA_FILE, index=False)

# --- 1. கடையின் விவரங்களை மாற்றும் பகுதி ---
with st.expander("⚙️ கடையின் பெயர் & முகவரியை மாற்ற (Edit Shop Details)", expanded=True):
    s_col1, s_col2 = st.columns(2)
    with s_col1:
        shop_name = st.text_input("🏪 கடையின் பெயர் (Shop Name):", value="HelpTech Smart Store")
    with s_col2:
        shop_address = st.text_input("📍 முகவரி / போன் (Address / Phone):", value="Chennai | Ph: 9876543210")

st.title(f"🏪 {shop_name}")
st.caption(f"📍 {shop_address} | Powered by HelpTech Systems")

df = load_data()

# --- 2. இன்றைய மொத்த விற்பனை டேஷ்போர்டு ---
today_str = datetime.now().strftime("%d-%m-%Y")
today_sales = df[df["Date"].astype(str).str.startswith(today_str)]["Grand_Total"].sum() if not df.empty else 0.0
total_bills = len(df)

m1, m2 = st.columns(2)
m1.metric("💰 இன்றைய விற்பனை (Today's Sales)", f"₹ {today_sales:,.2f}")
m2.metric("🧾 மொத்த பில்கள் (Total Bills)", f"{total_bills}")

st.divider()

# --- 3. புதிய பில் போடும் பகுதி ---
st.subheader("➕ புதிய பில் உருவாக்கு (Create New Bill)")

if "cart" not in st.session_state:
    st.session_state.cart = []

c1, c2, c3, c4 = st.columns([3, 1, 2, 1])
with c1:
    item_name = st.text_input("பொருள் பெயர் (Item Name):", placeholder="எ.கா: அரிசி / Rice")
with c2:
    item_qty = st.number_input("அளவு (Qty):", min_value=1, value=1, step=1)
with c3:
    item_price = st.number_input("விலை (Price ₹):", min_value=0.0, value=0.0, step=5.0)
with c4:
    st.write("")
    st.write("")
    if st.button("➕ சேர் (Add)", use_container_width=True):
        if item_name and item_price > 0:
            st.session_state.cart.append({
                "Item": item_name,
                "Qty": item_qty,
                "Price": item_price,
                "Amount": round(item_qty * item_price, 2)
            })

if st.session_state.cart:
    cart_df = pd.DataFrame(st.session_state.cart)
    st.table(cart_df)

    subtotal = cart_df["Amount"].sum()

    col_d1, col_d2, col_d3 = st.columns(3)
    with col_d1:
        cust_name = st.text_input("👤 வாடிக்கையாளர் பெயர்:", value="Customer")
    with col_d2:
        cust_phone = st.text_input("📱 வாட்ஸ்அப் எண் (10 இலக்கம்):", placeholder="9876543210")
    with col_d3:
        discount_amt = st.number_input("💸 தள்ளுபடி (Discount ₹):", min_value=0.0, max_value=float(subtotal), value=0.0)

    gst_rate = st.selectbox("🧾 GST வரி (Tax %):", [0, 5, 12, 18], index=0)
    taxable = subtotal - discount_amt
    gst_amt = round(taxable * (gst_rate / 100), 2)
    grand_total = round(taxable + gst_amt, 2)

    st.success(f"💵 மொத்தத் தொகை (Grand Total): **₹ {grand_total:,.2f}** (Subtotal: ₹{subtotal} | Discount: -₹{discount_amt} | GST {gst_rate}%: +₹{gst_amt})")

    b1, b2 = st.columns(2)
    with b1:
        if st.button("✅ பில் சேமி & வாட்ஸ்அப் தயார் செய்", type="primary", use_container_width=True):
            now_full = datetime.now().strftime("%d-%m-%Y %I:%M %p")
            items_summary = ", ".join([f"{r['Item']} x{r['Qty']}" for r in st.session_state.cart])

            new_row = pd.DataFrame([{
                "Date": now_full,
                "Shop_Name": shop_name,
                "Customer": cust_name,
                "Phone": cust_phone,
                "Items": items_summary,
                "Subtotal": subtotal,
                "Discount": discount_amt,
                "GST": gst_amt,
                "Grand_Total": grand_total
            }])
            df = pd.concat([df, new_row], ignore_index=True)
            save_data(df)

            lines = [
                f"🧾 *{shop_name}*",
                f"📍 {shop_address}",
                f"📅 {now_full}",
                f"👤 வாடிக்கையாளர்: {cust_name}",
                "------------------"
            ]
            for r in st.session_state.cart:
                lines.append(f"• {r['Item']} ({r['Qty']} x ₹{r['Price']}) = ₹{r['Amount']}")
            lines.append("------------------")
            if discount_amt > 0:
                lines.append(f"தள்ளுபடி (Discount): -₹{discount_amt}")
            if gst_amt > 0:
                lines.append(f"GST ({gst_rate}%): +₹{gst_amt}")
            lines.append(f"*மொத்தத் தொகை: ₹{grand_total}*")
            lines.append("நன்றி! மீண்டும் வருக 🙏")

            wa_text = urllib.parse.quote("\n".join(lines))
            digits = "".join(filter(str.isdigit, cust_phone))
            if len(digits) == 10:
                digits = "91" + digits

            if digits:
                wa_url = f"https://whatsapp.com{digits}&text={wa_text}"
            else:
                wa_url = f"https://whatsapp.com{wa_text}"

            st.session_state.last_wa_url = wa_url
            st.session_state.cart = []
            st.rerun()

    with b2:
        if st.button("🗑️ பட்டியலை அழி (Clear Cart)", use_container_width=True):
            st.session_state.cart = []
            st.rerun()

if "last_wa_url" in st.session_state:
    st.link_button("📲 வாட்ஸ்அப்பில் பில் அனுப்பு (Send E-Bill on WhatsApp)", st.session_state.last_wa_url, type="primary", use_container_width=True)

st.divider()

# --- 4. பழைய விற்பனை வரலாறு ---
with st.expander("📊 விற்பனை வரலாறு & எக்செல் டவுன்லோட் (Sales History)"):
    if not df.empty:
        st.dataframe(df.iloc[::-1], use_container_width=True)
        csv_data = df.to_csv(index=False).encode("utf-8")
        st.download_button("📥 எக்செல் ரிப்போர்ட் டவுன்லோட் (Download CSV)", data=csv_data, file_name="HelpTech_Sales_Report.csv", mime="text/csv")
    else:
        st.info("இதுவரை பில்கள் எதுவும் பதியப்படவில்லை.")

st.caption("© 2026 HelpTech Systems | Smart Business Billing Pro")
