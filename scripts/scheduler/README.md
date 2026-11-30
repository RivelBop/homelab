# Scheduler

## Setup

1. Create the virtual environment:

```bash
python -m venv .venv
```

2. Install third-party packages:

```bash
python -m pip install Nuitka zstandard
```

3. Execute the script:

```bash
python src/main.py
```

## Distribution

```bash
python -m nuitka --mode=onefile src/main.py
```

## Schedule File Syntax

```text
# Comment
[mon...sun]-[mon...sun] [00...23]:[00...59]
[terminal command]

# Comment
[mon...sun] [00...23]:[00...59]
[terminal command]

...
```
