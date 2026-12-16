"""Plan, perform, and undo file organization."""

from __future__ import annotations

import json
import os
import shutil
import tempfile
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

from tidyup.categories import CATEGORY_NAMES, category_for

UNDO_FILENAME = ".tidyup-undo.json"


@dataclass(frozen=True)
class Move:
    source: Path
    destination: Path


@dataclass
class UndoResult:
    restored: list[Move]
    conflicts: list[Path]


def _validate_directory(directory: Path) -> Path:
    directory = Path(directory).expanduser()
    if not directory.exists():
        raise FileNotFoundError(f"Folder does not exist: {directory}")
    if not directory.is_dir():
        raise NotADirectoryError(f"Not a folder: {directory}")
    return directory


def _nonconflicting_path(destination: Path, reserved: set[str]) -> Path:
    candidate = destination
    index = 1
    while candidate.exists() or str(candidate).casefold() in reserved:
        candidate = destination.with_name(
            f"{destination.stem} ({index}){destination.suffix}"
        )
        index += 1
    reserved.add(str(candidate).casefold())
    return candidate


def plan_organization(directory: Path) -> list[Move]:
    """Return the top-level file moves without changing the folder."""
    directory = _validate_directory(directory)
    reserved: set[str] = set()
    moves = []
    for source in sorted(directory.iterdir(), key=lambda path: path.name.casefold()):
        if source.name == UNDO_FILENAME or source.is_symlink() or not source.is_file():
            continue
        destination = _nonconflicting_path(
            directory / category_for(source) / source.name, reserved
        )
        moves.append(Move(source=source, destination=destination))
    return moves


def _manifest_entries(moves: list[Move]) -> list[dict[str, str]]:
    return [
        {
            "source": move.source.name,
            "destination": move.destination.relative_to(
                move.source.parent
            ).as_posix(),
        }
        for move in moves
    ]


def _write_manifest(directory: Path, moves: list[Move]) -> None:
    manifest = directory / UNDO_FILENAME
    file_name = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=directory,
            prefix=".tidyup-",
            suffix=".tmp",
            delete=False,
        ) as file:
            file_name = file.name
            json.dump({"moves": _manifest_entries(moves)}, file, indent=2)
            file.write("\n")
        os.replace(file_name, manifest)
    except Exception:
        if file_name is not None:
            Path(file_name).unlink(missing_ok=True)
        raise


def _remove_manifest(directory: Path) -> None:
    manifest = directory / UNDO_FILENAME
    if manifest.exists():
        manifest.unlink()


def _load_manifest(directory: Path) -> list[dict[str, str]]:
    manifest = directory / UNDO_FILENAME
    try:
        data = json.loads(manifest.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise ValueError(f"Invalid undo history: {manifest}") from error

    if not isinstance(data, dict) or not isinstance(data.get("moves"), list):
        raise ValueError(f"Invalid undo history: {manifest}")

    entries = []
    for entry in data["moves"]:
        if not isinstance(entry, dict):
            raise ValueError(f"Invalid undo history: {manifest}")
        source = entry.get("source")
        destination = entry.get("destination")
        relative_destination = PurePosixPath(destination) if isinstance(
            destination, str
        ) else None
        if (
            not isinstance(source, str)
            or Path(source).name != source
            or source in {".", ".."}
            or "\\" in source
            or relative_destination is None
            or relative_destination.is_absolute()
            or len(relative_destination.parts) != 2
            or relative_destination.parts[0] not in CATEGORY_NAMES
            or relative_destination.parts[1] in {"", ".", ".."}
            or "\\" in relative_destination.parts[1]
        ):
            raise ValueError(f"Invalid undo history: {manifest}")
        entries.append({"source": source, "destination": destination})
    return entries


def _entries_as_moves(directory: Path, entries: list[dict[str, str]]) -> list[Move]:
    return [
        Move(
            source=directory / entry["source"],
            destination=directory.joinpath(
                *PurePosixPath(entry["destination"]).parts
            ),
        )
        for entry in entries
    ]


def organize_directory(directory: Path, dry_run: bool = False) -> list[Move]:
    """Organize top-level files and record successful moves for undo."""
    moves = plan_organization(directory)
    if dry_run:
        return moves

    directory = _validate_directory(directory)
    manifest_moves: list[Move] = []
    try:
        _write_manifest(directory, manifest_moves)
        for move in moves:
            if move.destination.exists():
                raise FileExistsError(
                    f"Destination appeared during organization: {move.destination}"
                )
            move.destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(move.source), str(move.destination))
            manifest_moves.append(move)
            _write_manifest(directory, manifest_moves)

        
    except Exception:
        if not manifest_moves:
            _remove_manifest(directory)
        raise

    if not manifest_moves:
        _remove_manifest(directory)
    return moves


def undo_organization(directory: Path) -> UndoResult:
    """Restore files from the most recent organization run."""
    directory = _validate_directory(directory)
    manifest = directory / UNDO_FILENAME
    if not manifest.exists():
        raise FileNotFoundError(f"No TidyUp undo history in: {directory}")

    entries = _load_manifest(directory)
    restored = []
    remaining = entries.copy()
    conflicts = []

    for entry in reversed(entries):
        source = directory / entry["source"]
        destination = directory.joinpath(*PurePosixPath(entry["destination"]).parts)
        if destination.exists() and source.exists():
            conflicts.append(destination)
            continue
        if destination.exists():
            shutil.move(str(destination), str(source))
            restored.append(Move(source=destination, destination=source))
        remaining.remove(entry)
        _write_manifest(directory, _entries_as_moves(directory, remaining))

    if remaining:
        _write_manifest(directory, _entries_as_moves(directory, remaining))
    else:
        _remove_manifest(directory)
    return UndoResult(restored=restored, conflicts=conflicts)


#Will add sorting option