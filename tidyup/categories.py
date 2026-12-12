"""File extension categories used by TidyUp."""

from pathlib import Path

CATEGORY_EXTENSIONS = {
    "Images": {
        ".bmp", ".gif", ".ico", ".jpeg", ".jpg", ".png", ".svg", ".tif",
        ".tiff", ".webp",
    },
    "Documents": {
        ".csv", ".doc", ".docx", ".md", ".odt", ".pdf", ".ppt", ".pptx",
        ".rtf", ".txt", ".xls", ".xlsx",
    },
    "Videos": {
        ".avi", ".flv", ".m4v", ".mkv", ".mov", ".mp4", ".mpeg", ".mpg",
        ".webm", ".wmv",
    },
    "Audio": {
        ".aac", ".flac", ".m4a", ".mp3", ".ogg", ".wav", ".wma",
    },
    "Archives": {
        ".7z", ".bz2", ".gz", ".rar", ".tar", ".zip",
    },
    "Code": {
        ".bat", ".c", ".cpp", ".cs", ".css", ".go", ".h", ".html", ".java",
        ".js", ".json", ".py", ".ps1", ".rs", ".sh", ".ts", ".xml", ".yaml",
        ".yml",
    },
}

CATEGORY_NAMES = frozenset(CATEGORY_EXTENSIONS) | {"Other"}


def category_for(path: Path) -> str:
    """Return the category for a file, or Other when its extension is unknown."""
    extension = path.suffix.lower()
    for category, extensions in CATEGORY_EXTENSIONS.items():
        if extension in extensions:
            return category
    return "Other"
