import asyncio
from uuid import uuid4

import pytest
from fastapi import HTTPException

from app.core.auth_context import AuthContext
from app.dependencies.context import (
    build_workspace_request_context,
    resolve_current_workspace_membership,
    resolve_user_profile,
    resolve_workspace_list,
    resolve_workspace_membership,
)


class FakeConnection:
    def __init__(self, fetchrow_results=None, fetch_results=None):
        self.fetchrow_results = list(fetchrow_results or [])
        self.fetch_results = list(fetch_results or [])
        self.calls = []

    async def fetchrow(self, query, *args):
        self.calls.append((query, args))
        if not self.fetchrow_results:
            return None
        return self.fetchrow_results.pop(0)

    async def fetch(self, query, *args):
        self.calls.append((query, args))
        if not self.fetch_results:
            return []
        return self.fetch_results.pop(0)


def test_resolve_user_profile_returns_active_profile_context():
    auth_user_id = uuid4()
    profile_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[{"id": profile_id, "auth_user_id": auth_user_id}],
    )

    profile = asyncio.run(
        resolve_user_profile(AuthContext(auth_user_id=auth_user_id), connection),
    )

    assert profile.id == profile_id
    assert profile.auth_user_id == auth_user_id
    assert "status = 'active'" in connection.calls[0][0]
    assert "deleted_at is null" in connection.calls[0][0]


def test_resolve_user_profile_missing_profile_bootstraps_profile():
    auth_user_id = uuid4()
    profile_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[None, {"id": profile_id, "auth_user_id": auth_user_id}],
    )

    profile = asyncio.run(
        resolve_user_profile(
            AuthContext(auth_user_id=auth_user_id),
            connection,
        ),
    )

    assert profile.id == profile_id
    assert profile.auth_user_id == auth_user_id
    assert "insert into user_profiles" in connection.calls[1][0]
    assert connection.calls[1][1] == (auth_user_id,)


def test_resolve_workspace_membership_returns_active_membership_context():
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            {
                "id": membership_id,
                "workspace_id": workspace_id,
                "user_profile_id": profile_id,
            },
        ],
    )
    user_profile = type("UserProfile", (), {"id": profile_id})()

    membership = asyncio.run(
        resolve_workspace_membership(user_profile, workspace_id, connection),
    )

    assert membership.id == membership_id
    assert membership.workspace_id == workspace_id
    assert membership.user_profile_id == profile_id
    assert connection.calls[0][1] == (workspace_id, profile_id)
    assert "wm.status = 'active'" in connection.calls[0][0]
    assert "bw.status = 'active'" in connection.calls[0][0]


def test_resolve_workspace_membership_missing_membership_fails_safely():
    user_profile = type("UserProfile", (), {"id": uuid4()})()

    with pytest.raises(HTTPException) as exc:
        asyncio.run(
            resolve_workspace_membership(user_profile, uuid4(), FakeConnection()),
        )

    assert exc.value.status_code == 403
    assert exc.value.detail == "Active workspace membership was not found."




def test_resolve_current_workspace_membership_returns_active_membership_context():
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    connection = FakeConnection(
        fetch_results=[
            [
                {
                    "id": membership_id,
                    "workspace_id": workspace_id,
                    "user_profile_id": profile_id,
                },
            ],
        ],
    )
    user_profile = type("UserProfile", (), {"id": profile_id})()

    membership = asyncio.run(
        resolve_current_workspace_membership(user_profile, connection),
    )

    assert membership.id == membership_id
    assert membership.workspace_id == workspace_id
    assert membership.user_profile_id == profile_id
    assert connection.calls[0][1] == (profile_id,)
    assert "wm.user_profile_id = $1" in connection.calls[0][0]
    assert "wm.status = 'active'" in connection.calls[0][0]
    assert "wm.deleted_at is null" in connection.calls[0][0]
    assert "bw.status = 'active'" in connection.calls[0][0]
    assert "bw.deleted_at is null" in connection.calls[0][0]
    assert "limit 1" in connection.calls[0][0]


def test_resolve_current_workspace_membership_missing_membership_bootstraps_workspace():
    profile_id = uuid4()
    auth_user_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    user_profile = type(
        "UserProfile",
        (),
        {"id": profile_id, "auth_user_id": auth_user_id},
    )()
    connection = FakeConnection(
        fetchrow_results=[
            {"id": workspace_id, "name": "Black Wings Workspace", "slug": "workspace"},
            {
                "id": membership_id,
                "workspace_id": workspace_id,
                "user_profile_id": profile_id,
            },
        ],
        fetch_results=[[]],
    )

    membership = asyncio.run(resolve_current_workspace_membership(user_profile, connection))

    assert membership.id == membership_id
    assert membership.workspace_id == workspace_id
    assert membership.user_profile_id == profile_id
    assert "insert into business_workspaces" in connection.calls[1][0]
    assert "insert into workspace_memberships" in connection.calls[2][0]
    assert not any("membership_roles" in call[0] for call in connection.calls)


def test_resolve_current_workspace_membership_prefers_completed_active_workspace():
    profile_id = uuid4()
    completed_workspace_id = uuid4()
    completed_membership_id = uuid4()
    connection = FakeConnection(
        fetch_results=[
            [
                {
                    "id": completed_membership_id,
                    "workspace_id": completed_workspace_id,
                    "user_profile_id": profile_id,
                },
            ],
        ],
    )
    user_profile = type("UserProfile", (), {"id": profile_id})()

    membership = asyncio.run(resolve_current_workspace_membership(user_profile, connection))

    assert membership.id == completed_membership_id
    assert membership.workspace_id == completed_workspace_id
    assert connection.calls[0][1] == (profile_id,)
    query = connection.calls[0][0]
    assert "business_type" in query
    assert "industry" in query
    assert "team_size" in query
    assert "location" in query
    assert "wm.created_at desc" in query
    assert "limit 1" in query


def test_resolve_workspace_list_returns_authorized_active_workspaces():
    profile_id = uuid4()
    first_workspace_id = uuid4()
    second_workspace_id = uuid4()
    connection = FakeConnection(
        fetch_results=[
            [
                {
                    "id": first_workspace_id,
                    "name": "Alpha Studio",
                    "slug": "alpha-studio",
                },
                {
                    "id": second_workspace_id,
                    "name": "Beta Labs",
                    "slug": "beta-labs",
                },
            ],
        ],
    )
    user_profile = type("UserProfile", (), {"id": profile_id})()

    workspaces = asyncio.run(resolve_workspace_list(user_profile, connection))

    assert [workspace.id for workspace in workspaces] == [
        first_workspace_id,
        second_workspace_id,
    ]
    assert [workspace.name for workspace in workspaces] == [
        "Alpha Studio",
        "Beta Labs",
    ]
    assert [workspace.slug for workspace in workspaces] == [
        "alpha-studio",
        "beta-labs",
    ]
    assert connection.calls[0][1] == (profile_id,)
    query = connection.calls[0][0]
    assert "from workspace_memberships" in query
    assert "join business_workspaces" in query
    assert "wm.user_profile_id = $1" in query
    assert "wm.status = 'active'" in query
    assert "wm.deleted_at is null" in query
    assert "bw.status = 'active'" in query
    assert "bw.deleted_at is null" in query
    assert "order by bw.name asc, bw.id asc" in query


def test_resolve_workspace_list_bootstraps_default_workspace_without_memberships():
    profile_id = uuid4()
    auth_user_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    user_profile = type(
        "UserProfile",
        (),
        {"id": profile_id, "auth_user_id": auth_user_id},
    )()
    connection = FakeConnection(
        fetchrow_results=[
            {
                "id": workspace_id,
                "name": "Black Wings Workspace",
                "slug": "workspace",
            },
            {
                "id": membership_id,
                "workspace_id": workspace_id,
                "user_profile_id": profile_id,
            },
        ],
        fetch_results=[
            [],
            [
                {
                    "id": workspace_id,
                    "name": "Black Wings Workspace",
                    "slug": "workspace",
                },
            ],
        ],
    )

    workspaces = asyncio.run(resolve_workspace_list(user_profile, connection))

    assert len(workspaces) == 1
    assert workspaces[0].id == workspace_id
    assert workspaces[0].name == "Black Wings Workspace"
    assert "insert into business_workspaces" in connection.calls[1][0]
    assert "insert into workspace_memberships" in connection.calls[2][0]


def test_build_workspace_request_context_verifies_profile_and_membership():
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            {"id": profile_id, "auth_user_id": auth_user_id},
            {
                "id": membership_id,
                "workspace_id": workspace_id,
                "user_profile_id": profile_id,
            },
        ],
    )

    context = asyncio.run(
        build_workspace_request_context(
            workspace_id=workspace_id,
            auth=AuthContext(auth_user_id=auth_user_id),
            connection=connection,
        ),
    )

    assert context.auth.auth_user_id == auth_user_id
    assert context.user_profile.id == profile_id
    assert context.workspace_membership is not None
    assert context.workspace_membership.workspace_id == workspace_id
    assert len(connection.calls) == 2


def test_build_workspace_request_context_resolves_current_membership_without_hint():
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[{"id": profile_id, "auth_user_id": auth_user_id}],
        fetch_results=[
            [
                {
                    "id": membership_id,
                    "workspace_id": workspace_id,
                    "user_profile_id": profile_id,
                },
            ],
        ],
    )

    context = asyncio.run(
        build_workspace_request_context(
            workspace_id=None,
            auth=AuthContext(auth_user_id=auth_user_id),
            connection=connection,
        ),
    )

    assert context.auth.auth_user_id == auth_user_id
    assert context.user_profile.id == profile_id
    assert context.workspace_membership is not None
    assert context.workspace_membership.workspace_id == workspace_id
    assert len(connection.calls) == 2
    assert connection.calls[1][1] == (profile_id,)


def test_build_workspace_request_context_uses_preferred_workspace_without_hint():
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[{"id": profile_id, "auth_user_id": auth_user_id}],
        fetch_results=[
            [
                {
                    "id": membership_id,
                    "workspace_id": workspace_id,
                    "user_profile_id": profile_id,
                },
            ],
        ],
    )

    context = asyncio.run(
        build_workspace_request_context(
            workspace_id=None,
            auth=AuthContext(auth_user_id=auth_user_id),
            connection=connection,
        )
    )

    assert context.workspace_membership is not None
    assert context.workspace_membership.workspace_id == workspace_id


