"""UserComponent: plain user model (no authentication for end users)."""

from space_fractions.users.user import User

__all__ = ["User", "UserComponent"]


class UserComponent:
    """Thin component wrapper over users (compatibility with diagram naming)."""

    def create_user(self, user_id: str, username: str) -> User:
        return User(user_id, username)
