from enum import Enum

from fastapi import Header, HTTPException, status


class DemoRole(str, Enum):
    REVIEWER = "Reviewer"
    MANAGER = "Manager"
    ADMIN = "Admin"


ROLE_ORDER = {
    DemoRole.REVIEWER: 1,
    DemoRole.MANAGER: 2,
    DemoRole.ADMIN: 3,
}


def get_demo_role(x_demo_role: str | None = Header(default="Admin")) -> DemoRole:
    try:
        return DemoRole(x_demo_role or "Admin")
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid demo role") from exc


def require_role(minimum: DemoRole):
    def dependency(role: str = Header(default="Admin", alias="X-Demo-Role")) -> DemoRole:
        try:
            parsed = DemoRole(role)
        except ValueError as exc:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid demo role") from exc
        if ROLE_ORDER[parsed] < ROLE_ORDER[minimum]:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=f"{minimum.value} role required")
        return parsed

    return dependency
