# Warwick Bubble Tea Shop Web Application

This project is a Flask-based bubble tea shop web application developed for the fictional Warwick Bubble Tea Shop located on the University of Warwick campus. The application was built using Python Flask and SQLite, providing both customer-facing and administrator features.

The system includes user authentication, shopping cart and checkout functionality, VIP membership features, discount codes, and an admin management dashboard.

---

# Project Structure

- `app.py`  
  Main Flask application file containing routes, page logic, session handling, and permission control.

- `models.py`  
  Database operation functions responsible for CRUD operations related to users, drinks, carts, orders, reviews, VIP points, and discount codes.

- `init_db.py`  
  Database initialization script used to create database tables and insert seed data.

- `database.db`  
  SQLite database file generated when the application is first run.

- `requirements.txt`  
  Python dependency list required to run the project.

- `static/`  
  Static resources including CSS files, JavaScript files, and uploaded images.

- `templates/`  
  HTML templates built using Jinja2 template inheritance.

---

# Main Features

## Customer Features

- User registration and login
- Browse homepage and drink menu
- View drink details
- Select drink customisation options
- Add drinks to cart
- Update cart quantity or remove items
- Checkout and place orders
- View order history
- User account management
- Edit personal profile and password
- VIP membership points and tier system
- Apply discount codes during checkout

---

## Administrator Features

- Admin dashboard with business overview
- Manage drinks:
  - Add drinks
  - Edit drinks
  - Delete drinks
  - Enable or disable availability
- Manage users:
  - View users
  - Edit user information
  - Create new accounts
  - Disable accounts
- Manage orders:
  - View order details
  - Update order status

---

# Technologies Used

- Python 3.13.5
- Flask==3.1.3
- SQLite
- HTML5
- CSS3
- Bootstrap 5
- Jinja2 Template Engine

---

# Environment Setup

The submitted ZIP file does **not** include the virtual environment folder (`venv/`).  
This is intentional because virtual environments are machine-specific and should not be submitted.  
Please create a new virtual environment locally and install the required dependencies from `requirements.txt`.

## 1. Open the Project Directory

```bash
cd bubble_tea_shop
```

## 2. Create a New Virtual Environment

### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

### macOS / Linux

```bash
python3 -m venv venv
source venv/bin/activate
```

## 3. Install Dependencies

```bash
pip install -r requirements.txt
```

## 4. Initialize the Database

```bash
python init_db.py
```

This command will:

- Create the SQLite database
- Generate all required tables
- Insert sample drinks and initial data

## 5. Run the Application

```bash
python app.py
```

## 6. Open the Website

After running the application, open the following address in your browser:

```text
http://127.0.0.1:5000
```

---

# ⭐⭐Default Admin Account⭐⭐

administrator account （Can access everything ）:

```text
Username: admin
Password: admin123
```

Customer account:

usernamle:12

Password: 123456

---

# Jinja2 Template Inheritance

The application uses Jinja2 template inheritance to improve maintainability and reduce duplicated HTML code.

Shared components such as:

- Navigation bar
- Footer
- CSS imports
- Common page layout

are defined inside `base.html`, while other pages extend this template using:

```html
{% extends "base.html" %}
```

---

# Database Overview

The SQLite database contains tables related to:

- Users
- Drinks
- Drink options
- Shopping cart
- Orders
- VIP system
- Discount codes
- Reviews and notes

A review table was also designed and implemented within the database structure to support future customer review functionality. However, due to time constraints and project scope limitations, the review feature was not fully integrated into the frontend interface or application workflow.

---

# Future Improvements

Possible future improvements include:

- Stripe online payment integration
- Real-time order tracking
- Email notifications
- Mobile-responsive optimisation
- Search and filtering system
- Product recommendation system
- REST API support
- Full customer review and rating functionality integrated with the existing review database table

---