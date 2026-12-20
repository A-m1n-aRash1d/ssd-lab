# Black box: only HTTP requests and responses, no knowledge of the code
import pytest
from app_secure import app


def login(user, pw):
    c = app.test_client()
    c.post("/", data={"username": user, "password": pw})
    return c


# ---- student ----
@pytest.mark.parametrize("url,code", [
    ("/result/1", 200),   # own result
    ("/result/2", 403),   # another student's result
    ("/admin", 403),      # student cannot open admin
    ("/result/99", 404),  # result does not exist
    ("/fines/1", 200),    # own fine
    ("/fines/2", 403),    # another student's fine
    ("/library", 403),    # student cannot open library
])
def test_student_access(url, code):
    assert login("ali", "ali123").get(url).status_code == code


def test_second_student_cannot_read_first_students_data():
    c = login("sara", "sara123")
    assert c.get("/result/2").status_code == 200
    assert c.get("/result/1").status_code == 403
    assert c.get("/fines/1").status_code == 403


# ---- visitor who is not logged in ----
@pytest.mark.parametrize("url", ["/result/1", "/fines/1", "/admin", "/library"])
def test_visitor_not_logged_in_is_refused(url):
    r = app.test_client().get(url)
    assert r.status_code in (302, 401, 403)   # redirected to login or refused
    assert b"Admin panel" not in r.data
    assert b"Student Fine" not in r.data
    assert b"Result of" not in r.data


# ---- admin ----
def test_admin_can_open_admin_panel():
    r = login("admin", "admin123").get("/admin")
    assert r.status_code == 200
    assert b"Admin panel" in r.data


def test_admin_can_view_any_result():
    c = login("admin", "admin123")
    assert c.get("/result/1").status_code == 200
    assert c.get("/result/2").status_code == 200


# ---- librarian ----
def test_librarian_can_open_library_but_not_admin():
    c = login("librarian", "lib123")
    assert c.get("/library").status_code == 200
    assert c.get("/admin").status_code == 403


# ---- attacks on the secure app ----
def test_sql_injection_rejected():
    r = app.test_client().post("/", data={"username": "admin'--", "password": "x"})
    assert r.status_code == 401


def test_wrong_password_rejected():
    r = app.test_client().post("/", data={"username": "ali", "password": "wrong"})
    assert r.status_code == 401


def test_xss_is_escaped():
    r = app.test_client().get("/search?q=<script>alert(1)</script>")
    assert b"<script>" not in r.data
