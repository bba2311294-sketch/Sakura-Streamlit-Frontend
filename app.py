import streamlit as st
from datetime import date
from models import SERVICE_PACKAGES, ADD_ONS, ClientQuote
from validators import validate_inputs
from database import next_id, save_quote
from reports import show_reports
from github_sync import push_csv

st.set_page_config(page_title="Sakura Design Agency", page_icon="favicon.png", layout="centered")

# Change colours here (and in .streamlit/config.toml) to fine-tune the look
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Questrial&display=swap');
:root { --ink:#FFFFFF; --paper:#000000; --line:#262626; --muted:#8F8F8F; }
.stApp { background:var(--paper); }
.stApp, .stApp p, .stApp label, .stApp input, .stApp button, .stApp h1, .stApp h2 {
    font-family:'Inter', sans-serif; }
header[data-testid="stHeader"] { background:transparent; }
.block-container { max-width:1140px; padding-top:3rem; }
.nav { display:flex; justify-content:space-between; align-items:center; gap:1rem;
    flex-wrap:wrap; border-bottom:1px solid var(--line); padding-bottom:1rem; }
.brand { font-family:'Questrial', sans-serif; font-size:1.7rem; }
.links { font-weight:600; line-height:1.35; }
.links a { color:var(--muted) !important; text-decoration:none; }
.links a:hover { color:var(--ink) !important; }
.hero { display:flex; flex-wrap:wrap; gap:2rem; align-items:center; margin:2rem 0; }
.hero img { flex:1 1 240px; max-width:100%; height:460px; object-fit:cover; border-radius:10px; }
.copy { flex:2 1 340px; }
.headline { font-size:clamp(2rem, 4.5vw, 3rem); font-weight:500; line-height:1.08;
    letter-spacing:-.035em; margin-bottom:2rem; }
.pill { display:inline-block; border:2px solid var(--ink); border-radius:999px;
    padding:.45rem 1.1rem; font-weight:700; font-size:1.2rem; text-decoration:none !important; }
.stApp a.pill { color:var(--ink); }
.stApp a.pill:hover { background:var(--ink); color:var(--paper); }
.strip { display:flex; justify-content:space-around; background:var(--ink);
    color:var(--paper); font-weight:600; padding:.1rem; }
.section { display:flex; justify-content:space-between; align-items:baseline;
    border-top:1px solid var(--line); margin-top:2rem; padding-top:.75rem; }
.section h2 { font-size:2.2rem; font-weight:500; letter-spacing:-.035em; padding:0; }
.section span { color:var(--muted); }
div[data-baseweb="input"], div[data-baseweb="select"] > div {
    border-radius:10px; border-color:var(--line); }
.stButton button, .stDownloadButton button { background:transparent; color:var(--ink);
    border:2px solid var(--ink); border-radius:999px; min-height:3.25rem; }
.stButton button:hover, .stDownloadButton button:hover {
    background:var(--ink); color:var(--paper); border-color:var(--ink); }
.stButton button p, .stDownloadButton button p { font-weight:700; text-transform:uppercase; }
.row { display:flex; justify-content:space-between; gap:1rem; padding:.8rem 0;
    border-bottom:1px solid var(--line); }
.total { background:var(--ink); color:var(--paper); border-radius:10px;
    padding:1.5rem; margin:1rem 0 1.5rem; }
.total strong { display:block; font-size:clamp(2.2rem, 8vw, 4rem); letter-spacing:-.04em; }
/* Explicit colours, so the page stays readable even without config.toml */
.stApp, .stApp p, .stApp h1, .stApp h2, .stApp label, .brand, .links, .headline { color:var(--ink); }
.stApp .strip span { color:var(--paper); }
.stApp .total, .stApp .total strong { color:var(--paper); }
.stApp div[data-baseweb="input"], .stApp div[data-baseweb="base-input"],
.stApp div[data-baseweb="select"] > div {
    background:#111111 !important; border-color:#333333; }
.stApp input, .stApp div[data-baseweb="select"] div {
    color:var(--ink) !important; -webkit-text-fill-color:var(--ink); }
.stApp input::placeholder { color:var(--muted); -webkit-text-fill-color:var(--muted); }
.stApp div[data-baseweb="select"] svg { fill:var(--ink); }
div[data-baseweb="popover"] ul, div[data-baseweb="popover"] li {
    background:#111111 !important; color:#FFFFFF !important; }
div[data-baseweb="popover"] li:hover { background:#262626 !important; }
.stApp span[data-baseweb="tag"] { background:#333333; }
.stApp [data-testid="stCode"] pre, .stApp [data-testid="stCode"] code {
    background:#111111; color:var(--ink); }
.stApp .section h2, .stApp .section h2 span { color:#FFFFFF !important; }
.stApp [data-tag], .stApp [data-baseweb="tag"],
.stApp [data-testid="stMultiSelectTagsContainer"] [aria-label="Selected values"] > span { background:#333333 !important; }
.stApp [data-tag] *, .stApp [data-baseweb="tag"] *,
.stApp [data-testid="stMultiSelectTagsContainer"] [aria-label="Selected values"] * { color:#FFFFFF !important; -webkit-text-fill-color:#FFFFFF !important; }
</style>
""", unsafe_allow_html=True)


def section(number, title):
    st.markdown(f'<div class="section"><h2>{title}</h2><span></div>',
                unsafe_allow_html=True)


SITE = "https://sakuraa.framer.website"
FLOWER = "https://framerusercontent.com/images/5XA564Mcg7jeMrVf11ruv3w0mj8.jpeg"

st.markdown(f"""
<div class="nav"><span class="brand">Sakura Design Agency ®</span>
<div class="links">Quick Links<br><a href="{SITE}" target="_blank">Home,</a> <a href="{SITE}/work" target="_blank">Work,</a> <a href="{SITE}/contact" target="_blank">Contact</a></div></div>
<div class="hero"><img src="{FLOWER}" alt="Pink sakura blossoms">
<div class="copy"><div class="headline">Build your client's quote from our packages and add-ons.</div>
<a class="pill" href="{SITE}/contact" target="_blank">CONTACT</a></div></div>
""", unsafe_allow_html=True)

section("01", "Client details")
col1, col2 = st.columns(2)
with col1:
    if "quote_id" not in st.session_state:
        st.session_state.quote_id = next_id()
    quote_id = st.text_input("Quote ID", key="quote_id")
    st.button("New quote", on_click=lambda: st.session_state.update(quote_id=next_id()))
    client_name = st.text_input("Client name", placeholder="e.g., Noor Bakehouse")
    client_email = st.text_input("Client email", placeholder="e.g., noor@email.com")
with col2:
    order_date = st.date_input("Order date", value=date.today(), format="DD/MM/YYYY")
    status = st.selectbox("Status", ["Pending", "Accepted", "Rejected"])
    budget_text = st.text_input("Client budget in PKR (0 if none)", value="0")

section("02", "Package and add-ons")
package_code = st.selectbox("Choose a package", list(SERVICE_PACKAGES.keys()))
selected_addons = st.multiselect("Choose add-ons (optional)", list(ADD_ONS.keys()))

# Used to hide an old quote once any input changes
inputs = (quote_id, client_name, client_email, budget_text, order_date,
          status, package_code, tuple(selected_addons))

if st.button("Generate quote", type="primary", width="stretch"):
    st.session_state.pop("result", None)
    errors = validate_inputs(quote_id, client_name, client_email, budget_text)

    if errors:
        st.error("Please fix these errors:\n\n" + "\n".join(f"- {e}" for e in errors))
    else:
        budget = float(budget_text)
        quote = ClientQuote(
            quote_id=quote_id,
            client_name=client_name,
            client_email=client_email,
            package=SERVICE_PACKAGES[package_code],
            selected_addons=selected_addons,
            status=status,
            client_budget=budget,
            created_at=order_date.isoformat(),
        )
        try:
            save_quote(quote.to_csv_row())
        except ValueError as e:
            st.error(str(e))
        else:
            push_csv()
            # Saved so the quote survives reruns (e.g. clicking Download)
            st.session_state.result = {
                "inputs": inputs,
                "id": quote.quote_id,
                "budget": budget,
                "totals": quote.calculate_totals(),
                "receipt": quote.generate_receipt_text(),
            }

result = st.session_state.get("result")
if result and result["inputs"] == inputs:
    totals = result["totals"]
    section("03", "Your quote")

    if result["budget"] > 0 and totals["grand_total"] > result["budget"]:
        over = totals["grand_total"] - result["budget"]
        st.warning(f"This quote is PKR {over:,.0f} over the client's budget.")

    st.markdown(f"""
<div class="row"><span>Subtotal</span><span>PKR {totals['subtotal']:,.0f}</span></div>
<div class="row"><span>Discount</span><span>− PKR {totals['discount_amount']:,.0f}</span></div>
<div class="row"><span>Tax (15%)</span><span>PKR {totals['tax_amount']:,.0f}</span></div>
<div class="total">Total due<strong>PKR {totals['grand_total']:,.0f}</strong></div>
""", unsafe_allow_html=True)

    st.code(result["receipt"], language=None)
    st.download_button(
        label="Download receipt (.txt)",
        data=result["receipt"],
        file_name=f"{result['id']}_receipt.txt",
        width="stretch",
    )

section("04", "Reports")
show_reports()
