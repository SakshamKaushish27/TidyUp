# TidyUp

TidyUp is a command-line tool that sorts files in a messy folder into
categories such as Images, Documents, Videos, Audio, Archives, Code, and Other.
It supports a dry-run preview and can undo the most recent organization.

## Requirements

- Python 3.10 or newer

Install the test dependency with:

```powershell
python -m pip install -r requirements.txt
```

## Usage

Run commands from this project folder:

```powershell
python -m tidyup.cli organize "C:\Users\you\Downloads" --dry-run
python -m tidyup.cli organize "C:\Users\you\Downloads"
python -m tidyup.cli undo "C:\Users\you\Downloads"
```

The tool only organizes files directly inside the selected folder; it does not
recurse into subfolders. Unknown extensions go into `Other`. Existing files are
never overwritten: a numbered suffix is added when a destination name is taken.
Undo restores the last run and leaves a moved file in place if its original name
has since been reused. The undo history is stored in
`.tidyup-undo.json` inside the selected folder.

## Tests

```powershell
python -m pytest
```
