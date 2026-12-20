"""Role-Based Access Control (RBAC) - Deny by default."""

def can_view_result(user_id, role, owner_id):
    if user_id is None:
        return False

    if role == "admin":
        return True

    if role == "teacher":
        return True

    if role == "student" and user_id == owner_id:
        return True

    return False


def can_open_admin(role):
    return role == "admin"


def can_view_fines(user_id, role, owner_id):
    if user_id is None:
        return False

    if role == "admin":
        return True

    if role == "student" and user_id == owner_id:
        return True

    return False


def can_manage_library(role):
    return role in ("librarian", "admin")