
import os
import secrets
import sqlite3

from flask import Flask, request, session, redirect, abort
from markupsafe import escape
from werkzeug.security import generate_password_hash, check_password_hash

from db import init_db
from policy import (
    can_view_result,
    can_open_admin,
    can_view_fines,
    can_manage_library
)

app = Flask(__name__)

app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32)

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax"
)

DB = "secure.db"
init_db(DB, generate_password_hash)


def query(sql, params=()):
    with sqlite3.connect(DB) as con:
        return con.execute(sql, params).fetchall()


PAGE = "<body style='font-family:sans-serif;margin:30px'><h2>SSD Student Portal (secured)</h2>"


# Login route
@app.route("/", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        rows = query(
            "SELECT id, username, role, password FROM users WHERE username=?",
            (request.form.get("username", ""),)
        )

        if rows and check_password_hash(
            rows[0][3],
            request.form.get("password", "")
        ):

            session.clear()

            session["uid"], session["name"], session["role"] = rows[0][:3]

            if session["role"] == "admin":
                return redirect("/admin")

            elif session["role"] == "librarian":
                return redirect("/library")

            else:
                return redirect(f"/result/{session['uid']}")

        return PAGE + "Invalid login", 401

    return PAGE + """
    <form method=post>
    User <input name=username>
    Password <input name=password type=password>
    <button>Login</button>
    </form>
    """


# Student result route
@app.route("/result/<int:rid>")
def result(rid):

    if "uid" not in session:
        return redirect("/")

    row = query(
        "SELECT u.username, r.subject, r.marks, r.owner_id "
        "FROM results r JOIN users u ON u.id=r.owner_id WHERE r.id=?",
        (rid,)
    )

    if not row:
        abort(404)

    name, subject, marks, owner = row[0]

    if not can_view_result(session["uid"], session["role"], owner):
        abort(403)

    return PAGE + (
        f"<p>Result of <b>{escape(name)}</b>: "
        f"{escape(subject)} = {int(marks)}</p>"
    )


# Student fines route
@app.route("/fines/<int:fid>")
def fines(fid):

    if "uid" not in session:
        return redirect("/")

    row = query(
        "SELECT owner_id, amount, status FROM fines WHERE id=?",
        (fid,)
    )

    if not row:
        abort(404)

    owner, amount, status = row[0]

    if not can_view_fines(session["uid"], session["role"], owner):
        abort(403)

    return PAGE + (
        "<h3>Student Fine</h3>"
        f"<p>Amount: Rs. {int(amount)}</p>"
        f"<p>Status: {escape(status)}</p>"
    )


# Admin route
@app.route("/admin")
def admin():

    if "uid" not in session:
        return redirect("/")

    if not can_open_admin(session.get("role")):
        abort(403)

    users = query("SELECT username, role FROM users")

    return PAGE + (
        "<h3>Admin panel</h3>"
        + "<br>".join(
            f"{escape(u)} | {escape(r)}" for u, r in users
        )
    )


# Library route
@app.route("/library")
def library():

    if "uid" not in session:
        return redirect("/")

    if not can_manage_library(session["role"]):
        abort(403)

    return PAGE + (
        "<h3>Library Management</h3>"
        "<p>Access granted to Librarian/Admin.</p>"
    )


# Search route with XSS protection
@app.route("/search")
def search():

    return PAGE + (
        f"<p>You searched for: "
        f"{escape(request.args.get('q', ''))}</p>"
    )


# Security response headers
@app.after_request
def headers(resp):

    resp.headers["Content-Security-Policy"] = (
        "default-src 'self'; style-src 'unsafe-inline'"
    )

    resp.headers["X-Content-Type-Options"] = "nosniff"

    return resp


if __name__ == "__main__":
    app.run(port=5001, debug=False)
