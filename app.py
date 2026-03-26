import streamlit as st
import sqlite3

# --- Page Config ---
st.set_page_config(page_title="Shopora", layout="centered")

# --- Title ---
st.title("🛍️ Shopora")
st.subheader("Smart Order Management System")

# --- DB Connection ---
conn = sqlite3.connect("shopora.db", check_same_thread=False)
cursor = conn.cursor()

# --- Create Tables ---
cursor.execute("""
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    price REAL,
    stock INTEGER
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    status TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS order_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER,
    product_id INTEGER,
    quantity INTEGER
)
""")

conn.commit()

# --- LOGIN SYSTEM ---
st.sidebar.title("Login")

username = st.sidebar.text_input("Username")
password = st.sidebar.text_input("Password", type="password")

login_button = st.sidebar.button("Login")

ADMIN_USER = "admin"
ADMIN_PASS = "1234"

role = None

if login_button:
    if username == ADMIN_USER and password == ADMIN_PASS:
        st.session_state["role"] = "Admin"
    else:
        st.session_state["role"] = "User"

if "role" in st.session_state:
    role = st.session_state["role"]

if role is None:
    role = "User"

# ================= ADMIN =================
if role == "Admin":

    if st.button("Logout"):
        st.session_state["role"] = "User"
        st.rerun()

    st.success("Logged in as Admin")

    # Add Product
    st.header("➕ Add Product")

    name = st.text_input("Product Name")
    price = st.number_input("Price", min_value=0.0)
    stock = st.number_input("Stock", min_value=0)

    if st.button("Add Product"):
        if name:
            cursor.execute(
                "INSERT INTO products (name, price, stock) VALUES (?, ?, ?)",
                (name, price, stock)
            )
            conn.commit()
            st.success("Product added!")
            st.rerun()

    # View Products
    st.header("📦 Current Products")

    cursor.execute("SELECT id, name, price, stock FROM products")
    products = cursor.fetchall()

    for prod in products:
        prod_id, pname, pprice, pstock = prod

        st.write(f"{pname} — ${pprice} — Stock: {pstock}")

        new_price = st.number_input("New Price", value=pprice, key=f"p{prod_id}")
        new_stock = st.number_input("New Stock", value=pstock, key=f"s{prod_id}")

        if st.button("Update", key=f"u{prod_id}"):
            cursor.execute(
                "UPDATE products SET price = ?, stock = ? WHERE id = ?",
                (new_price, new_stock, prod_id)
            )
            conn.commit()
            st.success("Updated!")
            st.rerun()

    # Dashboard
    st.header("📊 Dashboard")

    cursor.execute("SELECT COUNT(*) FROM orders WHERE status != 'CANCELLED'")
    total_orders = cursor.fetchone()[0]

    cursor.execute("""
    SELECT SUM(order_items.quantity * products.price)
    FROM order_items
    JOIN products ON order_items.product_id = products.id
    JOIN orders ON order_items.order_id = orders.id
    WHERE orders.status != 'CANCELLED'
    """)
    revenue = cursor.fetchone()[0]

    cursor.execute("""
    SELECT products.name, SUM(order_items.quantity)
    FROM order_items
    JOIN products ON order_items.product_id = products.id
    JOIN orders ON order_items.order_id = orders.id
    WHERE orders.status != 'CANCELLED'
    GROUP BY products.name
    ORDER BY SUM(order_items.quantity) DESC
    LIMIT 1
    """)
    top_product = cursor.fetchone()

    st.write(f"Total Orders: {total_orders}")
    st.write(f"Revenue: ${revenue if revenue else 0}")

    if top_product:
        st.write(f"Top Product: {top_product[0]}")
    else:
        st.write("No data")

    # Manage Orders
    st.header("📦 Manage Orders")

    cursor.execute("SELECT id, status FROM orders")
    orders = cursor.fetchall()

    for order in orders:
        order_id, status = order

        st.write(f"Order {order_id} — {status}")

        if status == "PLACED":
            if st.button("Move to PROCESSING", key=f"proc_{order_id}"):
                cursor.execute(
                    "UPDATE orders SET status = 'PROCESSING' WHERE id = ?",
                    (order_id,)
                )
                conn.commit()
                st.rerun()

        elif status == "PROCESSING":
            if st.button("Move to SHIPPED", key=f"ship_{order_id}"):
                cursor.execute(
                    "UPDATE orders SET status = 'SHIPPED' WHERE id = ?",
                    (order_id,)
                )
                conn.commit()
                st.rerun()

        elif status == "SHIPPED":
            if st.button("Move to DELIVERED", key=f"del_{order_id}"):
                cursor.execute(
                    "UPDATE orders SET status = 'DELIVERED' WHERE id = ?",
                    (order_id,)
                )
                conn.commit()
                st.rerun()

# ================= USER =================
if role == "User":

    st.header("🛒 Place Order")

    cursor.execute("SELECT id, name, price, stock FROM products")
    products = cursor.fetchall()

    product_dict = {f"{p[1]} (Stock: {p[3]})": p for p in products}

    selected_products = st.multiselect("Select Products", list(product_dict.keys()))

    quantities = {}

    for product_name in selected_products:
        prod = product_dict[product_name]
        prod_id, pname, pprice, pstock = prod

        qty = st.number_input(
            f"Quantity for {pname}",
            min_value=1,
            max_value=pstock,
            key=f"q{prod_id}"
        )

        quantities[prod_id] = qty

    if st.button("Place Order"):
        if selected_products:
            cursor.execute("INSERT INTO orders (status) VALUES ('PLACED')")
            order_id = cursor.lastrowid

            for product_name in selected_products:
                prod = product_dict[product_name]
                prod_id, pname, pprice, pstock = prod
                qty = quantities[prod_id]

                cursor.execute(
                    "INSERT INTO order_items (order_id, product_id, quantity) VALUES (?, ?, ?)",
                    (order_id, prod_id, qty)
                )

                cursor.execute(
                    "UPDATE products SET stock = stock - ? WHERE id = ?",
                    (qty, prod_id)
                )

            conn.commit()
            st.success("Order placed!")
            st.rerun()

    # Order History
    st.header("📜 Order History")

    cursor.execute("SELECT id, status, created_at FROM orders")
    orders = cursor.fetchall()

    for order in orders:
        order_id, status, created_at = order

        st.write(f"Order {order_id} — {status} — {created_at}")

        cursor.execute("""
        SELECT products.name, order_items.quantity
        FROM order_items
        JOIN products ON order_items.product_id = products.id
        WHERE order_items.order_id = ?
        """, (order_id,))
        items = cursor.fetchall()

        for item in items:
            st.write(f"- {item[0]} x {item[1]}")

        if status == "PLACED":
            if st.button("Cancel", key=f"c{order_id}"):

                cursor.execute(
                    "UPDATE orders SET status = 'CANCELLED' WHERE id = ?",
                    (order_id,)
                )

                cursor.execute("""
                SELECT product_id, quantity
                FROM order_items
                WHERE order_id = ?
                """, (order_id,))
                data = cursor.fetchall()

                for d in data:
                    pid, qty = d
                    cursor.execute(
                        "UPDATE products SET stock = stock + ? WHERE id = ?",
                        (qty, pid)
                    )

                conn.commit()
                st.warning("Cancelled")
                st.rerun()