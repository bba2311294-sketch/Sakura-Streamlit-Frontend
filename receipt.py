# Builds the formatted PDF receipt
from fpdf import FPDF
from models import ADD_ONS


def clean(text):
    # The built-in PDF font only supports basic Latin characters
    return str(text).encode("latin-1", "replace").decode("latin-1")


def build_pdf(quote):
    t = quote.calculate_totals()
    pdf = FPDF()
    pdf.add_page()

    # Black header so the white logo is visible
    pdf.set_fill_color(0, 0, 0)
    pdf.rect(0, 0, 210, 44, style="F")
    pdf.image("favicon.png", x=8, y=2, w=40)
    pdf.set_text_color(255, 255, 255)
    pdf.set_xy(52, 14)
    pdf.set_font("Helvetica", "B", 20)
    pdf.cell(0, 9, "Sakura Design Agency", new_x="LMARGIN", new_y="NEXT")
    pdf.set_x(52)
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 6, "https://sakuraa.framer.website")

    pdf.set_text_color(0, 0, 0)
    pdf.set_xy(10, 54)

    def row(label, value, bold=False):
        pdf.set_font("Helvetica", "B" if bold else "", 11)
        pdf.cell(130, 9, clean(label), border="B")
        pdf.cell(60, 9, clean(value), border="B", align="R", new_x="LMARGIN", new_y="NEXT")

    def heading(text):
        pdf.ln(5)
        pdf.set_font("Helvetica", "B", 13)
        pdf.set_text_color(150, 36, 59)
        pdf.cell(0, 9, text, new_x="LMARGIN", new_y="NEXT")
        pdf.set_text_color(0, 0, 0)

    heading(f"Quote {quote.quote_id}")
    row("Date", quote.created_at)
    row("Client", quote.client_name)
    row("Email", quote.client_email)

    heading("Your selection")
    row(quote.package.name, f"PKR {t['base_price']:,.2f}")
    for addon in quote.selected_addons:
        row(addon, f"PKR {ADD_ONS[addon]:,.2f}")

    heading("Summary")
    row("Subtotal", f"PKR {t['subtotal']:,.2f}")
    row(f"Discount ({t['bundle_rate_pct']:g}%)", f"- PKR {t['discount_amount']:,.2f}")
    row("Tax (15%)", f"PKR {t['tax_amount']:,.2f}")
    row("Total due", f"PKR {t['grand_total']:,.2f}", bold=True)

    suggestion = quote.get_suggestion()
    if suggestion:
        heading("You may also like")
        pdf.set_font("Helvetica", "", 11)
        pdf.multi_cell(0, 7, f"{suggestion} (PKR {ADD_ONS[suggestion]:,.0f} before discount and tax). "
                             "Ask our team to add it to your project.")

    pdf.ln(8)
    pdf.set_font("Helvetica", "I", 9)
    pdf.multi_cell(0, 5, "Sample/fictional quote for a BBA-A capstone project.")
    return bytes(pdf.output())
