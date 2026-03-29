# Window Resizer - System Tray Application

A Windows background application that resizes windows to streaming service presets.

## Features

- Runs in system tray (bottom-right corner)
- Resizes windows to streaming service sizes:
  - Twitch: 1920x1080, 1280x720
  - YouTube: 1920x1080, 1280x720, 854x480
  - Facebook: 1920x1080, 1280x720
  - TikTok: 1080x1920, 720x1280 (vertical)
  - Instagram: 1080x1080, 1080x1920
  - Discord: 1920x1080
  - Custom size option
- Right-click menu with window selection
- Hotkey support: Ctrl+Shift+R shows menu
- Force show windows (restore from minimized)
- Remembers selected windows between sessions

## Installation

1. Make sure Python 3.7+ is installed
2. Run: `pip install -r requirements.txt`
3. Run: `python resizer.py` or double-click `start_resizer.bat`

## Usage

1. The app starts in your system tray (bottom-right corner)
2. Right-click the tray icon to see menus
3. Click "Add Window" to select windows to resize
4. Click "Preset Sizes" to choose a streaming size
5. Selected windows will be resized to the chosen preset

## Hotkeys

- **Ctrl+Shift+R**: Show the tray menu

## Tips

- Windows with custom title bars can still be selected from the "Add Window" list
- Use "Force Show All" to restore minimized windows
- The app remembers your selected windows between launches