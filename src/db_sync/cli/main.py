import argparse

from db_sync.cli.commands.check import run as run_check


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="db-sync")
    sub = parser.add_subparsers(dest="command", required=True)

    # check command
    p_check = sub.add_parser("check", help="Check local DB, tunnel (optional), and remote DB connectivity")
    p_check.add_argument("--env", default=".env", help="Path to .env file")
    p_check.add_argument(
        "--direct",
        action="store_true",
        help="Connect directly to remote MySQL (no SSH tunnel).",
    )

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "check":
        return run_check(env_path=args.env, direct=args.direct)

    parser.print_help()
    return 2
