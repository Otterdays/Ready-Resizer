<!-- PRESERVATION RULE: Never delete or replace content. Append or annotate only. -->
# ARCHITECTURE

## System Overview
The `Window Resizer` application runs as a background process with a system tray icon.

```mermaid
graph TD
    A[resizer.py] --> B[pystray: Tray Icon]
    A --> C[pyautogui: Resizer Logic]
    A --> D[keyboard: Hotkey Hooks]
    B --> E[Menu: Add Window]
    B --> F[Menu: Preset Sizes]
    F --> G[Resize Event]
    G --> C
    D --> B
```

## Key Components
1. **Tray Manager**: Handles the system tray icon and mouse interactions.  
2. **Window Selection**: Identifies and tracks user-selected windows.  
3. **Preset Handler**: Maps streaming service dimensions to resizing commands.  
4. **Hotkey Hook**: Listens for `Ctrl+Shift+R` to trigger menus.  
