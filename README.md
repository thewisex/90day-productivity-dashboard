# 90-Day Productivity Dashboard

A full-screen, local-first Python desktop dashboard for Kali Linux using PyQt6 and SQLite.

## Included
- Futuristic black / emerald / cyan interface
- 90-day date-based challenge beginning **14 October 2026**
- Day 1 is 14 Oct 2026; Day 90 is 11 Jan 2027 (inclusive)
- Daily checklist: GATE CSE, AI & programming, Fitness & health, Sleep, Distraction control
- 90-minute focus timer and 15-minute break timer
- Seven-day stats: focused time, completed sessions, habits completed, active days
- 90-day consistency heatmap
- Daily reflection notes
- Persistent local SQLite storage

## Requirements
- Kali Linux
- Python 3
- PyQt6

## Install on Kali Linux

Recommended setup using your existing shared virtual environment at `/home/test/venv`:

```bash
sudo apt update
sudo apt install -y python3-venv
mkdir -p ~/Applications
cd ~/Applications/90day-productivity-dashboard
/home/test/venv/bin/python -m pip install PyQt6
/home/test/venv/bin/python app.py
```

If `/home/test/venv` does not exist yet, create it once and then install PyQt6:

```bash
python3 -m venv /home/test/venv
/home/test/venv/bin/python -m pip install --upgrade pip
/home/test/venv/bin/python -m pip install PyQt6
```

Alternative: install Kali's packaged PyQt6 and use the system Python:

```bash
sudo apt install -y python3-pyqt6
/usr/bin/python3 ~/Applications/90day-productivity-dashboard/app.py
```

## Install to `~/Applications` from the ZIP

Extract the ZIP, then move the project folder:

```bash
mkdir -p ~/Applications
unzip 90day-productivity-dashboard.zip
mv 90day-productivity-dashboard ~/Applications/
cd ~/Applications/90day-productivity-dashboard
python3 app.py
```

If you extracted the ZIP into a directory that already contains a folder with that name, move the extracted folder rather than overwriting existing work.

## Optional desktop launcher

After placing the project in `~/Applications/90day-productivity-dashboard`, run:

```bash
mkdir -p ~/.local/share/applications
cat > ~/.local/share/applications/90day-productivity-dashboard.desktop <<'EOF'
[Desktop Entry]
Type=Application
Name=90-Day Productivity Dashboard
Comment=Full-screen 90-day self-improvement dashboard
Exec=/usr/bin/python3 /home/test/Applications/90day-productivity-dashboard/app.py
Path=/home/test/Applications/90day-productivity-dashboard
Terminal=false
Categories=Utility;Office;
EOF
chmod +x ~/.local/share/applications/90day-productivity-dashboard.desktop
```

If your home directory is not `/home/test`, replace `/home/test` in `Exec` and `Path` with your actual home path. The app is configured for manual launch and does not add itself to startup.

## Controls
- `Esc`: toggle full-screen / windowed mode
- `Space`: pause or resume the timer
- Start focus / Start break: start timer
- Reset: reset current timer
- Switch mode: switch between focus and break

## Data and privacy
Data is stored only on your device at:

```text
~/.local/share/90day-productivity-dashboard/dashboard.sqlite3
```

The app does not require an account or network connection. To back up your data, close the app and copy that SQLite file somewhere safe.

## Notes
- Checklist and reflection notes save automatically.
- Completed focus time is saved when a full focus session finishes. Resetting or switching away before the timer ends does not count that session as completed.
- The date-based challenge uses the system's local date. If you launch it before 14 October 2026, it shows how many days remain; after the 90-day period, it shows challenge complete.
