from app.core import errors


def test_unauthenticated_error_is_safe():
    error = errors.unauthenticated()

    assert error.status_code == 401
    assert error.detail == "Authentication required."


def test_invalid_token_error_is_safe():
    error = errors.invalid_token()

    assert error.status_code == 401
    assert error.detail == "Invalid authentication token."


def test_forbidden_error_is_safe():
    error = errors.forbidden()

    assert error.status_code == 403
    assert error.detail == "Permission denied."


def test_profile_and_membership_errors_are_safe():
    profile_error = errors.missing_profile()
    membership_error = errors.inactive_membership()
    selection_error = errors.workspace_selection_required()

    assert profile_error.status_code == 403
    assert profile_error.detail == "Active user profile was not found."
    assert membership_error.status_code == 403
    assert membership_error.detail == "Active workspace membership was not found."
    assert selection_error.status_code == 403
    assert selection_error.detail == "Workspace selection is required."


def test_errors_do_not_include_secret_like_values():
    secret_like_values = [
        "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.raw-token",
        "Bearer raw-token-value",
        "sb_secret_test_value",
        "service_role_key_value",
        "postgresql://user:password@localhost:5432/database",
        "sk_live_secret_value",
    ]
    details = [
        errors.unauthenticated().detail,
        errors.invalid_token().detail,
        errors.forbidden().detail,
        errors.missing_profile().detail,
        errors.inactive_membership().detail,
        errors.workspace_selection_required().detail,
        errors.invalid_workspace().detail,
        errors.internal_safe_error().detail,
    ]

    for detail in details:
        for secret_like_value in secret_like_values:
            assert secret_like_value not in detail
