from __future__ import annotations

import getpass
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Asset, User
from app.security import hash_password
from app.services.portfolio import ensure_default_portfolio


def create_user(db: Session, username: str) -> int:
    """Create one user with a securely hashed password."""
    password = getpass.getpass(prompt="Password: ")
    if len(password) < 8:
        raise ValueError("Password must be at least 8 characters")

    existing = db.scalar(select(User).where(User.username == username))
    if existing:
        raise ValueError(f"User '{username}' already exists")

    user = User(username=username, password_hash=hash_password(password))
    db.add(user)
    ensure_default_portfolio(db)
    db.commit()
    return user.id


def purge_archived_assets(db: Session, older_than_days: int | None = None) -> int:
    """Permanently delete archived assets and their dependent rows."""
    query = select(Asset).where(Asset.is_archived.is_(True))
    if older_than_days is not None:
        cutoff = datetime.now(timezone.utc) - timedelta(days=older_than_days)
        query = query.where(Asset.created_at <= cutoff)

    archived_assets = list(db.scalars(query))
    deleted_count = len(archived_assets)
    for asset in archived_assets:
        db.delete(asset)
    db.commit()
    return deleted_count
