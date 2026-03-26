# Shopora - Order Management App

## Overview
This is a simple order management web app built using Streamlit and SQLite.  
It allows admins to manage products and users to place and manage orders.

---

## Features

### Admin Login 

To access admin features:

Username: admin
Password: 1234

### Admin
- Admin login (basic authentication)
- Add products
- View and update product details (price, stock)
- View dashboard (total orders, revenue, most ordered product)
- Update order status (PLACED → PROCESSING → SHIPPED → DELIVERED)

### User login

At this moment there is no user login if we logout as admin, user features will be enabled.

### User
- View products
- Place orders (can select multiple products)
- View order history
- Cancel orders (only if order is in PLACED state)

---

## Tech Used
- Python
- Streamlit
- SQLite

---

## Database Design

There are 3 main tables:

- Products → stores product details like name, price, stock  
- Orders → stores order status and time  
- Order_Items → stores products inside each order  

This design helps in handling multiple products in a single order.

---

## How to Run

1. Install dependencies:
pip install -r requirements.txt

2. Run the app:
streamlit run app.py

---

## Notes
- Stock updates automatically when placing or cancelling orders
- Dashboard excludes cancelled orders
- Order status follows a proper flow
- Basic admin authentication is implemented using session state