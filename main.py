"""
SQL Joins and Subqueries Lab
----------------------------
Northwind CRM database analysis using JOINs, subqueries, and aggregations.
"""

import sqlite3
import pandas as pd

# Connect to the database
conn = sqlite3.connect('data.sqlite')

# Inspect schema
schema = pd.read_sql("SELECT * FROM sqlite_master", conn)
print("=== Database Schema ===")
print(schema)

# ── Part 1: Join and Filter ────────────────────────────────────────────────────

# Step 1 – Employees in Boston
df_boston = pd.read_sql("""
    SELECT firstName, lastName
    FROM employees e
    INNER JOIN offices o
        ON e.officeCode = o.officeCode
    WHERE city = 'Boston'
""", conn)
print("\n=== Step 1: Boston Employees ===")
print(df_boston)

# Step 2 – Offices with zero employees
df_zero_emp = pd.read_sql("""
    SELECT o.*
    FROM offices o
    LEFT JOIN employees e
        ON o.officeCode = e.officeCode
    WHERE employeeNumber IS NULL
""", conn)
print("\n=== Step 2: Offices with Zero Employees ===")
print(df_zero_emp)

# ── Part 2: Type of Join ───────────────────────────────────────────────────────

# Step 3 – All employees with their office city and state
# SQLite does not support FULL OUTER JOIN — simulate with LEFT JOIN + UNION
df_employee = pd.read_sql("""
    SELECT e.firstName, e.lastName, o.city, o.state
    FROM employees e
    LEFT JOIN offices o
        ON e.officeCode = o.officeCode

    UNION

    SELECT e.firstName, e.lastName, o.city, o.state
    FROM offices o
    LEFT JOIN employees e
        ON o.officeCode = e.officeCode

    ORDER BY firstName, lastName
""", conn)
print("\n=== Step 3: All Employees with Office Location ===")
print(df_employee)

# Step 4 – Customers who have never placed an order
df_contacts = pd.read_sql("""
    SELECT contactFirstName, contactLastName, phone, salesRepEmployeeNumber
    FROM customers c
    LEFT JOIN orders o
        ON c.customerNumber = o.customerNumber
    WHERE o.customerNumber IS NULL
    ORDER BY c.contactLastName
""", conn)
print("\n=== Step 4: Customers with No Orders ===")
print(df_contacts)

# ── Part 3: Built-in Function ─────────────────────────────────────────────────

# Step 5 – Customer payments sorted by amount (descending)
df_payment = pd.read_sql("""
    SELECT c.contactFirstName, c.contactLastName, p.amount, p.paymentDate
    FROM customers c
    INNER JOIN payments p
        ON c.customerNumber = p.customerNumber
    ORDER BY CAST(p.amount AS FLOAT) DESC
""", conn)
print("\n=== Step 5: Customer Payments (Descending) ===")
print(df_payment)

# ── Part 4: Joining and Grouping ──────────────────────────────────────────────

# Step 6 – Employees whose customers have avg credit limit > $90k
df_credit = pd.read_sql("""
    SELECT e.employeeNumber, e.firstName, e.lastName,
           COUNT(c.customerNumber) AS customers
    FROM employees e
    INNER JOIN customers c
        ON e.employeeNumber = c.salesRepEmployeeNumber
    GROUP BY e.employeeNumber
    HAVING AVG(c.creditLimit) > 90000
    ORDER BY customers DESC
""", conn)
print("\n=== Step 6: Top Sales Reps by Avg Credit Limit ===")
print(df_credit)

# Step 7 – Top-selling products by total units ordered
df_product_sold = pd.read_sql("""
    SELECT p.productName,
           COUNT(o.orderNumber) AS numorders,
           SUM(o.quantityOrdered)  AS totalunits
    FROM products p
    INNER JOIN orderdetails o
        ON p.productCode = o.productCode
    GROUP BY p.productName
    ORDER BY totalunits DESC
""", conn)
print("\n=== Step 7: Top Selling Products ===")
print(df_product_sold)

# ── Part 5: Multiple Joins ─────────────────────────────────────────────────────

# Step 8 – Number of unique customers per product
df_total_customers = pd.read_sql("""
    SELECT p.productName, p.productCode,
           COUNT(DISTINCT o.customerNumber) AS numpurchasers
    FROM products p
    INNER JOIN orderdetails od
        ON p.productCode = od.productCode
    INNER JOIN orders o
        ON od.orderNumber = o.orderNumber
    GROUP BY p.productCode, p.productName
    ORDER BY numpurchasers DESC
""", conn)
print("\n=== Step 8: Unique Customers per Product ===")
print(df_total_customers)

# Step 9 – Customer count per office
df_customers = pd.read_sql("""
    SELECT COUNT(c.salesRepEmployeeNumber) AS n_customers,
           e.officeCode,
           o.city
    FROM customers c
    INNER JOIN employees e
        ON c.salesRepEmployeeNumber = e.employeeNumber
    INNER JOIN offices o
        ON e.officeCode = o.officeCode
    GROUP BY e.officeCode
""", conn)
print("\n=== Step 9: Customers per Office ===")
print(df_customers)

# ── Part 6: Subquery / CTE ────────────────────────────────────────────────────

# Step 10 – Employees who sold products ordered by fewer than 20 customers
df_under_20 = pd.read_sql("""
    WITH low_reach_products AS (
        SELECT p.productCode
        FROM products p
        INNER JOIN orderdetails od
            ON p.productCode = od.productCode
        INNER JOIN orders o
            ON od.orderNumber = o.orderNumber
        GROUP BY p.productCode
        HAVING COUNT(DISTINCT o.customerNumber) < 20
    )
    SELECT DISTINCT e.employeeNumber, e.firstName, e.lastName,
                    o.city, e.officeCode
    FROM employees e
    INNER JOIN customers c
        ON e.employeeNumber = c.salesRepEmployeeNumber
    INNER JOIN orders ord
        ON c.customerNumber = ord.customerNumber
    INNER JOIN orderdetails od
        ON ord.orderNumber = od.orderNumber
    INNER JOIN offices o
        ON e.officeCode = o.officeCode
    WHERE od.productCode IN (SELECT productCode FROM low_reach_products)
""", conn)
print("\n=== Step 10: Employees Who Sold Low-Reach Products ===")
print(df_under_20)

# ── Close connection ──────────────────────────────────────────────────────────
conn.close()
print("\nConnection closed.")
