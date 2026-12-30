# Builds the admin copy of an invoice from one saved quote
from fpdf import FPDF
from models import ADD_ONS
from receipt import clean


def build_invoice(q):
    pdf = FPDF()
    pdf.add_page()

    # Same black header as the client receipt
    pdf.set_fill_color(0, 0, 0)
    pdf.rect(0, 0, 210, 44, style="F")
    pdf.image("favicon.png", x=8, y=2, w=40)
    pdf.set_text_color(255, 255, 255)
    pdf.set_xy(52, 14)
    pdf.set_font("Helvetica", "B", 20)
    pdf.cell(0, 9, "Sakura Design Agency", new_x="LMARGIN", new_y="NEXT")
    pdf.set_x(52)
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 6, "Invoice - admin copy (internal)")
    pdf.set_text_color(0, 0, 0)
    pdf.set_xy(10, 54)

    def row(label, value, bold=False):
        pdf.set_font("Helvetica", "B" if bold else "", 11)
        pdf.cell(70, 9, clean(label), border="B")
        pdf.cell(120, 9, clean(value), border="B", align="R", new_x="LMARGIN", new_y="NEXT")

    def heading(text):
        pdf.ln(5)
        pdf.set_font("Helvetica", "B", 13)
        pdf.set_text_color(150, 36, 59)
        pdf.cell(0, 9, text, new_x="LMARGIN", new_y="NEXT")
        pdf.set_text_color(0, 0, 0)

    def money(value):
        return f"PKR {float(value):,.2f}"

    heading(f"Invoice INV-{q['Quote_ID'].replace('SQ-', '')}")
    row("Quote ID", q["Quote_ID"])
    row("Quote date", q["Date"])
    row("Status", q["Status"])

    heading("Bill to")
    row("Client", q["Client Name"])
    row("Email", q["Client_Email"] or "-")

    heading("Charges")
    row(f"Package ({q['Package']}): {q['Category']}", money(q["Base_Price"]))
    if q["Addon"] != "None":
        for addon in q["Addon"].split(", "):
            row(addon, money(ADD_ONS[addon]) if addon in ADD_ONS else "-")
    row(f"Discount ({float(q['Discount_Pct']):g}%)", "- " + money(q["Discount"]))
    row("Tax (15%)", money(q["Tax"]))
    row("Total price", money(q["Total"]), bold=True)

    heading("Office use")
    row("Payment received", "")
    row("Approved by", "")
    return bytes(pdf.output())
