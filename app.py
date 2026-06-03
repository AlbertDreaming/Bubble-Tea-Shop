from datetime import timedelta
from flask import Flask, render_template, request, redirect, url_for, session, abort, flash
from functools import wraps
import os
import uuid
from werkzeug.utils import secure_filename

from init_db import init_db
from models import (
    create_user,
    verify_user,
    get_user_by_id,
    update_user,
    update_user_by_admin,
    create_user_by_admin,
    change_user_password,
    get_connection,
    get_all_categories,
    get_all_drinks,
    get_all_drinks_admin,
    get_drinks_by_category,
    get_drink_by_id,
    get_options_by_drink,
    add_to_cart,
    get_cart_items,
    update_cart_item,
    remove_cart_item,
    clear_cart,
    get_cart_total,
    get_cart_count,
    create_order_from_cart,
    get_vip_progress,
    get_active_offers_for_user,
    get_offer_by_code,
    calculate_discount,
    user_can_use_offer,
    get_orders_by_user,
    get_all_users,
    get_all_orders,
    get_order_by_id,
    get_order_items,
    update_order_status,
    create_drink,
    update_drink,
    create_drink_option,
    update_drink_option,
    delete_drink_option,
    delete_drink,
    toggle_drink_availability,
    toggle_user_active,
    create_user_note,
    get_user_notes,
    get_todays_sales,
    get_todays_sales_quantity,
    get_pending_orders_count,
    get_user_count
    
)

app = Flask(__name__)
app.secret_key = "replace_with_secure_secret_key"
app.permanent_session_lifetime = timedelta(days=7)

UPLOAD_FOLDER = os.path.join(app.root_path, "static", "images")
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Ensure the database is initialized before handling requests
init_db()


# -------------------------------------------------
# Helpers
# -------------------------------------------------

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated_function


def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))

        user = get_user_by_id(session["user_id"])
        # Check both role field (new) and is_admin field (legacy) for backward compatibility
        if not user:
            abort(403)

        is_admin = False
        if "role" in user.keys():
            is_admin = user["role"] == "admin"
        elif "is_admin" in user.keys():
            is_admin = user["is_admin"] == 1

        if not is_admin:
            abort(403)

        return f(*args, **kwargs)
    return decorated_function


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.context_processor
def inject_globals():
    if "user_id" in session:
        return {
            "current_user": get_user_by_id(session["user_id"]),
            "cart_count": get_cart_count(session["user_id"])
        }
    return {
        "current_user": None,
        "cart_count": 0
    }


# -------------------------------------------------
# Error Handlers
# -------------------------------------------------

@app.errorhandler(404)
def page_not_found(e):
    return render_template("errors/404.html"), 404


# -------------------------------------------------
# Home
# -------------------------------------------------

@app.route("/")
def index():
    categories = get_all_categories()
    drinks = get_all_drinks()
    return render_template("index.html", categories=categories, drinks=drinks)


# -------------------------------------------------
# Authentication
# -------------------------------------------------

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]

        success = create_user(username, email, password)
        if success:
            return redirect(url_for("login"))
        else:
            return render_template("auth/register.html", error="Username or email already exists")

    return render_template("auth/register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        remember_me = request.form.get("remember_me") == "on"

        user = verify_user(username, password)
        if user:
            session["user_id"] = user["id"]
            session.permanent = remember_me
            flash(f"Welcome back, {user['username']}!", "success")
            return redirect(url_for("index"))
        else:
            flash("Invalid username or password.", "danger")
            return render_template("auth/login.html", error="Invalid username or password")

    return render_template("auth/login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out successfully.", "info")
    return redirect(url_for("index"))


@app.route("/dashboard")
@login_required
def dashboard():
    orders = get_orders_by_user(session["user_id"])
    notes = get_user_notes(session["user_id"])

    return render_template(
        "account/dashboard.html",
        orders=orders,
        notes=notes
    )


@app.route("/notes/new", methods=["GET", "POST"])
@login_required
def post_note():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        content = request.form.get("content", "").strip()

        if not title or not content:
            flash("Please provide both a title and note content.", "warning")
            return render_template("account/post_note.html")

        create_user_note(session["user_id"], title, content)
        flash("Your note has been saved successfully.", "success")
        return redirect(url_for("dashboard"))

    return render_template("account/post_note.html")


# -------------------------------------------------
# Account
# -------------------------------------------------

@app.route("/account")
@login_required
def account():
    return render_template("account/account.html")


@app.route("/account/edit", methods=["GET", "POST"])
@login_required
def edit_account():
    user = get_user_by_id(session["user_id"])

    if request.method == "POST":
        username = request.form["username"]
        email = request.form["email"]
        phone = request.form.get("phone", "").strip() or None
        address = request.form.get("address", "").strip() or None

        success = update_user(session["user_id"], username, email, phone, address)
        if success:
            return redirect(url_for("account"))
        else:
            return render_template("account/edit_account.html", error="Username or email already exists", current_user=user)

    return render_template("account/edit_account.html", current_user=user)


@app.route("/account/change-password", methods=["GET", "POST"])
@login_required
def change_password():
    if request.method == "POST":
        current_password = request.form["current_password"]
        new_password = request.form["new_password"]
        confirm_password = request.form["confirm_password"]

        if new_password != confirm_password:
            return render_template("account/change_password.html", error="Passwords do not match")

        success = change_user_password(session["user_id"], current_password, new_password)
        if success:
            return redirect(url_for("account"))
        else:
            return render_template("account/change_password.html", error="Current password is incorrect")

    return render_template("account/change_password.html")


@app.route("/vip")
@login_required
def vip():
    vip_progress = get_vip_progress(session["user_id"])
    offers = get_active_offers_for_user(session["user_id"])

    return render_template(
        "account/vip.html",
        vip_progress=vip_progress,
        offers=offers
    )


# -------------------------------------------------
# Admin
# -------------------------------------------------

@app.route("/admin")
@admin_required
def admin_dashboard():
    todays_sales = get_todays_sales()
    todays_sales_quantity = get_todays_sales_quantity()
    user_count = get_user_count()
    pending_orders = get_pending_orders_count()

    return render_template(
        "admin/admin_dashboard.html",
        todays_sales=todays_sales,
        todays_sales_quantity=todays_sales_quantity,
        user_count=user_count,
        pending_orders=pending_orders
    )


@app.route("/admin/drinks")
@admin_required
def admin_drinks():
    drinks = get_all_drinks_admin()
    return render_template("admin/admin_drinks.html", drinks=drinks)


@app.route("/admin/drink", methods=["GET", "POST"])
@app.route("/admin/drink/<int:drink_id>", methods=["GET", "POST"])
@admin_required
def admin_drink_form(drink_id=None):
    drink = get_drink_by_id(drink_id) if drink_id else None
    categories = get_all_categories()
    options = get_options_by_drink(drink_id) if drink_id else []

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        description = request.form.get("description", "").strip()
        price = float(request.form.get("price", 0))
        category_id = int(request.form.get("category_id"))
        submitted_image_url = request.form.get("image_url", "").strip()
        uploaded_image = request.files.get("image_file")
        is_available = 1 if request.form.get("is_available") == "1" else 0

        image_url = submitted_image_url
        if uploaded_image and uploaded_image.filename:
            filename = secure_filename(uploaded_image.filename)
            if not allowed_file(filename):
                flash("Unsupported image type. Please upload png, jpg, jpeg, gif, or webp.", "danger")
                return render_template("admin/admin_drink_form.html", drink=drink, categories=categories, options=options)

            extension = os.path.splitext(filename)[1].lower()
            unique_name = f"{uuid.uuid4().hex}{extension}"
            os.makedirs(UPLOAD_FOLDER, exist_ok=True)
            upload_path = os.path.join(UPLOAD_FOLDER, unique_name)
            uploaded_image.save(upload_path)
            image_url = f"images/{unique_name}"
        else:
            if drink_id and drink:
                image_url = submitted_image_url or drink.image_url or ""
            else:
                image_url = submitted_image_url

        if drink_id:
            update_drink(drink_id, category_id, name, description, price, image_url, is_available)
        else:
            drink_id = create_drink(category_id, name, description, price, image_url, is_available)

        deleted_option_ids = request.form.getlist("deleted_option_ids[]")
        for option_id in deleted_option_ids:
            delete_drink_option(option_id)

        existing_option_ids = request.form.getlist("existing_option_id[]")
        existing_option_names = request.form.getlist("existing_option_name[]")
        existing_option_prices = request.form.getlist("existing_option_price[]")

        for idx, option_id in enumerate(existing_option_ids):
            option_name = existing_option_names[idx].strip() if idx < len(existing_option_names) else ""
            try:
                extra_price = float(existing_option_prices[idx]) if idx < len(existing_option_prices) and existing_option_prices[idx] else 0
            except ValueError:
                extra_price = 0

            if option_name:
                update_drink_option(option_id, option_name, extra_price)
            else:
                delete_drink_option(option_id)

        new_option_types = request.form.getlist("new_option_type[]")
        new_option_names = request.form.getlist("new_option_name[]")
        new_option_prices = request.form.getlist("new_option_price[]")

        for idx, option_type in enumerate(new_option_types):
            option_name = new_option_names[idx].strip() if idx < len(new_option_names) else ""
            if not option_name:
                continue

            try:
                extra_price = float(new_option_prices[idx]) if idx < len(new_option_prices) and new_option_prices[idx] else 0
            except ValueError:
                extra_price = 0

            create_drink_option(drink_id, option_name, option_type, extra_price)

        return redirect(url_for("admin_drinks"))

    return render_template("admin/admin_drink_form.html", drink=drink, categories=categories, options=options)


@app.route("/admin/drink/<int:drink_id>/disable")
@admin_required
def admin_drink_disable(drink_id):
    toggle_drink_availability(drink_id)
    return redirect(url_for("admin_drinks"))


@app.route("/admin/drink/<int:drink_id>/delete", methods=["POST"])
@admin_required
def admin_drink_delete(drink_id):
    drink = get_drink_by_id(drink_id)
    if not drink:
        abort(404)

    delete_drink(drink_id)
    flash("Drink has been deleted.", "success")
    return redirect(url_for("admin_drinks"))


@app.route("/admin/users")
@admin_required
def admin_users():
    users = get_all_users()
    return render_template("admin/admin_users.html", users=users)


@app.route("/admin/user/<int:user_id>/edit", methods=["GET", "POST"])
@admin_required
def admin_user_edit(user_id):
    user = get_user_by_id(user_id)

    if not user:
        abort(404)

    if request.method == "POST":
        username = request.form["username"]
        email = request.form["email"]
        phone = request.form.get("phone", "").strip() or None
        address = request.form.get("address", "").strip() or None
        role = request.form["role"]
        vip_points = int(request.form.get("vip_points", 0))
        vip_tier = request.form["vip_tier"]
        is_active = 1 if request.form.get("is_active") else 0
        password = request.form.get("password", "").strip()

        # Update user info
        success = update_user_by_admin(
            user_id=user_id,
            username=username,
            email=email,
            phone=phone,
            address=address,
            role=role,
            vip_points=vip_points,
            vip_tier=vip_tier,
            is_active=is_active
        )

        # Update password if provided
        if password:
            from werkzeug.security import generate_password_hash
            conn = get_connection()
            cursor = conn.cursor()
            hashed_password = generate_password_hash(password)
            cursor.execute("UPDATE users SET password = ? WHERE id = ?", (hashed_password, user_id))
            conn.commit()
            conn.close()

        if success:
            flash("User updated successfully.", "success")
            return redirect(url_for("admin_users"))
        else:
            flash("Username or email already exists.", "danger")

    return render_template(
        "admin/admin_user_form.html",
        user=user
    )

@app.route("/admin/user/create", methods=["GET", "POST"])
@admin_required
def admin_user_create():
    if request.method == "POST":
        username = request.form["username"]
        email = request.form["email"]
        phone = request.form.get("phone", "").strip() or None
        address = request.form.get("address", "").strip() or None
        role = request.form["role"]
        vip_points = int(request.form.get("vip_points", 0))
        vip_tier = request.form["vip_tier"]
        is_active = 1 if request.form.get("is_active") else 0
        password = request.form["password"]

        success = create_user_by_admin(
            username=username,
            email=email,
            phone=phone,
            address=address,
            role=role,
            vip_points=vip_points,
            vip_tier=vip_tier,
            is_active=is_active,
            password=password
        )

        if success:
            flash("Account created successfully.", "success")
            return redirect(url_for("admin_users"))
        else:
            flash("Username or email already exists.", "danger")

    return render_template(
        "admin/admin_user_form.html",
        user=None
    )

@app.route("/admin/user/<int:user_id>/disable")
@admin_required
def admin_user_disable(user_id):
    toggle_user_active(user_id)
    flash("User status updated successfully.", "success")
    return redirect(url_for("admin_users"))


@app.route("/admin/orders")
@admin_required
def admin_orders():
    orders = get_all_orders()
    return render_template("admin/admin_orders.html", orders=orders)


@app.route("/admin/order/<int:order_id>")
@admin_required
def admin_order_detail(order_id):
    order = get_order_by_id(order_id)
    if not order:
        abort(404)
    items = get_order_items(order_id)
    return render_template("order/confirmation.html", order=order, items=items)


@app.route("/admin/order/<int:order_id>/confirm", methods=["POST"])
@admin_required
def admin_confirm_order(order_id):
    order = get_order_by_id(order_id)

    if not order:
        abort(404)

    current_status = order["status"]

    if current_status == "Pending":
        new_status = "Preparing"
    elif current_status == "Preparing":
        new_status = "Ready for Collection"
    elif current_status == "Ready for Collection":
        new_status = "Completed"
    else:
        flash("This order cannot be updated further.", "warning")
        return redirect(url_for("admin_orders"))

    update_order_status(order_id, new_status)
    flash(f"Order #{order_id} updated to {new_status}.", "success")

    return redirect(url_for("admin_orders"))


# -------------------------------------------------
# Menu & Drinks
# -------------------------------------------------

@app.route("/menu")
def menu():
    category_id = request.args.get("category")
    categories = get_all_categories()

    if category_id:
        drinks = get_drinks_by_category(category_id)
    else:
        drinks = get_all_drinks()

    return render_template(
        "drink/menu.html",
        categories=categories,
        drinks=drinks,
        selected_category=category_id
    )


@app.route("/drink/<int:drink_id>")
def drink_detail(drink_id):
    drink = get_drink_by_id(drink_id)
    if not drink:
        abort(404)

    options = get_options_by_drink(drink_id)
    return render_template(
        "drink/drink_detail.html",
        drink=drink,
        options=options
    )


# -------------------------------------------------
# Cart
# -------------------------------------------------

@app.route("/cart")
@login_required
def cart():
    items = get_cart_items(session["user_id"])
    total = get_cart_total(session["user_id"])
    return render_template("order/cart.html", items=items, total=total)


@app.route("/cart/add", methods=["POST"])
@login_required
def add_cart():
    drink_id = int(request.form["drink_id"])
    quantity = int(request.form["quantity"])

    sweetness = request.form.get("sweetness", "Regular Sugar")
    ice = request.form.get("ice", "Regular Ice")
    size = request.form.get("size", "")
    toppings = request.form.getlist("toppings")
    order_note = request.form.get("order_note", "").strip()

    selected_options_list = [sweetness, ice]
    if size:
        selected_options_list.append(size)
    selected_options_list.extend([topping for topping in toppings if topping])
    if order_note:
        selected_options_list.append(f"Note: {order_note}")

    selected_options = ", ".join([option for option in selected_options_list if option])

    add_to_cart(
        user_id=session["user_id"],
        drink_id=drink_id,
        quantity=quantity,
        selected_options=selected_options
    )

    return redirect(url_for("cart"))


@app.route("/cart/update", methods=["POST"])
@login_required
def update_cart():
    cart_item_id = int(request.form["cart_item_id"])
    quantity = int(request.form["quantity"])

    update_cart_item(cart_item_id, quantity, session["user_id"])
    return redirect(url_for("cart"))


@app.route("/cart/remove/<int:cart_item_id>")
@login_required
def remove_from_cart(cart_item_id):
    remove_cart_item(cart_item_id, session["user_id"])
    return redirect(url_for("cart"))


# -------------------------------------------------
# Checkout & Orders
# -------------------------------------------------

@app.route("/checkout", methods=["GET", "POST"])
@login_required
def checkout():
    items = get_cart_items(session["user_id"])
    total = get_cart_total(session["user_id"])
    offers = get_active_offers_for_user(session["user_id"])
    user = get_user_by_id(session["user_id"])

    if not items:
        return redirect(url_for("cart"))

    discount = 0
    final_total = total
    selected_offer_code = None

    if request.method == "POST":
        payment_method = request.form.get("payment_method", "Pay at collection")
        offer_code = request.form.get("offer_code", "").strip().upper()

        if offer_code:
            offer = get_offer_by_code(offer_code)

            if not offer:
                flash("Invalid or inactive offer code.", "danger")
                return redirect(url_for("checkout"))

            if not user_can_use_offer(user["vip_tier"], offer["required_tier"]):
                flash("Your VIP level is not high enough to use this offer.", "danger")
                return redirect(url_for("checkout"))

            discount = calculate_discount(total, offer)
            selected_offer_code = offer["code"]

        final_total = round(total - discount, 2)

        order_id = create_order_from_cart(
            user_id=session["user_id"],
            payment_method=payment_method,
            discount_amount=discount,
            final_price=final_total,
            offer_code=selected_offer_code
        )

        if order_id:
            flash("Order placed successfully. VIP points have been added.", "success")
            return redirect(url_for("confirmation", order_id=order_id))

    return render_template(
        "order/checkout.html",
        items=items,
        total=total,
        discount=discount,
        final_total=final_total,
        offers=offers,
        selected_offer_code=selected_offer_code,
        user=user
    )


@app.route("/confirmation/<int:order_id>")
@login_required
def confirmation(order_id):
    order = get_order_by_id(order_id, session["user_id"])
    if not order:
        abort(404)

    items = get_order_items(order_id)
    return render_template(
        "order/confirmation.html",
        order=order,
        items=items
    )


@app.route("/orders")
@login_required
def orders():
    orders = get_orders_by_user(session["user_id"])
    return render_template("order/orders.html", orders=orders)


if __name__ == "__main__":
    app.run(debug=True)