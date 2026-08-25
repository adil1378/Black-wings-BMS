"""Authentication context boundary."""

from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True, slots=True)
class AuthContext:
    """Verified identity from Supabase Auth.

    This is identity only. It is not workspace authorization and must not be
    treated as permission to perform business actions.
    """

    auth_user_id: UUID
