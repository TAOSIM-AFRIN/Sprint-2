from db import get_db_connection
import mysql.connector


# ---------- USERS ----------
def get_user_by_username(username):
    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM user WHERE Username = %s", (username,))
    user = cur.fetchone()
    conn.close()
    return user

def get_user_by_id(user_id):
    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM user WHERE UserID = %s", (user_id,))
    user = cur.fetchone()
    conn.close()
    return user

def is_admin(user_id):
    if not user_id:
        return False
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT UserID FROM admin WHERE UserID = %s", (user_id,))
    row = cur.fetchone()
    conn.close()
    return bool(row)

def create_user(username, email, password):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO user (Username, Email, Password) VALUES (%s, %s, %s)",
        (username, email, password)
    )
    conn.commit()
    user_id = cur.lastrowid
    conn.close()
    return user_id

def get_all_users():
    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT UserID, Username, Email FROM user")
    users = cur.fetchall()
    conn.close()
    return users

# ---------- MENU ----------


def get_all_menu_items():
    """Fetch all menu items."""
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True, buffered=True)  # buffered prevents unread result errors
    cursor.execute("SELECT ID, Item, Price, Description, Image FROM menu")
    items = cursor.fetchall()
    cursor.close()
    conn.close()
    return items

def get_menu_item_by_id(item_id):
    """Fetch a single menu item by ID."""
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT ID, Item, Price, Description, Image FROM menu WHERE ID = %s", (item_id,))
    item = cursor.fetchone()
    cursor.close()
    conn.close()
    return item



# ---------- ORDERS ----------
def create_order(user_id, item_id, quantity):
    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)  # ✅ use dictionary cursor

    # Fetch the item name and price from menu
    cur.execute("SELECT Item, Price FROM menu WHERE ID = %s", (item_id,))
    row = cur.fetchone()
    if not row:
        conn.close()
        raise Exception("Menu item not found")

    item_name = row["Item"]   # ✅ get item name
    price = row["Price"]      # ✅ get price

    total = price * quantity

    # Insert order into orders table
    cur.execute(
        "INSERT INTO orders (UserID, Date, Bill) VALUES (%s, NOW(), %s)",
        (user_id, total)
    )
    order_id = cur.lastrowid

    # Insert order items
    cur.execute(
        "INSERT INTO order_item (OrderID, ItemID, Quantity) VALUES (%s, %s, %s)",
        (order_id, item_id, quantity)
    )

    conn.commit()
    conn.close()

    # ✅ Return order ID, item name, and total
    return order_id, item_name, total


def get_order_and_bill_by_id(order_id):
    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT OrderID, Bill, Date FROM orders WHERE OrderID = %s", (order_id,))
    order = cur.fetchone()
    conn.close()
    return order

def update_order_bill(order_id, new_total):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("UPDATE orders SET Bill = %s WHERE OrderID = %s", (new_total, order_id))
    conn.commit()
    conn.close()

def get_order_item_data(order_id):
    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT oi.OrderItemID, oi.Quantity, m.Item, m.Price
        FROM order_item oi
        JOIN menu m ON oi.ItemID = m.ID
        WHERE oi.OrderID = %s
    """, (order_id,))
    items = cur.fetchall()
    conn.close()
    return items

# ---------- FEEDBACK ----------
def submit_feedback(user_id, feedback_text):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO feedback (Feedback, UserID, Date) VALUES (%s, %s, NOW())",
                (feedback_text, user_id))
    conn.commit()
    conn.close()

# ---------- RESERVATIONS ----------
def reserve_table(user_id, date, time):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO reservation (UserID, Date, Time) VALUES (%s, %s, %s)",
        (user_id, date, time)
    )
    conn.commit()
    conn.close()

def cancel_reservation_by_id(reserve_id, user_id):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM reservation WHERE ReserveID = %s AND UserID = %s",
                (reserve_id, user_id))
    conn.commit()
    conn.close()

# ---------- RATINGS ----------
def rate_item(user_id, item_id, point, comment):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO rating (UserID, ItemID, Point, Comment) VALUES (%s, %s, %s, %s)",
        (user_id, item_id, point, comment)
    )
    conn.commit()
    conn.close()
    
# ---------- CONTACT US ----------
def submit_contact(name, email, message):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO contact_us (Name, Email, Message, Date) VALUES (%s, %s, %s, NOW())",
        (name, email, message)
    )
    conn.commit()
    conn.close()


# ---------- DISCOUNTS ----------
def get_discount_by_code(code):
    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT * FROM discounts
        WHERE Code = %s AND CURDATE() BETWEEN StartDate AND EndDate
    """, (code,))
    discount = cur.fetchone()
    conn.close()
    return discount

# ---------- PAYMENTS ----------
def create_payment(order_id, user_id, amount, method):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO payments (OrderID, UserID, Amount, PaymentDate, PaymentMethod) VALUES (%s, %s, %s, NOW(), %s)",
        (order_id, user_id, amount, method)
    )
    conn.commit()
    payment_id = cur.lastrowid
    conn.close()
    return payment_id


# ADD THIS FUNCTION IN models.py
def submit_contact_message(name, email, message):
    connection = mysql.connector.connect(
        host="localhost",
        user="root",          # <-- change if needed
        password="",          # <-- put your MySQL password
        database="restaurant_db"
    )
    cursor = connection.cursor()
    cursor.execute(
        "INSERT INTO contact_messages (name, email, message) VALUES (%s, %s, %s)",
        (name, email, message)
    )
    connection.commit()
    cursor.close()
    connection.close()
