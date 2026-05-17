import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy import text



# Database Connections

# Source OLTP database connection
source_engine = create_engine(
    "mysql+pymysql://root:Alaa%40123456789@127.0.0.1:3306/sakila"
)


# Target data warehouse database connection
target_engine = create_engine(
    "mysql+pymysql://root:Alaa%40123456789@127.0.0.1:3306/sakila_dw"
)

print("Database connections created successfully.")


# Extract and Transform Customer Data

customer_query = """
SELECT
    c.customer_id,
    CONCAT(c.first_name, ' ', c.last_name) AS full_name,
    c.email,
    c.active AS active_status,
    ci.city,
    co.country
FROM customer c
JOIN address a
    ON c.address_id = a.address_id
JOIN city ci
    ON a.city_id = ci.city_id
JOIN country co
    ON ci.country_id = co.country_id;
"""

dim_customer = pd.read_sql(customer_query, source_engine)

print(dim_customer.head())



# Load Dim_Customer

dim_customer.to_sql(
    name="Dim_Customer",
    con=target_engine,
    if_exists="append",
    index=False
)

print("Dim_Customer loaded successfully.")



# Extract, Transform, and Load Dim_Film

film_query = """
SELECT
    f.film_id,
    f.title,
    f.release_year,
    f.rental_duration,
    f.rental_rate,
    f.rating,
    l.name AS language
FROM film f
JOIN language l
    ON f.language_id = l.language_id;
"""

dim_film = pd.read_sql(film_query, source_engine)

print(dim_film.head())

dim_film.to_sql(
    name="Dim_Film",
    con=target_engine,
    if_exists="append",
    index=False
)

print("Dim_Film loaded successfully.")


# Extract, Transform, and Load Dim_Category

category_query = """
SELECT
    category_id,
    name AS category_name
FROM category;
"""

dim_category = pd.read_sql(category_query, source_engine)

print(dim_category.head())

dim_category.to_sql(
    name="Dim_Category",
    con=target_engine,
    if_exists="append",
    index=False
)

print("Dim_Category loaded successfully.")


# Extract, Transform, and Load Dim_Staff

staff_query = """
SELECT
    staff_id,
    CONCAT(first_name, ' ', last_name) AS full_name,
    email,
    active AS active_status
FROM staff;
"""

dim_staff = pd.read_sql(staff_query, source_engine)

print(dim_staff.head())

dim_staff.to_sql(
    name="Dim_Staff",
    con=target_engine,
    if_exists="append",
    index=False
)

print("Dim_Staff loaded successfully.")

# Extract, Transform, and Load Dim_Store

store_query = """
SELECT
    s.store_id,
    CONCAT(st.first_name, ' ', st.last_name) AS store_manager,
    ci.city,
    co.country
FROM store s
JOIN staff st
    ON s.manager_staff_id = st.staff_id
JOIN address a
    ON s.address_id = a.address_id
JOIN city ci
    ON a.city_id = ci.city_id
JOIN country co
    ON ci.country_id = co.country_id;
"""

dim_store = pd.read_sql(store_query, source_engine)

print(dim_store.head())

dim_store.to_sql(
    name="Dim_Store",
    con=target_engine,
    if_exists="append",
    index=False
)

print("Dim_Store loaded successfully.")


# Extract, Transform, and Load Dim_Location

location_query = """
SELECT
    a.address,
    ci.city,
    co.country,
    a.postal_code
FROM address a
JOIN city ci
    ON a.city_id = ci.city_id
JOIN country co
    ON ci.country_id = co.country_id;
"""

dim_location = pd.read_sql(location_query, source_engine)

print(dim_location.head())

dim_location.to_sql(
    name="Dim_Location",
    con=target_engine,
    if_exists="append",
    index=False
)

print("Dim_Location loaded successfully.")


# Create and Load Dim_Date


date_query = """
SELECT DISTINCT DATE(rental_date) AS rental_date
FROM rental;
"""

dates_df = pd.read_sql(date_query, source_engine)

# Convert to datetime
dates_df["rental_date"] = pd.to_datetime(dates_df["rental_date"])

# Create Dim_Date dataframe
dim_date = pd.DataFrame()

dim_date["date_key"] = dates_df["rental_date"].dt.strftime("%Y%m%d")
dim_date["full_date"] = dates_df["rental_date"].dt.date
dim_date["day_num"] = dates_df["rental_date"].dt.day
dim_date["month_num"] = dates_df["rental_date"].dt.month
dim_date["quarter_num"] = dates_df["rental_date"].dt.quarter
dim_date["year_num"] = dates_df["rental_date"].dt.year

# Create season column
def get_season(month):
    if month in [12, 1, 2]:
        return "Winter"
    elif month in [3, 4, 5]:
        return "Spring"
    elif month in [6, 7, 8]:
        return "Summer"
    else:
        return "Autumn"

dim_date["season"] = dim_date["month_num"].apply(get_season)

# Remove duplicate dates
dim_date = dim_date.drop_duplicates(subset=["date_key"])

print(dim_date.head())
with target_engine.begin() as conn:
    conn.execute(text("SET FOREIGN_KEY_CHECKS = 0;"))
    conn.execute(text("DELETE FROM Dim_Date;"))
    conn.execute(text("SET FOREIGN_KEY_CHECKS = 1;"))


# Load into Dim_Date
dim_date.to_sql(
    name="Dim_Date",
    con=target_engine,
    if_exists="append",
    index=False
)

print("Dim_Date loaded successfully.")


# Extract, Transform, and Load Fact_Rental

rental_query = """
SELECT
    1 AS rental_count,
    DATEDIFF(r.return_date, r.rental_date) AS rental_duration,
    CASE
        WHEN DATEDIFF(r.return_date, r.rental_date) > f.rental_duration
        THEN DATEDIFF(r.return_date, r.rental_date) - f.rental_duration
        ELSE 0
    END AS late_return_duration
FROM rental r
JOIN inventory i
    ON r.inventory_id = i.inventory_id
JOIN film f
    ON i.film_id = f.film_id;
"""

fact_rental = pd.read_sql(rental_query, source_engine)

fact_rental["rental_duration"] = fact_rental["rental_duration"].fillna(0)
fact_rental["late_return_duration"] = fact_rental["late_return_duration"].fillna(0)

print(fact_rental.head())

fact_rental.to_sql(
    name="Fact_Rental",
    con=target_engine,
    if_exists="append",
    index=False
)

print("Fact_Rental loaded successfully.")


# Extract, Transform, and Load Fact_Payment

payment_query = """
SELECT
    p.amount AS payment_amount,
    p.amount AS total_revenue
FROM payment p;
"""

fact_payment = pd.read_sql(payment_query, source_engine)

print(fact_payment.head())

fact_payment.to_sql(
    name="Fact_Payment",
    con=target_engine,
    if_exists="append",
    index=False
)

print("Fact_Payment loaded successfully.")



# Extract, Transform, and Load Fact_Inventory_Analysis

inventory_query = """
SELECT
    COUNT(*) AS inventory_count
FROM inventory;
"""

fact_inventory = pd.read_sql(inventory_query, source_engine)

print(fact_inventory.head())

fact_inventory.to_sql(
    name="Fact_Inventory_Analysis",
    con=target_engine,
    if_exists="replace",
    index=False
)

print("Fact_Inventory_Analysis loaded successfully.")