# 90-Day Productivity Dashboard

## Project introduction

A local desktop dashboard for following a fixed 90-day personal routine. It combines a daily checklist, focus and break timers, weekly summaries, a consistency heatmap, and short reflection notes. The interface is built with PyQt6; daily records are stored in a local SQLite database.

## What it does

The dashboard tracks five daily checklist areas (GATE CSE, AI and programming, fitness and health, sleep, and distraction control), runs 90-minute focus or 15-minute break sessions, and summarizes recorded activity. Its challenge dates are currently 14 October 2026 through 11 January 2027, inclusive.

## Why it was developed

The project provides one place to make daily study and wellbeing habits visible during a 90-day challenge, without requiring an online account or a separate tracking service.

## Objectives

- Make a daily routine and its completion easy to review.
- Keep focus timing, habit checks, notes, and summaries together.
- Keep the data on the user's own device.

## Key features

- Full-screen PyQt6 interface with a dark, high-contrast theme.
- Five daily checklist items and automatic local saving.
- Focus and break timers, with pause/resume, reset, and mode switching.
- Seven-day totals for focus time, completed focus sessions, habits, and active days.
- A 90-day consistency heatmap and daily reflection notes.
- Keyboard controls: `Esc` toggles full-screen mode; `Space` pauses or resumes the timer.

## How it works

`app.py` creates the Qt window and uses a Qt timer to update the countdown. A small `Store` class creates and reads a SQLite `daily` table for checklist state, focus totals, and notes. Data is written under the user's home directory; no network service or account is used.

## Real-world applications

Use it as a personal visual aid for a time-boxed study plan, a daily habit checklist, or a short focus-and-break routine. It is not a shared planner, clinical tool, or substitute for a calendar or backup system.

## Who can use it

Anyone with a Linux desktop, Python 3, and PyQt6 can run it. The README's packaged-system instructions target Kali Linux; other distributions may need their own Qt package names.

## Technology stack

- Python 3
- PyQt6 for the desktop interface and timer events
- Python's `sqlite3` module for local persistence

## System requirements

- Linux with a graphical desktop session.
- Python 3 and a working Qt/PyQt6 installation.
- Writable space in `~/.local/share/90day-productivity-dashboard/` for the database.

## Installation

### Install from Git

```bash
mkdir -p ~/Applications
git clone https://github.com/thewisex/90day-productivity-dashboard.git \
  ~/Applications/90day-productivity-dashboard
cd ~/Applications/90day-productivity-dashboard
python3 -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install PyQt6
```

If your Python installation does not allow package installation into a virtual environment, use the distribution's supported PyQt6 package instead (on Kali, `sudo apt install python3-pyqt6`) and run with the matching system Python.

### Run the application

```bash
.venv/bin/python app.py
```

`run.sh` is also provided. It prefers `/home/test/venv/bin/python` when that exact path exists, otherwise it uses `/usr/bin/python3`; it does not automatically select the `.venv` shown above.

## Getting started

Launch `app.py`, review the challenge day shown at the top, then use the checklist and timer. The first launch creates the application data directory and SQLite database if needed.

## Step-by-step usage

1. Start the dashboard using the command above.
2. Select each checklist item as it is completed; the state is saved locally.
3. Choose **Start focus** to begin the 90-minute focus timer.
4. Press `Space` or the timer button to pause or resume. Use **Reset** to restart the current timer, or **Switch mode** to move between focus and break.
5. Let a focus timer finish to record the completed session and its focus time. Resetting or switching away before it finishes does not count it as a completed focus session.
6. Use the daily note field for a brief reflection. Notes save automatically.
7. Review the weekly metrics and heatmap to see the recorded days and habits.
8. Press `Esc` to switch between full-screen and windowed display.

## Practical examples

- Start a focus timer for a planned study block, then switch to the break timer when it completes.
- Mark the relevant checklist items at the end of the day and add one sentence about what helped or hindered focus.
- Review the seven-day totals at the end of a week; the dashboard reports recorded activity and does not infer or evaluate performance.

## Project structure

```text
90day-productivity-dashboard/
├── app.py       # PyQt6 interface, timer logic, and SQLite store
├── run.sh       # Convenience launcher with fixed interpreter fallbacks
└── README.md
```

## Configuration

There is no settings screen or separate configuration file. The challenge start date, checklist labels, and focus/break durations are defined in `app.py`; changing them requires editing the source. User records are stored at:

```text
~/.local/share/90day-productivity-dashboard/dashboard.sqlite3
```

To back up records, close the application and copy that database file. Do not copy it while the app is writing to it.

## Troubleshooting

- **`ModuleNotFoundError: PyQt6`:** Install PyQt6 into the same Python environment used to launch the app.
- **The window does not open:** Run it from a graphical desktop session and check the terminal output for Qt/display errors.
- **The launcher uses the wrong Python:** Invoke `.venv/bin/python app.py` directly, or update `run.sh` for your environment.
- **The database cannot be created or updated:** Check that your user can write to `~/.local/share/90day-productivity-dashboard/`.

## Security considerations

The app has no login or network component. Checklist state and reflection notes are stored locally in SQLite without application-level encryption. Anyone with access to the operating-system account or database file may be able to read them; avoid entering sensitive personal information and protect the file with normal account and backup permissions.

## Current limitations

- The challenge dates, checklist, and timer durations are fixed in the source.
- Records are local to one device; there is no synchronization or multi-user mode.
- A focus session is counted as completed only when its timer reaches the end.
- The launcher contains a machine-specific `/home/test/venv` preference.

## Future roadmap

No roadmap or additional features are currently specified. Use the repository's issue tracker to propose changes; suggestions are not commitments.

## Contributing

Bug reports and focused pull requests are welcome. Include the Linux distribution, Python/PyQt6 versions, reproduction steps, and relevant error output. Do not attach your personal SQLite database or reflection notes.

## License

No `LICENSE` file is present in this repository. All rights remain with the applicable copyright holder; obtain permission before redistributing or adapting the code.

## Author and maintainer

Maintainer: [thewisex](https://github.com/thewisex). The repository history records changes.
