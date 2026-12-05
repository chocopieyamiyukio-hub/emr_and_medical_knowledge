"""Pytest Fixtures နှင့် Isolated Database / FastAPI TestClient Setup (`TC-001`..`TC-026`)။"""

from __future__ import annotations

import os
from collections.abc import Generator
from pathlib import Path
from typing import Protocol
from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session, sessionmaker

from app.config.database import Base, build_engine, get_db
from app.config.security import (
    ALL_PERMISSIONS,
    ROLE_ADMIN,
    ROLE_DOCTOR,
    ROLE_NURSE,
    ROLE_PATIENT,
    ROLE_RECEPTIONIST,
    create_access_token,
    hash_password,
    rate_limiter,
)
from app.controllers.admin_controller import ensure_roles_seeded
from app.controllers.knowledge_controller import ensure_categories_seeded
from app.main import app
from app.models.user_model import User, UserPermission, UserRoleLink


@pytest.fixture()
def db_session(tmp_path: Path) -> Generator[Session, None, None]:
    """Test တစ်ခုချင်းစီအတွက် သီးခြား Isolated Database Session ဖန်တီးခြင်း။"""
    db_url = os.environ.get("TEST_DATABASE_URL") or f"sqlite:///{tmp_path / 'test_clinic.db'}"
    test_engine = build_engine(db_url)
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)

    TestingSessionLocal = sessionmaker(bind=test_engine, autoflush=False, autocommit=False)
    session = TestingSessionLocal()
    ensure_roles_seeded(session)
    ensure_categories_seeded(session)
    rate_limiter.clear_all()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=test_engine)
        test_engine.dispose()


@pytest.fixture()
def client(db_session: Session) -> Generator[TestClient, None, None]:
    """FastAPI TestClient နှင့် Dependency Override။"""

    def _override_get_db() -> Generator[Session, None, None]:
        yield db_session

    app.dependency_overrides[get_db] = _override_get_db
    with TestClient(app) as tc:
        yield tc
    app.dependency_overrides.clear()


class CreateUserFn(Protocol):
    """Typed callable protocol for the `create_user` pytest fixture."""

    def __call__(
        self,
        email: str,
        roles: list[str],
        permissions: list[str] | None = None,
        password: str = ...,
        full_name: str = ...,
        is_active: bool = ...,
    ) -> tuple[User, dict[str, str]]: ...


@pytest.fixture()
def create_user(db_session: Session) -> CreateUserFn:
    """Test User, Roles နှင့် PBAC Permissions ဖန်တီးပေးသည့် Helper Fixture။"""
    roles_map = ensure_roles_seeded(db_session)

    def _make(
        email: str,
        roles: list[str],
        permissions: list[str] | None = None,
        password: str = "ClinicPass123!",
        full_name: str = "Test User",
        is_active: bool = True,
    ) -> tuple[User, dict[str, str]]:
        perms = permissions or []
        invalid_p = set(perms) - ALL_PERMISSIONS
        assert not invalid_p
        user = User(
            email=email,
            password_hash=hash_password(password),
            full_name=full_name,
            is_active=is_active,
        )
        db_session.add(user)
        db_session.flush()
        for r in roles:
            db_session.add(UserRoleLink(user_id=user.id, role_id=roles_map[r].id))
        for p in perms:
            db_session.add(UserPermission(user_id=user.id, permission_code=p))
        db_session.commit()
        db_session.refresh(user)
        token = create_access_token(user_id=user.id, roles=roles, permissions=perms)
        return user, {"Authorization": f"Bearer {token}"}

    return _make


@pytest.fixture()
def staff_users(create_user: CreateUserFn) -> dict[str, tuple[User, dict[str, str]]]:
    """Role စုံလင်သော Default Users များ ဖန်တီးပေးသည့် Fixture။"""
    return {
        "admin": create_user("admin@clinic.mm", [ROLE_ADMIN], full_name="Clinic Admin"),
        "doctor": create_user("doctor@clinic.mm", [ROLE_DOCTOR], full_name="Dr. Kyaw"),
        "nurse": create_user("nurse@clinic.mm", [ROLE_NURSE], full_name="Nurse Su"),
        "receptionist": create_user(
            "reception@clinic.mm", [ROLE_RECEPTIONIST], full_name="Recep Mya"
        ),
        "patient": create_user("patient1@clinic.mm", [ROLE_PATIENT], full_name="U Ba"),
        "patient2": create_user("patient2@clinic.mm", [ROLE_PATIENT], full_name="Daw Hla"),
        "author": create_user(
            "author@clinic.mm",
            [ROLE_DOCTOR],
            permissions=["CONTENT_AUTHOR"],
            full_name="Author Doc",
        ),
        "reviewer": create_user(
            "reviewer@clinic.mm",
            [ROLE_DOCTOR],
            permissions=["CONTENT_REVIEW"],
            full_name="Reviewer Doc",
        ),
        "publisher": create_user(
            "publisher@clinic.mm",
            [ROLE_ADMIN],
            permissions=["CONTENT_PUBLISH"],
            full_name="Publisher Admin",
        ),
    }


def make_uuid_str(val: UUID | str) -> str:
    return str(val)
