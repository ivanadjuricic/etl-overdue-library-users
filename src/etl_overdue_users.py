"""
In this file, we perform an ETL process where we merge multiple datasets
to enhance reporting capabilities.

We enrich the user rentals dataset by adding new columns for book title
and author. These values are extracted from a CSV file and merged into
the users_rentals dataset (users_rentals.xlsx).

After matching records using book IDs, we remove the 'rental_book_id'
column, as it is only needed internally for data joining and not for
reporting purposes.

Finally, we generate a new output file (overdue_users.xlsx) that includes
the additional book metadata (title and author).

This process improves the functionality of reports used by the finance
department, allowing them to quickly inform users which books they have
rented in case they forget and request this information.
"""

import pandas as pd
from pathlib import Path

# Define project paths
BASE_DIR = Path(__file__).parent.parent  # Root of the project
RAW_DATA_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DATA_DIR = BASE_DIR / "data" / "processed"

# Input files
USER_RENTALS_FILE = RAW_DATA_DIR / "users_rentals.xlsx"
BOOKS_FILE = RAW_DATA_DIR / "books.csv"

# Output file
OUTPUT_FILE = PROCESSED_DATA_DIR / "overdue_users.xlsx"

# EXTRACT: Load user rental data from Excel
def extract_user_data(file_name):
    return pd.read_excel(file_name)

# TRANSFORM: Filter users who have overdue rentals (more than 31 days)
def filter_users(data):
    mask = (pd.Timestamp.today() - data['rental_date']) > pd.Timedelta(days=31)
    return data[mask]

# TRANSFORM: Sort records by rental date (oldest first)
def sort_data(data):
    return data.sort_values(by='rental_date', ascending=True)

# TRANSFORM: Add a column that calculates the number of overdue days
def add_new_column(data):
    data["overdue_days"] = (pd.Timestamp.today() - data['rental_date']).dt.days - 31
    return data

# TRANSFORM: Remove unnecessary personal columns for reporting
def remove_columns(data):
    data = data.drop(['address', 'gender', 'city', 'active'], axis=1)
    return data

# EXTRACT: Load book metadata from CSV
def extract_books_data(file_name):
    return pd.read_csv(file_name)

# TRANSFORM: Merge user rentals with book metadata (title and author)
def merge_with_books_data(user_data):

    # Load books dataset from CSV
    book_data = extract_books_data(BOOKS_FILE)

    # Initialize new columns for book title and author
    user_data["rental_book_name"] = None
    user_data["rental_book_author"] = None

    # Iterate through each user rental record
    for i, row in user_data.iterrows():

        # Match book ID from rentals with ID from books dataset
        book_row = book_data[book_data["id"] == row["rental_book_id"]]

        # If a matching book is found, populate title and author
        if not book_row.empty:
            user_data.loc[i, "rental_book_name"] = book_row["title"].values[0]
            user_data.loc[i, "rental_book_author"] = book_row["author"].values[0]

    # Remove internal ID column after merge (not needed in final report)
    user_data.drop("rental_book_id", axis=1, inplace=True)

    return user_data

# LOAD: Save final dataset to Excel
def load_data(data, output_file):
    # Ensure output directory exists
    output_file.parent.mkdir(parents=True, exist_ok=True)
    data.to_excel(output_file, index=False)

# ETL PIPELINE EXECUTION
if __name__ == "__main__":
    df = (
        extract_user_data(USER_RENTALS_FILE)
        .pipe(filter_users)
        .pipe(add_new_column)
        .pipe(remove_columns)
        .pipe(sort_data)
        .pipe(merge_with_books_data)
    )

    load_data(df, OUTPUT_FILE)
    print(f"✅ ETL process completed successfully!")
    print(f"📊 Output file saved to: {OUTPUT_FILE}")
