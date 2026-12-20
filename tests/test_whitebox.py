# White box: one case for every branch inside policy.py
import pytest
from policy import (
    can_view_result,
    can_open_admin,
    can_view_fines,
    can_manage_library,
)


@pytest.mark.parametrize("uid,role,owner,expected", [
    pytest.param(None, "admin", 1, False,    id="branch1-not-logged-in"),
    pytest.param(3, "admin", 1, True,        id="branch2-admin"),
    pytest.param(5, "teacher", 1, True,      id="branch3-teacher"),
    pytest.param(1, "student", 1, True,      id="branch4-owner"),
    pytest.param(1, "student", 2, False,     id="branch4-not-owner"),
    pytest.param(1, "guest", 1, False,       id="unknown-role-deny-by-default"),
])
def test_can_view_result_every_path(uid, role, owner, expected):
    assert can_view_result(uid, role, owner) is expected


@pytest.mark.parametrize("uid,role,owner,expected", [
    pytest.param(None, "student", 1, False,  id="not-logged-in"),
    pytest.param(3, "admin", 1, True,        id="admin"),
    pytest.param(1, "student", 1, True,      id="owner"),
    pytest.param(1, "student", 2, False,     id="not-owner"),
    pytest.param(5, "teacher", 1, False,     id="other-role-deny-by-default"),
])
def test_can_view_fines_every_path(uid, role, owner, expected):
    assert can_view_fines(uid, role, owner) is expected


@pytest.mark.parametrize("role,expected", [
    pytest.param("admin", True,    id="admin"),
    pytest.param("student", False, id="student"),
    pytest.param("teacher", False, id="teacher-denied"),   # Task 3
    pytest.param(None, False,      id="no-role"),
])
def test_can_open_admin_every_path(role, expected):
    assert can_open_admin(role) is expected


@pytest.mark.parametrize("role,expected", [
    pytest.param("librarian", True, id="librarian"),
    pytest.param("admin", True,     id="admin"),
    pytest.param("student", False,  id="student"),
    pytest.param("teacher", False,  id="teacher"),
])
def test_can_manage_library_every_path(role, expected):
    assert can_manage_library(role) is expected
