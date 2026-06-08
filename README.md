# Swiggy Delivery Partner Finance Dashboard

A full-stack personal finance tracker built with **Python + Streamlit + MySQL**.

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the app
streamlit run app.py
```

## Project Structure

```
Swiggy Accounts/
├── app.py                  ← Main app (routing, CSS, auth)
├── database.py             ← MySQL queries
├── auth.py                 ← Password hashing
├── utils.py                ← Formatters & constants
├── requirements.txt
└── pages/
    ├── dashboard.py        ← Home dashboard
    ├── add_transaction.py  ← Add income/expense
    ├── transactions.py     ← History + edit/delete
    ├── analytics.py        ← Charts & insights
    ├── cash_flow.py        ← Cash & UPI tracker
    ├── goals.py            ← Savings goals
    └── export_page.py      ← CSV / Excel / PDF export
```

## MySQL Config
- Host: localhost | User: root | Password: root123
- Database: `swiggy_finance` (auto-created on first run)
