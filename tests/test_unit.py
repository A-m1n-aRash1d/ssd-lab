# Unit tests: each test checks ONE function in isolation (policy.py)
from policy import (
    can_view_result,
    can_open_admin,
    can_view_fines,
    can_manage_library,
)

# ---- can_view_result ----
def test_owner_can_view():
    assert can_view_result(1, "student", 1)

def test_other_student_denied():
    assert not can_view_result(1, "student", 2)

def test_not_logged_in_refused():                 
    assert not can_view_result(None, "student", 1)

def test_not_logged_in_admin_role_still_refused():
    assert not can_view_result(None, "admin", 1)

def test_admin_can_view_any_result():
    assert can_view_result(3, "admin", 1)

def test_unknown_role_denied():
    assert not can_view_result(1, "guest", 1)

def test_teacher_can_view_any_result():           
    assert can_view_result(5, "teacher", 1)

# ---- can_open_admin ----
def test_only_admin_opens_panel():
    assert can_open_admin("admin")
    assert not can_open_admin("student")

def test_teacher_cannot_open_admin():             
    assert not can_open_admin("teacher")

def test_no_role_cannot_open_admin():
    assert not can_open_admin(None)

# ---- can_view_fines ----
def test_student_can_view_own_fines():
    assert can_view_fines(1, "student", 1)

def test_student_cannot_view_other_fines():
    assert not can_view_fines(1, "student", 2)

def test_not_logged_in_cannot_view_fines():
    assert not can_view_fines(None, "student", 1)

# ---- can_manage_library ----
def test_librarian_can_manage_library():
    assert can_manage_library("librarian")

def test_admin_can_manage_library():
    assert can_manage_library("admin")

def test_student_cannot_manage_library():
    assert not can_manage_library("student")

def test_unknown_role_cannot_manage_library():
    assert not can_manage_library("guest")