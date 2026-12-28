#!/usr/bin/env python3
"""90-Day Productivity Dashboard — PyQt6, SQLite, local-first."""
from __future__ import annotations

import os
import sys
import sqlite3
from datetime import date, datetime, timedelta
from pathlib import Path

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont, QKeySequence, QShortcut
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QFrame, QProgressBar, QCheckBox, QTextEdit, QMessageBox,
    QSizePolicy, QSpacerItem
)

APP_NAME = "90-Day Productivity Dashboard"
START_DATE = date(2026, 10, 14)
CHALLENGE_DAYS = 90
FOCUS_SECONDS = 90 * 60
BREAK_SECONDS = 15 * 60
HABITS = [
    ("GATE CSE", "Focused study and PYQs"),
    ("AI & programming", "Learn, practise, or build"),
    ("Fitness & health", "Movement, exercise, or a walk"),
    ("Sleep", "Protect a consistent sleep routine"),
    ("Distraction control", "Keep social media and games intentional"),
]

DATA_DIR = Path.home() / ".local" / "share" / "90day-productivity-dashboard"
DB_PATH = DATA_DIR / "dashboard.sqlite3"


def day_number(today: date) -> int:
    return (today - START_DATE).days + 1


def date_label(d: date) -> str:
    return d.strftime("%a, %d %b %Y")


class Store:
    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(str(path))
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS daily (
                day TEXT PRIMARY KEY,
                checks TEXT NOT NULL DEFAULT '',
                focus_seconds INTEGER NOT NULL DEFAULT 0,
                sessions INTEGER NOT NULL DEFAULT 0,
                note TEXT NOT NULL DEFAULT ''
            )
        """)
        self.db.commit()

    def row(self, d: date):
        key = d.isoformat()
        row = self.db.execute("SELECT * FROM daily WHERE day=?", (key,)).fetchone()
        if row is None:
            self.db.execute("INSERT OR IGNORE INTO daily(day) VALUES(?)", (key,))
            self.db.commit()
            row = self.db.execute("SELECT * FROM daily WHERE day=?", (key,)).fetchone()
        return row

    def checks(self, d: date) -> set[str]:
        raw = self.row(d)["checks"]
        return set(filter(None, raw.split(",")))

    def set_check(self, d: date, name: str, checked: bool):
        checks = self.checks(d)
        if checked:
            checks.add(name)
        else:
            checks.discard(name)
        self.db.execute("UPDATE daily SET checks=? WHERE day=?",
                        (",".join(sorted(checks)), d.isoformat()))
        self.db.commit()

    def add_focus(self, d: date, seconds: int):
        self.row(d)
        self.db.execute(
            "UPDATE daily SET focus_seconds=focus_seconds+?, sessions=sessions+1 WHERE day=?",
            (seconds, d.isoformat())
        )
        self.db.commit()

    def note(self, d: date) -> str:
        return self.row(d)["note"]

    def set_note(self, d: date, note: str):
        self.db.execute("UPDATE daily SET note=? WHERE day=?", (note, d.isoformat()))
        self.db.commit()

    def stats(self, start: date, end: date):
        rows = self.db.execute(
            "SELECT day, checks, focus_seconds, sessions FROM daily WHERE day BETWEEN ? AND ?",
            (start.isoformat(), end.isoformat())
        ).fetchall()
        checked_days = 0
        total_checks = 0
        focus = 0
        sessions = 0
        for row in rows:
            count = len(set(filter(None, row["checks"].split(","))))
            total_checks += count
            if count:
                checked_days += 1
            focus += row["focus_seconds"]
            sessions += row["sessions"]
        return {"days_logged": checked_days, "checks": total_checks,
                "focus_seconds": focus, "sessions": sessions}

    def close(self):
        self.db.close()


class Card(QFrame):
    def __init__(self, title: str = "", parent=None):
        super().__init__(parent)
        self.setObjectName("card")
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(20, 18, 20, 18)
        self.layout.setSpacing(12)
        if title:
            label = QLabel(title.upper())
            label.setObjectName("eyebrow")
            self.layout.addWidget(label)


class Dashboard(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(APP_NAME)
        self.store = Store(DB_PATH)
        self.today = date.today()
        self.timer = QTimer(self)
        self.timer.setInterval(1000)
        self.timer.timeout.connect(self.tick)
        self.timer_mode = "focus"
        self.remaining = FOCUS_SECONDS
        self.running = False
        self.session_elapsed = 0

        root = QWidget()
        root.setObjectName("root")
        self.setCentralWidget(root)
        outer = QVBoxLayout(root)
        outer.setContentsMargins(28, 22, 28, 20)
        outer.setSpacing(16)

        # Header
        header = QHBoxLayout()
        brand = QVBoxLayout()
        eyebrow = QLabel("PERSONAL COMMAND CENTER  /  90-DAY RESET")
        eyebrow.setObjectName("eyebrow")
        brand.addWidget(eyebrow)
        title = QLabel("90 DAYS. ONE MISSION.")
        title.setObjectName("heroTitle")
        brand.addWidget(title)
        subtitle = QLabel("Build the person your future requires.")
        subtitle.setObjectName("muted")
        brand.addWidget(subtitle)
        header.addLayout(brand, 1)

        self.day_label = QLabel()
        self.day_label.setObjectName("dayNumber")
        self.day_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        header.addWidget(self.day_label)
        outer.addLayout(header)

        self.challenge_bar = QProgressBar()
        self.challenge_bar.setObjectName("challengeBar")
        self.challenge_bar.setTextVisible(False)
        self.challenge_bar.setFixedHeight(8)
        outer.addWidget(self.challenge_bar)

        # Main dashboard grid
        grid = QGridLayout()
        grid.setHorizontalSpacing(16)
        grid.setVerticalSpacing(16)
        grid.setColumnStretch(0, 5)
        grid.setColumnStretch(1, 4)
        grid.setRowStretch(0, 1)
        grid.setRowStretch(1, 1)
        outer.addLayout(grid, 1)

        # Today's mission card
        mission = Card("Today's mission")
        self.mission_count = QLabel("0 / 5")
        self.mission_count.setObjectName("metric")
        mission.layout.addWidget(self.mission_count)
        self.mission_bar = QProgressBar()
        self.mission_bar.setObjectName("missionBar")
        self.mission_bar.setTextVisible(False)
        self.mission_bar.setFixedHeight(6)
        mission.layout.addWidget(self.mission_bar)
        self.checkboxes = {}
        for name, desc in HABITS:
            line = QHBoxLayout()
            cb = QCheckBox(name)
            cb.setObjectName("habitCheck")
            cb.stateChanged.connect(lambda state, n=name: self.check_changed(n, state))
            self.checkboxes[name] = cb
            line.addWidget(cb, 1)
            detail = QLabel(desc)
            detail.setObjectName("mutedSmall")
            detail.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            line.addWidget(detail)
            mission.layout.addLayout(line)
        grid.addWidget(mission, 0, 0, 2, 1)

        # Timer card
        timer_card = Card("Deep work")
        timer_head = QHBoxLayout()
        self.mode_label = QLabel("FOCUS SESSION")
        self.mode_label.setObjectName("eyebrow")
        timer_head.addWidget(self.mode_label)
        timer_head.addStretch()
        self.session_label = QLabel("90 MIN FOCUS")
        self.session_label.setObjectName("tag")
        timer_head.addWidget(self.session_label)
        timer_card.layout.addLayout(timer_head)
        self.timer_label = QLabel("90:00")
        self.timer_label.setObjectName("timerDigits")
        self.timer_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        timer_card.layout.addWidget(self.timer_label)
        self.timer_progress = QProgressBar()
        self.timer_progress.setObjectName("timerBar")
        self.timer_progress.setTextVisible(False)
        self.timer_progress.setFixedHeight(6)
        timer_card.layout.addWidget(self.timer_progress)
        buttons = QHBoxLayout()
        self.start_button = QPushButton("▶  Start focus")
        self.start_button.setObjectName("primaryButton")
        self.start_button.clicked.connect(self.toggle_timer)
        self.reset_button = QPushButton("Reset")
        self.reset_button.setObjectName("secondaryButton")
        self.reset_button.clicked.connect(self.reset_timer)
        self.skip_button = QPushButton("Switch mode")
        self.skip_button.setObjectName("secondaryButton")
        self.skip_button.clicked.connect(self.switch_mode)
        buttons.addWidget(self.start_button, 2)
        buttons.addWidget(self.reset_button)
        buttons.addWidget(self.skip_button)
        timer_card.layout.addLayout(buttons)
        self.focus_today_label = QLabel("Today: 0m focused  ·  0 sessions")
        self.focus_today_label.setObjectName("muted")
        timer_card.layout.addWidget(self.focus_today_label)
        grid.addWidget(timer_card, 0, 1)

        # Stats card
        stats = Card("Progress snapshot")
        stats_grid = QGridLayout()
        stats_grid.setHorizontalSpacing(12)
        stats_grid.setVerticalSpacing(10)
        self.stat_values = {}
        for idx, (key, label) in enumerate([
            ("focus", "FOCUS TIME · 7 DAYS"),
            ("sessions", "SESSIONS · 7 DAYS"),
            ("checks", "HABITS DONE · 7 DAYS"),
            ("logged", "ACTIVE DAYS · 7 DAYS"),
        ]):
            value = QLabel("0")
            value.setObjectName("statValue")
            caption = QLabel(label)
            caption.setObjectName("mutedSmall")
            box = QVBoxLayout()
            box.addWidget(value)
            box.addWidget(caption)
            stats_grid.addLayout(box, idx // 2, idx % 2)
            self.stat_values[key] = value
        stats.layout.addLayout(stats_grid)
        self.weekly_note = QLabel("Small actions compound. Review your week, then adjust.")
        self.weekly_note.setObjectName("muted")
        self.weekly_note.setWordWrap(True)
        stats.layout.addWidget(self.weekly_note)
        grid.addWidget(stats, 1, 1)

        # Bottom area: consistency map + notes
        bottom = QHBoxLayout()
        bottom.setSpacing(16)
        heat_card = Card("90-day consistency map")
        self.heatmap = QGridLayout()
        self.heatmap.setHorizontalSpacing(5)
        self.heatmap.setVerticalSpacing(5)
        heat_card.layout.addLayout(self.heatmap)
        heat_legend = QLabel("Each square is a day · brighter means more habits completed")
        heat_legend.setObjectName("mutedSmall")
        heat_card.layout.addWidget(heat_legend)
        bottom.addWidget(heat_card, 3)

        notes_card = Card("Daily reflection")
        self.note_edit = QTextEdit()
        self.note_edit.setObjectName("notes")
        self.note_edit.setPlaceholderText("What went well? What is the one improvement for tomorrow?")
        self.note_edit.setMaximumHeight(100)
        self.note_edit.textChanged.connect(self.save_note)
        notes_card.layout.addWidget(self.note_edit)
        self.save_status = QLabel("Saved locally on this device")
        self.save_status.setObjectName("mutedSmall")
        notes_card.layout.addWidget(self.save_status)
        bottom.addWidget(notes_card, 2)
        outer.addLayout(bottom)

        footer = QHBoxLayout()
        self.date_status = QLabel()
        self.date_status.setObjectName("mutedSmall")
        footer.addWidget(self.date_status)
        footer.addStretch()
        quote = QLabel("DISCIPLINE OVER MOTIVATION  ·  PROGRESS OVER PERFECTION")
        quote.setObjectName("footerQuote")
        footer.addWidget(quote)
        outer.addLayout(footer)

        self.setStyleSheet(self.stylesheet())
        QShortcut(QKeySequence("Escape"), self, activated=self.toggle_fullscreen)
        QShortcut(QKeySequence("Space"), self, activated=self.keyboard_timer_toggle)
        self.refresh_all()
        self.load_note()
        self.showFullScreen()

    def stylesheet(self):
        return """
        QWidget#root { background: #080D13; color: #EAF2F7; font-family: "Inter", "Noto Sans", sans-serif; }
        QFrame#card { background: #101B24; border: 1px solid #243541; border-radius: 16px; }
        QLabel#eyebrow { color: #7F9BAB; font-size: 10px; font-weight: 700; letter-spacing: 2px; }
        QLabel#heroTitle { color: #F4F8FB; font-size: 30px; font-weight: 800; letter-spacing: 1px; }
        QLabel#muted { color: #8DA4B3; font-size: 12px; }
        QLabel#mutedSmall { color: #8097A6; font-size: 10px; }
        QLabel#dayNumber { color: #65F0B0; font-size: 29px; font-weight: 800; }
        QLabel#metric { color: #FFFFFF; font-size: 25px; font-weight: 800; }
        QLabel#timerDigits { color: #65F0B0; font-size: 48px; font-weight: 800; letter-spacing: 2px; padding: 3px; }
        QLabel#tag { background: #17392F; color: #8CF7C4; border-radius: 7px; padding: 5px 9px; font-size: 10px; font-weight: 700; }
        QLabel#statValue { color: #F4F8FB; font-size: 22px; font-weight: 800; }
        QLabel#footerQuote { color: #65F0B0; font-size: 10px; font-weight: 700; letter-spacing: 1px; }
        QProgressBar { background: #22313C; border: none; border-radius: 3px; }
        QProgressBar::chunk { background: #65F0B0; border-radius: 3px; }
        QProgressBar#missionBar::chunk { background: #54CFE8; }
        QProgressBar#timerBar::chunk { background: #65F0B0; }
        QCheckBox#habitCheck { spacing: 10px; color: #E4EDF2; font-size: 13px; font-weight: 600; padding: 4px 0; }
        QCheckBox#habitCheck::indicator { width: 17px; height: 17px; border: 1px solid #476171; border-radius: 5px; background: #0B141B; }
        QCheckBox#habitCheck::indicator:checked { background: #65F0B0; border: 1px solid #65F0B0; }
        QPushButton { border-radius: 8px; padding: 10px 13px; font-size: 11px; font-weight: 700; }
        QPushButton#primaryButton { background: #65F0B0; color: #062016; border: none; }
        QPushButton#primaryButton:hover { background: #85F8C3; }
        QPushButton#secondaryButton { background: #172630; color: #C5D6E0; border: 1px solid #2C414F; }
        QPushButton#secondaryButton:hover { background: #203542; }
        QTextEdit#notes { background: #0B141B; color: #DCE8EF; border: 1px solid #2A3D49; border-radius: 9px; padding: 10px; font-size: 12px; }
        QScrollBar:vertical { width: 8px; background: #0B141B; }
        """

    def challenge_text(self):
        n = day_number(self.today)
        end = START_DATE + timedelta(days=CHALLENGE_DAYS - 1)
        if n < 1:
            return f"STARTS IN {abs(n)} DAYS", 0
        if n > CHALLENGE_DAYS:
            return "90-DAY CHALLENGE COMPLETE", 100
        return f"DAY {n:02d} / {CHALLENGE_DAYS}", round(n / CHALLENGE_DAYS * 100)

    def refresh_all(self):
        n = day_number(self.today)
        label, pct = self.challenge_text()
        self.day_label.setText(label)
        self.challenge_bar.setValue(pct)
        self.date_status.setText(f"{date_label(self.today)}  ·  Challenge: {date_label(START_DATE)} — {date_label(START_DATE + timedelta(days=89))}")
        self.refresh_checks()
        self.refresh_stats()
        self.refresh_heatmap()
        self.refresh_focus_today()

    def refresh_checks(self):
        checked = self.store.checks(self.today)
        for name, cb in self.checkboxes.items():
            cb.blockSignals(True)
            cb.setChecked(name in checked)
            cb.blockSignals(False)
        count = len(checked)
        self.mission_count.setText(f"{count} / {len(HABITS)}")
        self.mission_bar.setRange(0, len(HABITS))
        self.mission_bar.setValue(count)

    def check_changed(self, name, state):
        self.store.set_check(self.today, name, state == Qt.CheckState.Checked.value)
        self.refresh_checks()
        self.refresh_heatmap()
        self.refresh_stats()

    def refresh_stats(self):
        start = self.today - timedelta(days=6)
        data = self.store.stats(start, self.today)
        mins = data["focus_seconds"] // 60
        hours, minutes = divmod(mins, 60)
        self.stat_values["focus"].setText(f"{hours}h {minutes:02d}m")
        self.stat_values["sessions"].setText(str(data["sessions"]))
        self.stat_values["checks"].setText(str(data["checks"]))
        self.stat_values["logged"].setText(str(data["days_logged"]))

    def refresh_focus_today(self):
        data = self.store.stats(self.today, self.today)
        mins = data["focus_seconds"] // 60
        self.focus_today_label.setText(f"Today: {mins}m focused  ·  {data['sessions']} completed sessions")

    def refresh_heatmap(self):
        while self.heatmap.count():
            item = self.heatmap.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()
        for i in range(CHALLENGE_DAYS):
            d = START_DATE + timedelta(days=i)
            checks = len(self.store.checks(d)) if d <= date.today() else 0
            colors = ["#1B2A35", "#1B5545", "#278565", "#42C78D", "#65F0B0", "#B3FFDA"]
            color = colors[min(checks, 5)]
            if d == self.today:
                border = "2px solid #55DDF3"
            else:
                border = "1px solid #243541"
            cell = QFrame()
            cell.setFixedSize(13, 13)
            cell.setToolTip(f"{d.isoformat()} — {checks}/5 habits")
            cell.setStyleSheet(f"background:{color}; border:{border}; border-radius:3px;")
            row, col = divmod(i, 30)
            self.heatmap.addWidget(cell, row, col)

    def load_note(self):
        self.note_edit.blockSignals(True)
        self.note_edit.setPlainText(self.store.note(self.today))
        self.note_edit.blockSignals(False)

    def save_note(self):
        self.store.set_note(self.today, self.note_edit.toPlainText())
        self.save_status.setText("Saved locally · " + datetime.now().strftime("%H:%M"))

    def toggle_timer(self):
        if self.running:
            self.timer.stop()
            self.running = False
            self.start_button.setText("▶  Resume")
        else:
            self.timer.start()
            self.running = True
            self.start_button.setText("Ⅱ  Pause")
        self.update_timer_display()

    def keyboard_timer_toggle(self):
        self.toggle_timer()

    def reset_timer(self):
        self.timer.stop()
        self.running = False
        self.remaining = FOCUS_SECONDS if self.timer_mode == "focus" else BREAK_SECONDS
        self.session_elapsed = 0
        self.start_button.setText("▶  Start focus" if self.timer_mode == "focus" else "▶  Start break")
        self.update_timer_display()

    def switch_mode(self):
        self.timer.stop()
        self.running = False
        self.timer_mode = "break" if self.timer_mode == "focus" else "focus"
        self.remaining = FOCUS_SECONDS if self.timer_mode == "focus" else BREAK_SECONDS
        self.session_elapsed = 0
        self.mode_label.setText("FOCUS SESSION" if self.timer_mode == "focus" else "RECOVERY BREAK")
        self.session_label.setText("90 MIN FOCUS" if self.timer_mode == "focus" else "15 MIN BREAK")
        self.start_button.setText("▶  Start focus" if self.timer_mode == "focus" else "▶  Start break")
        self.update_timer_display()

    def tick(self):
        if self.remaining > 0:
            self.remaining -= 1
            if self.timer_mode == "focus":
                self.session_elapsed += 1
            self.update_timer_display()
        if self.remaining <= 0:
            self.timer.stop()
            self.running = False
            if self.timer_mode == "focus":
                self.store.add_focus(self.today, self.session_elapsed)
                self.refresh_stats()
                self.refresh_focus_today()
                QMessageBox.information(self, "Focus session complete", "Excellent work. Your focus session has been saved.")
            else:
                QMessageBox.information(self, "Break complete", "Time to return to your next focused session.")
            self.switch_mode()

    def update_timer_display(self):
        mins, secs = divmod(max(0, self.remaining), 60)
        self.timer_label.setText(f"{mins:02d}:{secs:02d}")
        total = FOCUS_SECONDS if self.timer_mode == "focus" else BREAK_SECONDS
        self.timer_progress.setRange(0, total)
        self.timer_progress.setValue(total - self.remaining)

    def toggle_fullscreen(self):
        if self.isFullScreen():
            self.showNormal()
        else:
            self.showFullScreen()

    def closeEvent(self, event):
        self.timer.stop()
        self.store.close()
        event.accept()


def main():
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setFont(QFont("Noto Sans", 10))
    window = Dashboard()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
