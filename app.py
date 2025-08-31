from flask import Flask, render_template, request, redirect, url_for, session, flash
from models import get_all_menu_items
from flask import session
from models import submit_contact_message   

import bcrypt
from models import *

app = Flask(__name__, template_folder="templates")
app.secret_key = "a_very_secret_key_that_you_should_change"

# ---------- CORE ROUTES ----------
@app.route("/")
def index():
    logged_in = "user_id" in session
    is_admin_user = session.get("is_admin", False)
    return render_template("index.html", logged_in=logged_in, is_admin=is_admin_user)

    menu_items = get_all_menu_items()
    
    # ---- Pass menu items to index.html ----
    return render_template("index.html", 
                           logged_in=logged_in, 
                           is_admin=is_admin_user,
                           menu=menu_items)  # <- added menu here

# ---------- LOGIN ----------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")

    username = request.form.get("username")
    password = request.form.get("password").encode("utf-8")
    user = get_user_by_username(username)

    if user and bcrypt.checkpw(password, user["Password"].encode("utf-8")):
        session["user_id"] = user["UserID"]
        session["username"] = user["Username"]
        session["is_admin"] = is_admin(user["UserID"])
        flash("Login successful!", "success")
        return redirect(url_for("index"))

    flash("Invalid credentials. Try again.", "danger")
    return redirect(url_for("login"))

# -----not showing----


@app.context_processor
def inject_user():
    return dict(logged_in=('user_id' in session))

# ---------- REGISTER ----------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "GET":
        return render_template("register.html")

    username = request.form.get("username")
    email = request.form.get("email")
    password = request.form.get("password")

    # 🔥 ADD THIS: validate fields
    if not username or not email or not password:
        flash("All fields are required.", "danger")
        return redirect(url_for("register"))

    # 🔥 Move encode here after validation
    hashed_pw = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    try:
        user_id = create_user(username, email, hashed_pw)
        session["user_id"] = user_id
        session["username"] = username
        session["is_admin"] = is_admin(user_id)
        flash("Registration successful!", "success")
        return redirect(url_for("user_dashboard"))
    except Exception as e:
        flash(f"Registration failed: {e}", "danger")
        return redirect(url_for("register"))


# -------MENU-----
@app.route("/menu")
def menu():
    menu_items = get_all_menu_items()
    return render_template("menu.html", menu=menu_items)

@app.route("/menu-content")
def menu_content():
    menu_items = get_all_menu_items()
    return render_template("menu_content.html", menu=menu_items)  # only partial HTML


# ---------- LOGOUT ----------
@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("index"))




# ---------- DASHBOARDS ----------
@app.route("/user_dashboard")
def user_dashboard():
    if "user_id" not in session:
        return redirect(url_for("login"))
    user_data = get_user_by_id(session["user_id"])
    return render_template("user_dashboard.html", username=user_data["Username"])

@app.route("/admin_dashboard")
def admin_dashboard():
    if "user_id" not in session or not session.get("is_admin"):
        return redirect(url_for("login"))
    users = get_all_users()
    return render_template("admin.html", users=users)

# ---------- ADMIN ADD USER ----------
@app.route("/admin/add_user", methods=["GET", "POST"])
def add_user_admin():
    if "user_id" not in session or not session.get("is_admin"):
        return redirect(url_for("login"))

    if request.method == "GET":
        return render_template("add_user.html")

    username = request.form.get("username")
    password = request.form.get("password").encode("utf-8")
    email = request.form.get("email")
    hashed_pw = bcrypt.hashpw(password, bcrypt.gensalt()).decode("utf-8")

    try:
        create_user(username, email, hashed_pw)
        flash("User added successfully!", "success")
    except Exception as e:
        flash(f"Error: {e}", "danger")
    return redirect(url_for("admin_dashboard"))

# ---------- CREATE ORDER ----------
@app.route("/order", methods=["GET", "POST"])
def create_order_route():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "GET":
        menu = get_all_menu_items()
        return render_template("order.html", menu=menu)

    user_id = session["user_id"]
    item_id = int(request.form.get("item_id"))
    quantity = int(request.form.get("quantity"))

    # ✅ Get all three return values from create_order
    order_id, item_name, total = create_order(user_id, item_id, quantity)

    flash(f"Order {order_id} for {item_name} created successfully. Total: ${total}", "success")
    return redirect(url_for("index"))


# ---------- FEEDBACK ----------
@app.route("/feedback", methods=["GET", "POST"])
def submit_feedback_route():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "GET":
        return render_template("feedback.html")

    feedback_text = request.form.get("feedback")
    if not feedback_text.strip():
        flash("Feedback cannot be empty.", "warning")
        return redirect(url_for("feedback"))

    try:
        submit_feedback(session["user_id"], feedback_text)
        flash("Feedback submitted successfully!", "success")
    except Exception as e:
        flash(f"Error: {e}", "danger")
    return redirect(url_for("index"))

# ---------- RESERVATIONS ----------
@app.route("/reserve", methods=["GET", "POST"])
def reserve_table_route():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "GET":
        return render_template("reservation.html")

    reservation_date = request.form.get("date")
    reservation_time = request.form.get("time")

    if not reservation_date or not reservation_time:
        flash("Please provide both date and time.", "warning")
        return redirect(url_for("reserve_table_route"))

    try:
        reserve_table(session["user_id"], reservation_date, reservation_time)
        flash("Reservation confirmed!", "success")
    except Exception as e:
        flash(f"Error: {e}", "danger")
    return redirect(url_for("index"))

@app.route("/cancel_reservation/<int:reserve_id>")
def cancel_reservation_route(reserve_id):
    if "user_id" not in session:
        return redirect(url_for("login"))
    try:
        cancel_reservation_by_id(reserve_id, session["user_id"])
        flash("Reservation cancelled!", "info")
    except Exception as e:
        flash(f"Error: {e}", "danger")
    return redirect(url_for("index"))

# ---------- RATINGS ----------
@app.route("/rate", methods=["GET", "POST"])
def rate_item_route():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "GET":
        menu = get_all_menu_items()
        return render_template("rating.html", menu=menu)

    item_id = int(request.form.get("item_id"))
    point = int(request.form.get("point"))
    comment = request.form.get("comment")

    try:
        rate_item(session["user_id"], item_id, point, comment)
        flash("Rating submitted!", "success")
    except Exception as e:
        flash(f"Error: {e}", "danger")
    return redirect(url_for("index"))


# ----------CONTACT US---------
@app.route("/contact")
def contact_us():
    return render_template("contact.html")


# ADD THIS ROUTE IN app.py
@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        message = request.form['message']

        submit_contact_message(name, email, message)
        flash("Your message has been sent successfully!", "success")
        return redirect(url_for('contact'))

    return render_template('contact.html')


if __name__ == "__main__":
    app.run(debug=True)
