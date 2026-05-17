# Movie Rental Data Warehouse Design

## Project Overview
This project presents a high-level data warehouse design for a movie rental business using the Sakila OLTP database. The goal is to transform the normalized operational database into a dimensional data warehouse model that supports analytical reporting and business decision-making.

## Objectives
- Analyze the OLTP movie rental schema.
- Identify business questions for reporting and analysis.
- Design fact tables and dimension tables.
- Define the grain and measures of each fact table.
- Build a Star Schema data warehouse model.
- Implement a simple ETL process using Python and MySQL.
- Load transformed data from the OLTP database into the data warehouse.

## Source Database
The source database used in this project is the Sakila OLTP database.

Main source tables include:
- rental
- payment
- customer
- film
- inventory
- store
- staff
- address
- city
- country
- category
- film_category
- language

## Data Warehouse Schema
The target data warehouse database is:

```sql
sakila_dw
