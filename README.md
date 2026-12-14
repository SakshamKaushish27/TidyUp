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



## ScreenShots

<img width="490" height="632" alt="image" src="https://github.com/user-attachments/assets/4cd35013-8e8c-4f62-bfbb-11af558091e3" />
<img width="779" height="339" alt="image" src="https://github.com/user-attachments/assets/20a109e2-bc37-4b58-bcaa-3ebeeef00546" />
<img width="591" height="590" alt="image" src="https://github.com/user-attachments/assets/101fd60d-a528-4560-bb0e-a69386b989f6" />


## Further Expansion:
|Date| Feature|
| --- | --- |
|14 Dec| Added a simple summary feature inside the cli.py file to make it better|



## Tests

```powershell
python -m pytest
```
