from sqlalchemy import Boolean, DateTime

from app.core.database import Base
from app.models import User


def test_user_model_metadata() -> None:
    table = User.__table__

    assert table.name == "users"
    assert table is Base.metadata.tables["users"]
    assert set(table.columns.keys()) == {
        "id",
        "email",
        "hashed_password",
        "full_name",
        "is_active",
        "is_superuser",
        "created_at",
        "updated_at",
    }

    assert table.c.id.primary_key is True
    assert table.c.email.nullable is False
    assert table.c.hashed_password.nullable is False
    assert table.c.full_name.nullable is True
    assert table.c.is_active.nullable is False
    assert table.c.is_superuser.nullable is False
    assert table.c.created_at.nullable is False
    assert table.c.updated_at.nullable is False


def test_user_model_constraints_and_types() -> None:
    table = User.__table__

    email_is_unique = table.c.email.unique is True or any(
        index.unique and tuple(column.name for column in index.columns) == ("email",)
        for index in table.indexes
    )

    assert email_is_unique
    assert table.c.email.type.length == 320
    assert isinstance(table.c.is_active.type, Boolean)
    assert isinstance(table.c.is_superuser.type, Boolean)
    assert isinstance(table.c.created_at.type, DateTime)
    assert isinstance(table.c.updated_at.type, DateTime)
    assert table.c.created_at.type.timezone is True
    assert table.c.updated_at.type.timezone is True
    assert table.c.is_active.default.arg is True
    assert table.c.is_superuser.default.arg is False
    assert table.c.is_active.server_default is not None
    assert table.c.is_superuser.server_default is not None
