# app.py
import os
from flask import Flask, render_template, redirect, request
from flask_debugtoolbar import DebugToolbarExtension
from models import db, connect_db, User

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get(
    'DATABASE_URL', 'postgresql:///users_db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = "shhh_secret"
app.config['DEBUG_TB_INTERCEPT_REDIRECTS'] = False

debug = DebugToolbarExtension(app)

connect_db(app)
with app.app_context():
    db.create_all()


# ---------------- Routes ----------------

@app.route("/")
def root():
    """Redirect to /users"""
    return redirect("/users")


@app.route("/users")
def list_users():
    """Show all users"""
    users = User.query.order_by(User.last_name, User.first_name).all()
    return render_template("users/list.html", users=users)


@app.route("/users/new", methods=["GET"])
def new_user_form():
    """Show form to add a new user"""
    return render_template("users/new.html")


@app.route("/users/new", methods=["POST"])
def new_user():
    """Handle form submission for creating a new user"""
    first = request.form["first_name"]
    last = request.form["last_name"]
    img = request.form["image_url"] or None

    user = User(first_name=first, last_name=last, image_url=img)
    db.session.add(user)
    db.session.commit()

    return redirect("/users")


@app.route("/users/<int:user_id>")
def show_user(user_id):
    """Show details about a single user"""
    user = User.query.get_or_404(user_id)
    return render_template("users/detail.html", user=user)


@app.route("/users/<int:user_id>/edit", methods=["GET"])
def edit_user_form(user_id):
    """Show edit form for a user"""
    user = User.query.get_or_404(user_id)
    return render_template("users/edit.html", user=user)


@app.route("/users/<int:user_id>/edit", methods=["POST"])
def edit_user(user_id):
    """Handle form submission for updating a user"""
    user = User.query.get_or_404(user_id)

    user.first_name = request.form["first_name"]
    user.last_name = request.form["last_name"]
    user.image_url = request.form["image_url"] or user.image_url

    db.session.commit()
    return redirect(f"/users/{user.id}")


@app.route("/users/<int:user_id>/delete", methods=["POST"])
def delete_user(user_id):
    """Delete the user"""
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    return redirect("/users")
