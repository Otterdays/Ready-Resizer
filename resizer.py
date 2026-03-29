"""
Window Resizer - System Tray Application
Resizes windows to streaming service presets with right-click menu support.
"""

import sys
import ctypes
from ctypes import wintypes
import pystray
from pystray import MenuItem, Icon
from PIL import Image, ImageDraw
import threading
from collections import defaultdict

# Windows API constants
GWL_STYLE = -16
GWL_EXSTYLE = -20
WS_VISIBLE = 0x10000000
WS_MINIMIZE = 0x20000000
GW_OWNER = 4

# Windows API functions
user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32

# Streaming service presets
STREAMING_PRESETS = {
    "Twitch 1080p": (1920, 1080),
    "Twitch 720p": (1280, 720),
    "YouTube 1080p": (1920, 1080),
    "YouTube 720p": (1280, 720),
    "YouTube 480p": (854, 480),
    "Facebook 1080p": (1920, 1080),
    "Facebook 720p": (1280, 720),
    "TikTok 1080p": (1080, 1920),
    "TikTok 720p": (720, 1280),
    "Instagram 1080x1080": (1080, 1080),
    "Instagram 1080x1920": (1080, 1920),
    "Discord 1080p": (1920, 1080),
    "Custom...": None,
}

# Global state
selected_windows = {}  # hwnd -> window info
current_preset = "Twitch 1080p"
custom_size = (1920, 1080)
icon = None
menu = None


def get_window_text(hwnd):
    """Get window title text."""
    length = user32.GetWindowTextLengthW(hwnd)
    if length == 0:
        return ""
    buffer = ctypes.create_unicode_buffer(length + 1)
    user32.GetWindowTextW(hwnd, buffer, length + 1)
    return buffer.value


def get_window_class(hwnd):
    """Get window class name."""
    buffer = ctypes.create_unicode_buffer(256)
    user32.GetClassNameW(hwnd, buffer, 256)
    return buffer.value


def is_window_visible(hwnd):
    """Check if window is visible and not minimized."""
    if not user32.IsWindowVisible(hwnd):
        return False
    style = user32.GetWindowLongW(hwnd, GWL_STYLE)
    if style & WS_MINIMIZE:
        return False
    return True


def is_tool_window(hwnd):
    """Check if window is a tool window (should be filtered)."""
    exstyle = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
    return bool(exstyle & 0x80)  # WS_EX_TOOLWINDOW


def get_all_windows():
    """Get all visible top-level windows."""
    windows = []

    @ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
    def enum_windows_callback(hwnd, lParam):
        if is_window_visible(hwnd) and not is_tool_window(hwnd):
            title = get_window_text(hwnd)
            classname = get_window_class(hwnd)
            if title and classname not in ["Progman", "WorkerW", "Shell_TrayWnd"]:
                rect = wintypes.RECT()
                user32.GetWindowRect(hwnd, ctypes.byref(rect))
                windows.append(
                    {
                        "hwnd": hwnd,
                        "title": title,
                        "class": classname,
                        "rect": (rect.left, rect.top, rect.right, rect.bottom),
                    }
                )
        return True

    user32.EnumWindows(enum_windows_callback, 0)
    return windows


def resize_window(hwnd, width, height):
    """Resize a window to specified dimensions."""
    rect = wintypes.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(rect))

    # Get window style to account for borders
    style = user32.GetWindowLongW(hwnd, GWL_STYLE)
    exstyle = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)

    # Calculate client area size needed
    client_rect = wintypes.RECT(0, 0, width, height)
    user32.AdjustWindowRectEx(ctypes.byref(client_rect), style, False, exstyle)

    actual_width = client_rect.right - client_rect.left
    actual_height = client_rect.bottom - client_rect.top

    # Resize window
    user32.SetWindowPos(
        hwnd, None, rect.left, rect.top, actual_width, actual_height, 0x0040
    )  # SWP_NOZORDER


def force_show_window(hwnd):
    """Force show a window - restore if minimized, bring to foreground."""
    if user32.IsIconic(hwnd):  # Is minimized
        user32.ShowWindow(hwnd, 9)  # SW_RESTORE

    user32.SetForegroundWindow(hwnd)
    user32.ShowWindow(hwnd, 5)  # SW_SHOW


def add_selected_window(hwnd):
    """Add a window to the selected windows list."""
    title = get_window_text(hwnd)
    if title and hwnd not in selected_windows:
        selected_windows[hwnd] = {"title": title, "hwnd": hwnd}
        save_state()
        update_menu()


def remove_selected_window(hwnd):
    """Remove a window from the selected windows list."""
    if hwnd in selected_windows:
        del selected_windows[hwnd]
        save_state()
        update_menu()


def apply_preset_to_selected(preset_name):
    """Apply a size preset to all selected windows."""
    global current_preset, custom_size

    if preset_name == "Custom...":
        size = get_custom_size_from_user()
        if size:
            current_preset = preset_name
            custom_size = size
    else:
        current_preset = preset_name
        size = STREAMING_PRESETS[preset_name]

    # Apply to all selected windows
    for hwnd in list(selected_windows.keys()):
        if user32.IsWindow(hwnd):
            force_show_window(hwnd)
            if preset_name == "Custom...":
                resize_window(hwnd, custom_size[0], custom_size[1])
            else:
                resize_window(hwnd, size[0], size[1])
        else:
            # Remove invalid window handles
            del selected_windows[hwnd]

    update_menu()


def get_custom_size_from_user():
    """Prompt user for custom size (placeholder - would need GUI)."""
    # For now, return default custom size
    # In a full implementation, this would show a dialog
    return custom_size


def scan_and_add_windows():
    """Scan for windows and let user select which to add."""
    windows = get_all_windows()
    # In a full implementation, this would show a selection dialog
    # For now, we'll add a popup menu with window list
    return windows


def create_image():
    """Create tray icon image."""
    # Create a simple resize icon
    width = 64
    height = 64
    image = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)

    # Draw a resize symbol
    draw.rectangle([10, 10, 54, 54], outline="white", width=3)
    draw.line([(40, 10), (54, 10), (54, 24)], fill="white", width=3)
    draw.line([(10, 40), (10, 54), (24, 54)], fill="white", width=3)

    return image


def create_preset_submenu():
    """Create submenu for preset sizes."""
    items = []
    for name in STREAMING_PRESETS:
        if STREAMING_PRESETS[name] is None:
            items.append(MenuItem(name, lambda: apply_preset_to_selected("Custom...")))
        else:
            size = STREAMING_PRESETS[name]
            items.append(
                MenuItem(
                    f"{name} ({size[0]}x{size[1]})",
                    lambda n=name: apply_preset_to_selected(n),
                )
            )
    return items


def create_window_list_submenu():
    """Create submenu showing selected windows."""
    items = []

    if not selected_windows:
        items.append(MenuItem("(No windows selected)", lambda: None, enabled=False))
    else:
        for hwnd, info in list(selected_windows.items()):
            if user32.IsWindow(hwnd):
                title = (
                    info["title"][:30] + "..."
                    if len(info["title"]) > 30
                    else info["title"]
                )
                items.append(MenuItem(title, lambda h=hwnd: force_show_window(h)))
                items.append(
                    MenuItem(f"  Remove", lambda h=hwnd: remove_selected_window(h))
                )
            else:
                del selected_windows[hwnd]

    return items


def create_add_window_submenu():
    """Create submenu for adding windows."""
    windows = get_all_windows()
    items = []

    for w in windows[:20]:  # Limit to 20 windows for readability
        title = w["title"][:25] + "..." if len(w["title"]) > 25 else w["title"]
        items.append(MenuItem(title, lambda h=w["hwnd"]: add_selected_window(h)))

    if len(windows) > 20:
        items.append(
            MenuItem(f"... and {len(windows) - 20} more", lambda: None, enabled=False)
        )

    if not windows:
        items.append(MenuItem("(No windows found)", lambda: None, enabled=False))

    return items


def update_menu():
    """Update the tray menu."""
    global menu
    if icon:
        menu = pystray.Menu(
            MenuItem(f"Current: {current_preset}", lambda: None, enabled=False),
            pystray.Menu.SEPARATOR,
            MenuItem("Preset Sizes", pystray.Menu(*create_preset_submenu())),
            MenuItem("Add Window", pystray.Menu(*create_add_window_submenu())),
            MenuItem("Selected Windows", pystray.Menu(*create_window_list_submenu())),
            pystray.Menu.SEPARATOR,
            MenuItem(
                "Force Show All",
                lambda: [force_show_window(h) for h in selected_windows.keys()],
            ),
            MenuItem("Refresh Window List", lambda: update_menu()),
            pystray.Menu.SEPARATOR,
            MenuItem("Exit", lambda: icon.stop()),
        )
        icon.menu = menu


def save_state():
    """Save state to file."""
    try:
        import json

        state = {
            "selected_windows": {str(k): v for k, v in selected_windows.items()},
            "current_preset": current_preset,
            "custom_size": custom_size,
        }
        with open("resizer_state.json", "w") as f:
            json.dump(state, f)
    except Exception as e:
        print(f"Error saving state: {e}")


def load_state():
    """Load state from file."""
    global selected_windows, current_preset, custom_size
    try:
        import json

        with open("resizer_state.json", "r") as f:
            state = json.load(f)
            current_preset = state.get("current_preset", current_preset)
            custom_size = tuple(state.get("custom_size", custom_size))
            # Note: We don't restore window handles as they change between sessions
    except FileNotFoundError:
        pass
    except Exception as e:
        print(f"Error loading state: {e}")


def setup_hotkey():
    """Setup global hotkey (Ctrl+Shift+R) to show menu."""
    import keyboard

    def show_menu():
        if icon:
            icon.visible = True
            # Simulate right-click to show menu
            import pyautogui

            pyautogui.rightClick()

    try:
        keyboard.add_hotkey("ctrl+shift+r", show_menu)
        print("Hotkey registered: Ctrl+Shift+R")
    except Exception as e:
        print(f"Could not register hotkey: {e}")


def main():
    """Main entry point."""
    global icon, menu

    print("Window Resizer starting...")
    load_state()

    # Create the icon
    image = create_image()

    # Initial menu
    menu = pystray.Menu(
        MenuItem(f"Current: {current_preset}", lambda: None, enabled=False),
        pystray.Menu.SEPARATOR,
        MenuItem("Preset Sizes", pystray.Menu(*create_preset_submenu())),
        MenuItem("Add Window", pystray.Menu(*create_add_window_submenu())),
        MenuItem("Selected Windows", pystray.Menu(*create_window_list_submenu())),
        pystray.Menu.SEPARATOR,
        MenuItem(
            "Force Show All",
            lambda: [force_show_window(h) for h in selected_windows.keys()],
        ),
        MenuItem("Refresh Window List", lambda: update_menu()),
        pystray.Menu.SEPARATOR,
        MenuItem("Exit", lambda: icon.stop()),
    )

    icon = Icon("WindowResizer", image, "Window Resizer", menu)

    # Setup hotkey in background thread
    try:
        threading.Thread(target=setup_hotkey, daemon=True).start()
    except:
        pass

    print("Window Resizer running in system tray...")
    print("Right-click the tray icon to access menus")
    print("Press Ctrl+Shift+R to show menu")

    # Run the icon
    icon.run()


if __name__ == "__main__":
    main()
