from functools import wraps
from db import get_db_connection
from flask import Flask, jsonify, render_template, request, redirect, url_for, session
from werkzeug.security import generate_password_hash, check_password_hash
from mysql.connector import IntegrityError

app = Flask(__name__, template_folder="templates", static_folder="static")
app.secret_key = "replace-this-with-a-random-secret-key"

def login_required(route_function):

    @wraps(route_function)
    def wrapper(*args, **kwargs):

        if "user_id" not in session:
            return redirect(url_for("login"))

        return route_function(*args, **kwargs)

    return wrapper

@app.route("/dashboard")
@login_required
def dashboard():
    return render_template(
        "dashboard.html",
        username=session["username"]
    )

@app.route("/")
def home():
    return render_template("home.html")


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/skills")
def skills():
    return render_template("skills.html")


@app.route("/api/status")
def status():
    return jsonify({
        "application": "SkillSwap",
        "status": "running",
        "message": "Backend is working!",
    })

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        connection = None
        cursor = None

        try:
            connection = get_db_connection()
            cursor = connection.cursor(dictionary=True)

            cursor.execute(
                "SELECT user_id, username, email, password_hash FROM users WHERE email = %s",
                (email,)
            )

            user = cursor.fetchone()

            if user and check_password_hash(user["password_hash"], password):

                session.clear()
                session["user_id"] = user["user_id"]
                session["username"] = user["username"]

                return redirect(url_for("home"))

            return render_template(
                "login.html",
                error_message="Invalid email or password."
            )

        except Exception:
            app.logger.exception("Login failed")

            return render_template(
                "login.html",
                error_message="Something went wrong. Please try again."
            )

        finally:
            if cursor:
                cursor.close()

            if connection:
                connection.close()

    return redirect(url_for("dashboard"))

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))    

@app.route("/test-db")
def test_db():
    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute("SELECT COUNT(*) FROM users")
        result = cursor.fetchone()

        cursor.close()
        connection.close()

        return f"MySQL connected successfully! Total users: {result[0]}"

    except Exception as error:
        return f"Database error: {error}"

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        print("USERNAME:", username)
        print("EMAIL:", email)
        print("PASSWORD RECEIVED:", bool(password))

        # Validate input
        if not username or not email or not password:
            return render_template(
                "register.html",
                error_message="All fields are required."
            )

        if len(password) < 8:
            return render_template(
                "register.html",
                error_message="Password must contain at least 8 characters."
            )

        # Hash the password
        password_hash = generate_password_hash(password)

        connection = None
        cursor = None

        try:
            connection = get_db_connection()
            cursor = connection.cursor()

            # Check whether email already exists
            cursor.execute(
                "SELECT user_id FROM users WHERE email = %s",
                (email,)
            )

            existing_user = cursor.fetchone()

            if existing_user:
                return render_template(
                    "register.html",
                    error_message="This email is already registered."
                )

            # Insert new user
            cursor.execute(
                """
                INSERT INTO users (username, email, password_hash)
                VALUES (%s, %s, %s)
                """,
                (username, email, password_hash)
            )

            connection.commit()

            return render_template(
                "register.html",
                success_message="Your account has been created successfully!"
            )

        except IntegrityError:
            if connection:
                connection.rollback()

            return render_template(
                "register.html",
                error_message="This email is already registered."
            )

        except Exception:
            if connection:
                connection.rollback()

            app.logger.exception("Registration failed")

            return render_template(
                "register.html",
                error_message="Something went wrong. Please try again."
            )

        finally:
            if cursor:
                cursor.close()

            if connection:
                connection.close()

    return render_template("register.html")

if __name__ == "__main__":
    app.run(debug=True)
