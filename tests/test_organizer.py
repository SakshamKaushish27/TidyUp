import json

import pytest

from tidyup.organizer import (
    UNDO_FILENAME,
    organize_directory,
    plan_organization,
    undo_organization,
)


def test_dry_run_previews_moves_without_changing_files(tmp_path):
    image = tmp_path / "photo.JPG"
    image.write_text("image")
    folder = tmp_path / "folder"
    folder.mkdir()

    moves = organize_directory(tmp_path, dry_run=True)

    assert [(move.source.name, move.destination.parent.name) for move in moves] == [
        ("photo.JPG", "Images")
    ]
    assert image.exists()
    assert folder.exists()
    assert not (tmp_path / UNDO_FILENAME).exists()
    assert not (tmp_path / "Images").exists()


def test_organize_handles_collisions_and_undo_restores_files(tmp_path):
    (tmp_path / "Images").mkdir()
    (tmp_path / "Images" / "photo.jpg").write_text("existing")
    original = tmp_path / "photo.jpg"
    original.write_text("new")
    document = tmp_path / "notes.pdf"
    document.write_text("document")

    moves = organize_directory(tmp_path)

    assert (tmp_path / "Images" / "photo (1).jpg").read_text() == "new"
    assert (tmp_path / "Documents" / "notes.pdf").read_text() == "document"
    assert len(moves) == 2

    result = undo_organization(tmp_path)

    assert len(result.restored) == 2
    assert result.conflicts == []
    assert original.read_text() == "new"
    assert document.read_text() == "document"
    assert (tmp_path / "Images" / "photo.jpg").read_text() == "existing"
    assert not (tmp_path / "Images" / "photo (1).jpg").exists()
    assert not (tmp_path / UNDO_FILENAME).exists()


def test_undo_keeps_conflicting_file_in_history(tmp_path):
    original = tmp_path / "notes.txt"
    original.write_text("original")
    other_original = tmp_path / "another.txt"
    other_original.write_text("also original")
    organize_directory(tmp_path)
    original.write_text("new file")

    result = undo_organization(tmp_path)

    assert len(result.restored) == 1
    assert other_original.read_text() == "also original"
    assert result.conflicts == [tmp_path / "Documents" / "notes.txt"]
    assert original.read_text() == "new file"
    assert json.loads((tmp_path / UNDO_FILENAME).read_text())["moves"] == [
        {"source": "notes.txt", "destination": "Documents/notes.txt"}
    ]


def test_invalid_folder_and_missing_undo_history_are_reported(tmp_path):
    file_path = tmp_path / "not-a-folder"
    file_path.write_text("file")

    with pytest.raises(NotADirectoryError):
        plan_organization(file_path)
    with pytest.raises(FileNotFoundError, match="No TidyUp undo history"):
        undo_organization(tmp_path)
