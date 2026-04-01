import time
import csv
from pynput import keyboard, mouse
import pygetwindow as gw
import os
import re

data_folder = os.path.join("..", "data")
os.makedirs(data_folder, exist_ok=True)

# ------------------------------------

# Auto-detect next session number

# ------------------------------------

existing_sessions = []

for file in os.listdir(data_folder):
    match = re.match(r"session(\d+)_log.csv", file)
    if match:
        existing_sessions.append(int(match.group(1)))

session_number = max(existing_sessions, default=0) + 1
log_file = os.path.join(data_folder, f"session{session_number}_log.csv")

print(f"Recording Session {session_number}")

# ------------------------------------

# Create log file

# ------------------------------------

with open(log_file, mode="w", newline="") as file:
    writer = csv.writer(file)
    writer.writerow(["timestamp", "event_type"])

# ------------------------------------

# Global state

# ------------------------------------

last_window = None
last_activity_time = time.time()

IDLE_THRESHOLD = 5  # seconds

# ------------------------------------

# Logging function

# ------------------------------------

def log_event(event_type):
    global last_activity_time

    with open(log_file, mode="a", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([time.time(), event_type])

    last_activity_time = time.time()

# ------------------------------------

# Keyboard listener

# ------------------------------------

def on_press(key):
    log_event("keypress")

# ------------------------------------

# Mouse listeners

# ------------------------------------

def on_click(x, y, button, pressed):
    if pressed:
        log_event("mouse_click")

def on_scroll(x, y, dx, dy):
    log_event("scroll")

# ------------------------------------

# Extract clean app name

# ------------------------------------

def extract_app_name(title):
    if not title:
        return "unknown"
    parts = title.split("-")
    app = parts[-1].strip().lower()
    
    if "chrome" in app:
        return "chrome"
    if "edge" in app:
        return "edge"
    if "firefox" in app:
        return "firefox"
    if "visual studio code" in app or "code" in app:
        return "vscode"
    if "acrobat" in app:
        return "acrobat"
    if "notepad" in app:
        return "notepad"
    if "word" in app:
        return "word"
    if "excel" in app:
        return "excel"
    if "explorer" in app:
        return "explorer"

    return app

# ------------------------------------

# Window + app tracking

# ------------------------------------

def track_window():
    global last_window

    while True:

        try:
            current_window = gw.getActiveWindow()

            if current_window:

                title = current_window.title

                if title != last_window:
                    last_window = title

                    log_event("window_switch")

                    app = extract_app_name(title)
                    log_event(f"app_switch:{app}")

        except:
            pass

    # ------------------------------------
    # Idle detection
    # ------------------------------------

        if time.time() - last_activity_time > IDLE_THRESHOLD:
            log_event("idle")

        time.sleep(0.5)

# ------------------------------------

# Start listeners

# ------------------------------------

keyboard_listener = keyboard.Listener(on_press=on_press)

mouse_listener = mouse.Listener(
    on_click=on_click,
    on_scroll=on_scroll
)

keyboard_listener.start()
mouse_listener.start()

print("Logging started... Press Ctrl+C to stop.")

track_window()