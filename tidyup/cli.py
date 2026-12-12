"""Command-line interface for TidyUp."""

import argparse
from pathlib import Path

from tidyup.organizer import organize_directory, undo_organization


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tidyup",
        description="Sort files in a folder by type, with preview and undo.",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    organize = commands.add_parser("organize", help="Sort files into type folders")
    organize.add_argument("folder", type=Path, help="Folder to organize")
    organize.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview moves without changing any files",
    )

    undo = commands.add_parser("undo", help="Undo the most recent organization")
    undo.add_argument("folder", type=Path, help="Folder to restore")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    if args.command == "organize":
        moves = organize_directory(args.folder, dry_run=args.dry_run)
        if not moves:
            print("No files to organize.")
        else:
            for move in moves:
                print(f"{move.source.name} -> {move.destination.parent.name}/{move.destination.name}")
            if args.dry_run:
                print(f"\nDry run: {len(moves)} file(s) would be moved.")
            else:
                print(f"\nOrganized {len(moves)} file(s).")
        return 0

    result = undo_organization(args.folder)
    for move in result.restored:
        print(f"Restored {move.destination.name}")
    for destination in result.conflicts:
        print(f"Conflict: kept {destination}; original name already exists.")
    if not result.restored and not result.conflicts:
        print("Nothing to restore.")
    elif result.conflicts:
        print(f"Restored {len(result.restored)} file(s); {len(result.conflicts)} conflict(s) remain.")
    else:
        print(f"Restored {len(result.restored)} file(s).")
    return 1 if result.conflicts else 0


if __name__ == "__main__":
    raise SystemExit(main())
