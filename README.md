# Sakura Design Agency: Quote System

Streamlit project with two apps: a **client app** that builds quotes and PDF receipts (PKR), and a password-protected **admin portal** for follow-ups, reports and status updates. Quotes are stored in `sakura_fictional_quotes.csv`.

- Client app: https://sakurafrontend.streamlit.app/
- Admin portal: https://sakura-ap.streamlit.app/
- Business background: https://sakuraa.framer.website/

## Install

Needs Git and Python 3.11 or newer.

```bash
git clone https://github.com/bba2311294-sketch/Sakura-Streamlit-Frontend.git
cd Sakura-Streamlit-Frontend
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Run

Run these from the project folder.

```bash
streamlit run app.py       # client app
streamlit run admin.py     # admin portal
python -m pytest           # tests
```

The client app needs no setup. The admin portal needs a password in `.streamlit/secrets.toml`:

```toml
admin_password = "choose-a-password"

# Optional: sync quotes between both apps through GitHub
github_repo = "owner/repository"
github_token = "token-with-contents-write-access"
```

Do not commit `secrets.toml`. Without the GitHub settings, quotes are saved only to your local CSV. With them, the local CSV is replaced by the GitHub copy.

## Who built what

Based on Git history. Members are listed by GitHub username.

| Member | Features |
|---|---|
| `bba2311294-sketch` | Client app interface and theme, service packages, add-ons and price calculation, first version of input validation and GitHub sync, dev container |
| `bba2311305-alt` | CSV storage and quote IDs, reports (quote table, recommendation, status updates), dashboard charts and filters, tests, sample quote data |
| `Toobaabbasi35` | Admin portal and password login, PDF receipts, promo codes, 15-day quote validity and follow-up list, expanded GitHub sync |
