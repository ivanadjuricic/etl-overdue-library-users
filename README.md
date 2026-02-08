# 📊 ETL Pipeline: Overdue Library Users Report

![Python](https://img.shields.io/badge/Python-3.x-blue?logo=python)
![Pandas](https://img.shields.io/badge/Pandas-Data%20Analysis-orange?logo=pandas)
![ETL](https://img.shields.io/badge/ETL-Extract%20Transform%20Load-green)
![Portfolio](https://img.shields.io/badge/Portfolio-Project-brightgreen)

## 📌 Project Overview

This project demonstrates an **end-to-end ETL (Extract, Transform, Load) pipeline** built with **Python and Pandas**.

The goal is to generate a **clean and enriched report** of library users with overdue book rentals, including additional metadata about the rented books (title and author).

The final output is an Excel report that can be used by **finance or customer support teams** to quickly answer user inquiries about overdue rentals.

---

## 🎯 Business Problem

**Scenario:**  
Library finance and support teams often receive requests from users who have overdue rentals and no longer remember **which specific books** they borrowed.

**Challenge:**  
The available data is split across multiple sources:
- An **Excel file** containing user rental information (rental dates, book IDs)
- A **CSV file** containing book metadata (title, author)

**Issue:**  
The user rental dataset only contains a **technical book ID**, which is not useful for business communication.

**Solution:**  
This ETL pipeline resolves that gap by enriching overdue user records with **human-readable book information** (title and author), producing a clear and actionable report suitable for non-technical teams.

---

## 🔄 ETL Process - Step by Step

```
┌─────────────────────┐     ┌─────────────────────┐
│  users_rentals.xlsx │     │     books.csv       │
│   (User Rentals)    │     │   (Book Metadata)   │
└──────────┬──────────┘     └──────────┬──────────┘
           │                           │
           │         EXTRACT           │
           │      (Load data)          │
           └───────────┬───────────────┘
                       │
                   ┌───▼────┐
                   │ FILTER │  Filter overdue > 31 days
                   └───┬────┘
                       │
                   ┌───▼────┐
                   │CALCULATE│ Calculate overdue days
                   └───┬────┘
                       │
                   ┌───▼────┐
                   │  JOIN  │  Merge with book data
                   └───┬────┘
                       │
                   ┌───▼────┐
                   │ CLEAN  │  Remove PII, sort
                   └───┬────┘
                       │
                     LOAD
                   (Save file)
                       │
           ┌───────────▼──────────────┐
           │  overdue_users.xlsx      │
           │   (Enriched Report)      │
           └──────────────────────────┘
```

### 1️⃣ **EXTRACT** - Load Data

We load data from two sources:

**Input #1: `users_rentals.xlsx`**
- Contains information about users and their rentals
- Columns: `id`, `firstname`, `lastname`, `address`, `gender`, `city`, `phone`, `active`, `total_rentals`, `rental_book_id`, `rental_date`

**Input #2: `books.csv`**
- Contains metadata about books in the library
- Columns: `id`, `title`, `author`, `published`, `genre`

```python
# Load users from Excel file
users_df = pd.read_excel('data/raw/users_rentals.xlsx')

# Load books from CSV file
books_df = pd.read_csv('data/raw/books.csv')
```

---

### 2️⃣ **TRANSFORM** - Transform Data

Here we perform all necessary transformations:

#### A) **Filtering** - Keep only overdue users
```python
# Filter users with rentals overdue by more than 31 days
overdue_mask = (pd.Timestamp.today() - users_df['rental_date']) > pd.Timedelta(days=31)
users_df = users_df[overdue_mask]
```

**Result:** Only users who haven't returned books for 31+ days

---

#### B) **Calculation** - Add column with overdue days
```python
# Calculate how many days the user is overdue (beyond allowed 31 days)
users_df['overdue_days'] = (pd.Timestamp.today() - users_df['rental_date']).dt.days - 31
```

**Example:**
| rental_date | Today | Total days | overdue_days |
|-------------|-------|------------|--------------|
| 2024-12-01  | 2025-02-09 | 70 days | 39 days |

---

#### C) **Cleaning** - Remove personal data (PII)
```python
# Remove unnecessary columns for final report
users_df = users_df.drop(['address', 'gender', 'city', 'active'], axis=1)
```

**Why?**
- ✅ GDPR compliance - minimize personal data
- ✅ Focus on actionable information
- ✅ Smaller file, easier to read

---

#### D) **Merging** - Add book information
```python
# Join user rentals with book data via ID
for i, row in users_df.iterrows():
    book_info = books_df[books_df['id'] == row['rental_book_id']]
    if not book_info.empty:
        users_df.loc[i, 'rental_book_name'] = book_info['title'].values[0]
        users_df.loc[i, 'rental_book_author'] = book_info['author'].values[0]

# Remove technical ID after merge
users_df = users_df.drop('rental_book_id', axis=1)
```

**Before merge:**
| firstname | lastname | rental_book_id | rental_date |
|-----------|----------|----------------|-------------|
| Ana       | Petrovic | 42             | 2024-12-01  |

**After merge:**
| firstname | lastname | rental_date | rental_book_name | rental_book_author |
|-----------|----------|-------------|------------------|--------------------|
| Ana       | Petrovic | 2024-12-01  | 1984             | George Orwell      |

---

#### E) **Sorting** - Oldest rentals first
```python
# Sort by rental date (oldest first)
users_df = users_df.sort_values(by='rental_date', ascending=True)
```

**Why?**  
Finance team contacts users with the longest overdue rentals first.

---

### 3️⃣ **LOAD** - Save Final Report

```python
# Save enriched data to new Excel file
users_df.to_excel('data/processed/overdue_users.xlsx', index=False)
```

**Output:** `data/processed/overdue_users.xlsx`

---

## 📂 Project Structure

```
etl-overdue-library-users/
│
├── data/
│   ├── raw/                          # Input data (read-only)
│   │   ├── users_rentals.xlsx        # User rentals
│   │   └── books.csv                 # Book metadata
│   │
│   └── processed/                    # Output data (generated by ETL)
│       └── overdue_users.xlsx        # ← Final report
│
├── src/
│   └── etl_overdue_users.py          # Main ETL script
│
├── README.md                          # Documentation (this file)
├── requirements.txt                   # Python dependencies
└── .gitignore                         # Git ignore rules
```

---

## 📥 Input Files

### `users_rentals.xlsx`

Contains information about users and their rentals:

| Column | Type | Description |
|--------|------|-------------|
| `id` | int | Unique user ID |
| `firstname` | str | User's first name |
| `lastname` | str | User's last name |
| `address` | str | Address (removed in output) |
| `gender` | str | Gender (removed in output) |
| `city` | str | City (removed in output) |
| `phone` | str | Phone number |
| `active` | bool | Account status (removed in output) |
| `total_rentals` | int | Total number of rentals |
| `rental_book_id` | int | Book ID (technical, replaced with title) |
| `rental_date` | date | Rental date |

---

### `books.csv`

Contains metadata about books in the library:

| Column | Type | Description |
|--------|------|-------------|
| `id` | int | Unique book ID |
| `title` | str | Book title |
| `author` | str | Book author |
| `published` | int | Publication year |
| `genre` | str | Genre |

---

## 📤 Output File

### `overdue_users.xlsx`

Final enriched report with the following columns:

| Column | Type | Description |
|--------|------|-------------|
| `id` | int | User ID |
| `firstname` | str | First name |
| `lastname` | str | Last name |
| `phone` | str | Contact phone |
| `total_rentals` | int | Total number of rentals |
| `rental_date` | date | Rental date |
| `overdue_days` | int | Number of days overdue (beyond 31 days) |
| `rental_book_name` | str | **Book title** ← New! |
| `rental_book_author` | str | **Book author** ← New! |

**Example:**

| id | firstname | lastname | phone | rental_date | overdue_days | rental_book_name | rental_book_author |
|----|-----------|----------|-------|-------------|--------------|------------------|--------------------|
| 42 | Ana | Petrovic | 011-123-4567 | 2024-12-01 | 39 | 1984 | George Orwell |
| 15 | Marko | Jovanovic | 011-987-6543 | 2024-12-15 | 25 | To Kill a Mockingbird | Harper Lee |

---

## 🛠️ Technologies Used

- **Python 3.x** - Programming language
- **Pandas 2.0+** - Data manipulation
- **openpyxl** - Reading/writing Excel files
- **pathlib** - Cross-platform file paths

---

## 🚀 How to Run the Project

### **Step 1: Clone the Repository**

```bash
git clone https://github.com/your-username/etl-overdue-library-users.git
cd etl-overdue-library-users
```

---

### **Step 2: Create Virtual Environment** (recommended)

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Mac/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

---

### **Step 3: Install Dependencies**

```bash
pip install -r requirements.txt
```

This installs:
- `pandas>=2.0.0`
- `openpyxl>=3.1.0`

---

### **Step 4: Place Input Files**

Copy your data to `data/raw/`:
```
data/raw/users_rentals.xlsx
data/raw/books.csv
```

---

### **Step 5: Run ETL Pipeline**

```bash
python src/etl_overdue_users.py
```

**Output:**
```
✅ ETL process completed successfully!
📊 Output file saved to: data/processed/overdue_users.xlsx
```

---

### **Step 6: Check Results**

Open the generated file:
```
data/processed/overdue_users.xlsx
```

---

## 💡 How the Code Works

### **Functional Style with `.pipe()`**

The code uses an elegant Pandas `.pipe()` pattern that enables a readable data pipeline:

```python
df = (
    extract_user_data(USER_RENTALS_FILE)   # 1. Load data
    .pipe(filter_users)                     # 2. Filter overdue
    .pipe(add_new_column)                   # 3. Add overdue days column
    .pipe(remove_columns)                   # 4. Remove PII
    .pipe(sort_data)                        # 5. Sort
    .pipe(merge_with_books_data)            # 6. Merge with books
)

load_data(df, OUTPUT_FILE)                  # 7. Save to Excel
```

**Benefits:**
- ✅ Easy to read top-to-bottom
- ✅ Each step is clearly separated
- ✅ Easy to add new steps
- ✅ Functional approach (immutable data)

---

### **Modular Functions**

Each function has **one responsibility** (Single Responsibility Principle):

```python
# EXTRACT
def extract_user_data(file_name):
    return pd.read_excel(file_name)

# TRANSFORM
def filter_users(data):
    mask = (pd.Timestamp.today() - data['rental_date']) > pd.Timedelta(days=31)
    return data[mask]

def add_new_column(data):
    data["overdue_days"] = (pd.Timestamp.today() - data['rental_date']).dt.days - 31
    return data

# LOAD
def load_data(data, output_file):
    output_file.parent.mkdir(parents=True, exist_ok=True)
    data.to_excel(output_file, index=False)
```

---

## ✅ Key Features

- ✨ **Modular ETL architecture** - easy maintenance
- 🔄 **Clean Pandas pipeline** with `.pipe()` method
- 💼 **Business-oriented transformation** - focus on actionable information
- 🧹 **PII reduction** - GDPR compliance
- 🎯 **Portfolio-ready structure** - professional code organization
- 📊 **Real-world example** - solves actual business problem
- 🗂️ **Cross-platform paths** - works on Windows/Mac/Linux

---

## 🔍 Possible Improvements

### **Short-term** (for next version):

1. **⚡ Vectorized operations** instead of `iterrows()`
   ```python
   # 10-100x faster for large datasets
   users_df = users_df.merge(
       books_df[['id', 'title', 'author']], 
       left_on='rental_book_id', 
       right_on='id', 
       how='left'
   )
   ```

2. **🛡️ Error handling**
   ```python
   if not USER_RENTALS_FILE.exists():
       raise FileNotFoundError(f"File not found: {USER_RENTALS_FILE}")
   ```

3. **📝 Logging** instead of print
   ```python
   import logging
   logger.info(f"Processing {len(df)} overdue users")
   ```

---

### **Long-term** (for production):

4. **🧪 Unit tests** - pytest for logic validation
5. **⚙️ Configuration file** - parameters in YAML/JSON
6. **📧 Email notifications** - automated report sending
7. **📈 Dashboard** - visualization with Plotly/Dash
8. **🔄 Automation** - Airflow/cron for scheduled runs
9. **🗃️ Database integration** - read/write from PostgreSQL
10. **📊 Data quality checks** - Great Expectations

---

## 🧪 Testing

### **Quick Test**

```python
import pandas as pd

# Load generated output
df = pd.read_excel('data/processed/overdue_users.xlsx')

# Check columns
print(df.columns.tolist())
# Expected: ['id', 'firstname', 'lastname', 'phone', 'total_rentals', 
#            'rental_date', 'overdue_days', 'rental_book_name', 'rental_book_author']

# Check number of rows
print(f"Total overdue users: {len(df)}")

# Verify all have overdue_days > 0
print(f"All overdue: {(df['overdue_days'] > 0).all()}")

# View first 5 rows
print(df.head())
```

---

## ⚠️ Troubleshooting

### **Problem: `FileNotFoundError: [Errno 2] No such file or directory`**

**Cause:** Input files are not in the correct location

**Solution:**
```bash
# Check if files exist
ls data/raw/

# Check contents
python -c "from pathlib import Path; print(list(Path('data/raw').glob('*')))"
```

---

### **Problem: `ModuleNotFoundError: No module named 'openpyxl'`**

**Cause:** Missing Excel library

**Solution:**
```bash
pip install openpyxl
```

---

### **Problem: Empty output file (0 rows)**

**Cause:** No users with rentals overdue by more than 31 days

**Solution:** Check input data or adjust threshold:
```python
# In code, change:
mask = (pd.Timestamp.today() - data['rental_date']) > pd.Timedelta(days=7)  # Test with 7 days
```

---

## 👩‍💻 Author

**Ivana Đuričić**  
Data & UX-focused professional with interest in data-driven solutions

📧 Feel free to connect or provide feedback!

---

## 📜 License

This project is available for portfolio and educational purposes.

---

## 🌟 If You Like This Project

- ⭐ **Star** the repository on GitHub
- 🍴 **Fork** and add your improvements
- 📧 **Share feedback** - always open to discussion!

---

## 📚 Additional Resources

- [Pandas Documentation](https://pandas.pydata.org/docs/)
- [ETL Best Practices](https://www.datacamp.com/tutorial/etl-best-practices)
- [Python pathlib Guide](https://docs.python.org/3/library/pathlib.html)
- [Clean Code in Python](https://realpython.com/python-clean-code/)

