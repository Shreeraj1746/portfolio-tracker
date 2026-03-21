from __future__ import annotations

import argparse

from app.db import SessionLocal, init_db
from app.management import create_user, purge_archived_assets


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Portfolio Tracker CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    run_parser = sub.add_parser("run", help="Run the web application")
    run_parser.add_argument("--host", default="127.0.0.1")
    run_parser.add_argument("--port", type=int, default=8000)
    run_parser.add_argument("--reload", action="store_true")

    create_user_parser = sub.add_parser(
        "create-user", help="Create an initial login user"
    )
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
    return parser


def main(argv: list[str] | None = None) -> None:
    args = build_parser().parse_args(argv)

    if args.command == "run":
        import uvicorn

        uvicorn.run(
            "app.main:app",
            host=args.host,
            port=args.port,
            reload=args.reload,
        )
        return

    init_db()

    if args.command == "create-user":
        with SessionLocal() as db:
            try:
                user_id = create_user(db, args.username)
            except ValueError as exc:
                raise SystemExit(str(exc)) from exc
        print(f"Created user id={user_id} username={args.username}")
        return

    if args.command == "purge-archived-assets":
        if args.older_than_days is not None and args.older_than_days < 0:
            raise SystemExit("--older-than-days must be zero or greater")
        with SessionLocal() as db:
            deleted = purge_archived_assets(db, args.older_than_days)
        print(f"Deleted {deleted} archived asset(s)")
        return


if __name__ == "__main__":
    main()
