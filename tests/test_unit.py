from policy import (
    can_view_result,
    can_open_admin,
    can_view_fines,
    can_manage_library
)

def test_owner_can_view():
    assert can_view_result(1, "student", 1)

def test_other_student_denied():
    assert not can_view_result(1, "student", 2)

def test_only_admin_opens_panel():
    assert can_open_admin("admin")
    assert not can_open_admin("student")

def test_student_can_view_own_fines():
    assert can_view_fines(1, "student", 1)

def test_student_cannot_view_other_fines():
    assert not can_view_fines(1, "student", 2)

def test_librarian_can_manage_library():
    assert can_manage_library("librarian")

def test_admin_can_manage_library():
    assert can_manage_library("admin")

def test_student_cannot_manage_library():
    assert not can_manage_library("student")

def test_unknown_role_denied():
    assert not can_manage_library("guest")