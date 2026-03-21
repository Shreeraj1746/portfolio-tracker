from __future__ import annotations

import argparse

from app.db import SessionLocal, init_db
from app.management import (
    create_user as create_user_in_session,
    purge_archived_assets as purge_archived_assets_in_session,
)


def create_user(username: str) -> int:
    with SessionLocal() as db:
        return create_user_in_session(db, username)


def purge_archived_assets(older_than_days: int | None = None) -> int:
    with SessionLocal() as db:
        return purge_archived_assets_in_session(db, older_than_days)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Portfolio Tracker management commands"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    create_user_parser = sub.add_parser("create-user", help="Create initial login user")
    create_user_parser.add_argument(
        "--username", required=True, help="Username for the new user"
    )
    purge_parser = sub.add_parser(
        "purge-archived-assets",
        help="Permanently delete archived assets",
    )
    purge_parser.add_argument(
        "--older-than-days",
        type=int,
        default=None,
        help="Only delete archived assets created at least N days ago",
    )

    args = parser.parse_args()

    init_db()

    if args.command == "create-user":
        user_id = create_user(args.username)
        print(f"Created user id={user_id} username={args.username}")
    elif args.command == "purge-archived-assets":
        if args.older_than_days is not None and args.older_than_days < 0:
            raise ValueError("--older-than-days must be zero or greater")
        deleted = purge_archived_assets(args.older_than_days)
        print(f"Deleted {deleted} archived asset(s)")


if __name__ == "__main__":
    main()
