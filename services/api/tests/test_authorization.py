from uuid import uuid4

import pytest
from fastapi import HTTPException

from app.core.auth_context import AuthContext
from app.core.authorization import (
    deny_business_action,
    require_authenticated_context,
    require_workspace_context,
)
from app.core.request_context import (
    RequestContext,
    UserProfileContext,
    WorkspaceMembershipContext,
)


def make_context(workspace_id=None):
    auth_user_id = uuid4()
    profile_id = uuid4()
    membership = None
    if workspace_id is not None:
        membership = WorkspaceMembershipContext(
            id=uuid4(),
            workspace_id=workspace_id,
            user_profile_id=profile_id,
        )
    return RequestContext(
        auth=AuthContext(auth_user_id=auth_user_id),
        user_profile=UserProfileContext(id=profile_id, auth_user_id=auth_user_id),
        workspace_membership=membership,
    )


def test_require_authenticated_context_returns_context():
    context = make_context()

    assert require_authenticated_context(context) is context


def test_require_workspace_context_accepts_matching_workspace():
    workspace_id = uuid4()
    context = make_context(workspace_id=workspace_id)

    assert require_workspace_context(context, workspace_id) is context


def test_require_workspace_context_rejects_missing_membership():
    with pytest.raises(HTTPException) as exc:
        require_workspace_context(make_context(), uuid4())

    assert exc.value.status_code == 403
    assert exc.value.detail == "Workspace access is not allowed."


def test_require_workspace_context_rejects_mismatched_workspace():
    with pytest.raises(HTTPException) as exc:
        require_workspace_context(make_context(workspace_id=uuid4()), uuid4())

    assert exc.value.status_code == 403
    assert exc.value.detail == "Workspace access is not allowed."


def test_deny_business_action_returns_safe_forbidden_error():
    error = deny_business_action()

    assert error.status_code == 403
    assert error.detail == "Permission denied."
