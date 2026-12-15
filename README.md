
# FinTrack – Personal Finance & Expense Management System

FinTrack is a personal finance management web application developed using Python and Flask. It helps users manage their income, track expenses, create monthly budgets, and understand their financial activities through interactive charts and reports.

## Features

- **Dashboard:** View total income, expenses, and available balance.
- **Transaction Management:** Add, edit, and delete income and expense transactions.
- **Transaction History:** View, search, and filter transactions by type and category.
- **Monthly Budget Management:** Create, edit, and delete monthly budgets.
- **Financial Analytics:** Visualise expenses by category using interactive doughnut charts.
- **Monthly Comparison:** Compare monthly income and expenses using bar charts.
- **Savings Trends:** View monthly savings through line charts.
- **Monthly Financial Summary:** View income, expenses, and savings for each month.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| SQLite | Database management |
| HTML5 | Page structure |
| CSS3 | Styling and responsive design |
| JavaScript | Interactive functionality |
| Chart.js | Financial data visualisation |
| Git & GitHub | Version control |

## Project Structure

```text
FinTrack/
│
├── app.py
├── database.py
├── fintrack.db
├── requirements.txt
├── README.md
├── .gitignore
│
├── static/
│   └── style.css
│
└── templates/
    ├── dashboard.html
    ├── add_transaction.html
    ├── edit_transaction.html
    ├── transactions.html
    ├── budget.html
    ├── edit_budget.html
    └── analytics.html
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Navigate to the project folder

```bash
cd FinTrack
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

For Windows Command Prompt:

```bash
venv\Scripts\activate.bat
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the application

```bash
python app.py
```

### 7. Open in your browser

```text
http://127.0.0.1:5000/
```

## Database

FinTrack uses SQLite to store transaction and budget information.

The database contains two main tables:

- **transactions:** Stores income and expense records.
- **budgets:** Stores monthly category-wise budgets.

## Financial Analytics

FinTrack uses Chart.js to provide:

- Expense breakdown by category.
- Monthly income versus expenses.
- Monthly savings trends.
- Monthly financial summaries.

## Future Improvements

- User authentication and individual accounts.
- Export financial reports.
- Download monthly summaries as PDF.

## Author

Developed as a Python Full Stack Development project.

## License

This project is developed for educational and portfolio purposes.
