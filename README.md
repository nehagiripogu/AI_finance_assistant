# AI-Powered Personal Finance Assistant

An AI-powered personal finance assistant built using **Flask** that helps users manage their expenses, analyze spending patterns, generate budgets, and receive financial insights. The system also includes a chatbot for financial queries and supports exporting reports in PDF and Excel formats.

---

## Features

- User authentication (Register / Login / Logout)
- Expense tracking and management
- Automatic expense categorization
- Spending analysis using visual charts
- Budget recommendations based on spending habits
- Financial health score calculation
- AI-based financial insights
- Interactive chatbot for financial queries
- Downloadable financial reports (PDF & Excel)

---

## Tech Stack

**Backend**
- Python
- Flask
- Flask-SQLAlchemy

**Frontend**
- HTML
- Bootstrap
- Chart.js

**Database**
- SQLite

**Reporting Tools**
- ReportLab (PDF generation)
- OpenPyXL (Excel reports)

---
## Functional Modules

### 1. User Authentication
Users can register, log in, and securely access their financial dashboard.

### 2. Expense Tracking
Users can add and manage daily expenses with details such as:
- Category
- Amount
- Date
- Description

### 3. Automated Expense Categorization
The system automatically classifies expenses into categories based on keywords.

### 4. Financial Insights
The system analyzes spending patterns and generates helpful financial suggestions.

### 5. Budget Recommendation
Based on spending behavior, the assistant suggests recommended budgets for each category.

### 6. Financial Health Score
A score out of **100** is calculated to represent how balanced the user's spending habits are.

### 7. Chatbot Assistant
Users can ask questions like:
- Total spending
- Highest spending category
- Expense categories

### 8. Financial Reports
Users can download their financial data as:
- PDF reports
- Excel reports

---

## Password Storage

- New passwords are stored as salted hashes created with Werkzeug's `generate_password_hash`. Plain-text passwords are never written for new accounts.
- Login checks the entered password with `check_password_hash` against the stored hash.
- Accounts created before hashing was introduced still hold their plain-text password. When such a user logs in successfully, the stored value is replaced with a hash immediately. A wrong password leaves the record unchanged.
- Accounts that never log in again remain in plain text. Converting them needs a one-off migration, which has not been written yet.

## Configuration

The app reads `SECRET_KEY` from an environment variable. Flask uses it to sign session cookies. There is no default value: the app refuses to start if `SECRET_KEY` is missing or empty.

Generate a random key once:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

**Local development**

```bash
export SECRET_KEY="paste-your-generated-key"   # Windows PowerShell: $env:SECRET_KEY = "..."
python app.py
```

**Deployment on Render**

1. Open the service in the Render dashboard and go to **Environment**.
2. Enter a generated value for `SECRET_KEY`. `render.yaml` declares this variable with `sync: false`, so the value is entered in the dashboard and is never stored in Git.

**Important**

- Never commit a real `SECRET_KEY` to the repository.
- The old hardcoded value `finance_secret` appeared in this repository's history and must not be used anywhere.
- Changing `SECRET_KEY` invalidates all existing sessions, so users will need to log in again.

**Running tests**

```bash
pip install -r requirements-dev.txt
python -m pytest
```

The tests set their own throwaway `SECRET_KEY` and an in-memory database (see `tests/conftest.py`), so they don't need your real configuration.

## Future Improvements

- Integration with banking APIs  
- Advanced AI-based financial recommendations  
- Monthly and weekly spending trend analysis  
- Mobile application version  
- Secure password hashing and encryption

## Live Link : https://ai-finance-assistant-3.onrender.com

## Project Structure

```AI_finance_assistant/
│
├── app.py
├── models.py
├── chatbot.py
├── budget.py
│
├── templates/
│ ├── dashboard.html
│ ├── login.html
│ ├── register.html
│ ├── add_transaction.html
│ └── reports.html
│
├── static/
│
├── requirements.txt
└── SRS.md
---

  
