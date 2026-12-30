#ServicePackage
from datetime import date, datetime, timedelta

VALID_DAYS = 15  # how long a quote stays valid


def valid_until(quote_date):
    # "2026-12-29" becomes the date 15 days later
    return date.fromisoformat(quote_date) + timedelta(days=VALID_DAYS)



class ServicePackage:
    def __init__(self, code, name, category, base_price, description):
        self.code = code.upper().strip()
        self.name = name
        self.category = category
        self.base_price = float(base_price)
        self.description = description

    def to_dict(self):
        return {
            "code": self.code,
            "name": self.name,
            "category": self.category,
            "base_price": self.base_price,
            "description": self.description
        }
# Default catalog of Sakura Design Studio services
SERVICE_PACKAGES = {
    "LOGO": ServicePackage(
        "LOGO", "Logo Creation", "Logo Creation", 25000.0,
        "Primary logo, secondary mark, favicon, and color/typography sheet."
    ),
    "PACK": ServicePackage(
        "PACK", "Packaging Design", "Packaging", 45000.0,
        "Dielines, 3D mockups, and print-ready artwork."
    ),
    "DIGI": ServicePackage(
        "DIGI", "Digital Design", "Digital Design", 60000.0,
        "Web layout, digital assets, and responsive design setup."
    ),
    "BRAND": ServicePackage(
        "BRAND", "Brand Identity", "Brand Identity", 70000.0,
        "Complete visual identity, guidelines, and brand collateral."
    ),
}
#Addons
ADD_ONS = {
    "Stationery Set": 8000.0,
    "Rush Delivery": 10000.0,
    "Social Media Kit": 12000.0,
    "Brand Guidelines": 15000.0,
}

TAX_RATE = 0.15 #15%sst
PROMO_CODES = {"SAKURA5": 0.05}
SUGGESTIONS = ["Brand Guidelines", "Stationery Set", "Social Media Kit", "Rush Delivery"]

class ClientQuote:
    def __init__(self, quote_id, client_name, client_email, package, selected_addons, status="Pending", client_budget=0.0, created_at=None, promo_code=""):
        self.quote_id = quote_id.strip().upper()
        self.client_name = client_name.strip()
        self.client_email = client_email.strip()
        self.package = package
        self.selected_addons = selected_addons
        self.status = status
        self.promo_code = promo_code.strip().upper()
        self.client_budget = float(client_budget)

        if created_at is None:
            self.created_at = datetime.now().strftime("%d-%m-%y")
        else:
            self.created_at = created_at

    def get_addons_total(self):
        total = 0.0
        for addon in self.selected_addons:
            if addon in ADD_ONS:
                total = total + ADD_ONS[addon]
        return total

    def get_subtotal(self):
        return self.package.base_price + self.get_addons_total()

    def get_bundle_discount_rate(self):
        subtotal = self.get_subtotal()

        if subtotal >= 80000:
            return 0.10
        elif subtotal >= 50000:
            return 0.05
        else:
            return 0.0

    def get_discount_rate(self):
        # The client gets the bigger of the two discounts, never both
        promo_rate = PROMO_CODES.get(self.promo_code, 0.0)
        return max(self.get_bundle_discount_rate(), promo_rate)

    def get_suggestion(self):
        # First add-on the client has not already chosen
        for addon in SUGGESTIONS:
            if addon not in self.selected_addons:
                return addon
        return None

    def calculate_totals(self):
        subtotal = self.get_subtotal()
        bundle_rate = self.get_discount_rate()
        discount_amount = round(subtotal * bundle_rate, 2)

        taxable_amount = subtotal - discount_amount
        tax_amount = round(taxable_amount * TAX_RATE, 2)
        grand_total = round(taxable_amount + tax_amount, 2)

        return {
            "base_price": round(self.package.base_price, 2),
            "addons_total": round(self.get_addons_total(), 2),
            "subtotal": round(subtotal, 2),
            "bundle_rate_pct": round(bundle_rate * 100, 1),
            "discount_amount": discount_amount,
            "tax_amount": tax_amount,
            "grand_total": grand_total,
        }
    def generate_receipt_text(self):
        t = self.calculate_totals()

        if len(self.selected_addons) == 0:
            addons_str = "  - None selected\n"
        else:
            addons_str = ""
            for addon in self.selected_addons:
                price = ADD_ONS[addon]
                addons_str = addons_str + f"  - {addon}: PKR {price:,.2f}\n"

        receipt = "==================================================\n"
        receipt = receipt + "              SAKURA DESIGN AGENCY\n"
        receipt = receipt + "        https://sakuraa.framer.website\n"
        receipt = receipt + "==================================================\n"
        receipt = receipt + f"Quote ID   : {self.quote_id}\n"
        receipt = receipt + f"Date       : {self.created_at}\n"
        receipt = receipt + f"Client     : {self.client_name} ({self.client_email})\n"
        receipt = receipt + f"Status     : {self.status}\n"
        receipt = receipt + "--------------------------------------------------\n"
        receipt = receipt + f"Package    : {self.package.name} ({self.package.code})\n"
        receipt = receipt + f"Base Rate  : PKR {t['base_price']:,.2f}\n"
        receipt = receipt + "Add-Ons    :\n"
        receipt = receipt + addons_str
        receipt = receipt + "--------------------------------------------------\n"
        receipt = receipt + f"Subtotal   : PKR {t['subtotal']:,.2f}\n"
        receipt = receipt + f"Discount % : {t['bundle_rate_pct']}%\n"
        receipt = receipt + f"Discount   : -PKR {t['discount_amount']:,.2f}\n"
        receipt = receipt + f"Tax (15%)  : PKR {t['tax_amount']:,.2f}\n"
        receipt = receipt + "==================================================\n"
        receipt = receipt + f"TOTAL DUE  : PKR {t['grand_total']:,.2f}\n"
        receipt = receipt + "==================================================\n"

        return receipt

    def to_csv_row(self):
        t = self.calculate_totals()

        if len(self.selected_addons) == 0:
            addon_names = "None"
        else:
            addon_names = ", ".join(self.selected_addons)

        return {
            "Quote_ID": self.quote_id,
            "Date": self.created_at,
            "Client Name": self.client_name,
            "Client_Email": self.client_email,
            "Package": self.package.code,
            "Category": self.package.category,
            "Base_Price": t["base_price"],
            "Addon": addon_names,
            "Addon_Price": t["addons_total"],
            "Discount_Pct": t["bundle_rate_pct"],
            "Discount": t["discount_amount"],
            "Tax": t["tax_amount"],
            "Total": t["grand_total"],
            "Status": self.status,
            "Client_Budget": self.client_budget,
            "Promo_Code": self.promo_code,
        }

    
