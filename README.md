# Bongo Cat Desktop App

A floating desktop application featuring a bongo cat that responds to your keyboard input!

## Features

- 🐱 Floats on screen and stays on top of other windows
- ⌨️ Detects keyboard input globally (even when unfocused)
- 🎨 Sprite-based animation system
- 🚀 Builds to standalone .exe executable
- 🐍 Built with Python + PyQt6

## State Machine

- **Idle**: Paws up (default state)
- **Left**: Left paw down (keys: A-H, Q-W-R-T, Z-X)
- **Right**: Right paw down (keys: U-I-O-P, Y-J-K-L, M-N)
- **Both**: Both paws down (both left and right keys pressed)

## Setup

### Prerequisites
- Python 3.9+ (download from https://python.org)
- pip (comes with Python)

### Installation

1. Open PowerShell in this directory
2. Create a virtual environment (recommended):
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```
3. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```

### Development

Run the app:
```powershell
python main.py
```

The floating Bongo Cat window will appear!

### Build Standalone Exe

Create a portable .exe (no Python or dependencies needed to run):
```powershell
python build.py
```

The executable will be in the `dist/` folder. Just double-click to run!

### Share the Executable

Share the generated exe by sending the file found at:
- `dist\BongoCat.exe`

Good sharing options:
- Upload to OneDrive, Google Drive, or Dropbox
- Attach to email or a chat app
- Zip it first if needed

## Usage

- **Tray icon:** The app creates a system tray icon. Right-click the tray icon to Show/Hide the window or Quit the app. Double-click the tray icon toggles the window visibility.
- **Spacebar:** Press and hold the spacebar to make both paws go down (shows `paws-down.png`). Releasing space returns to the previous state or idle.

Tip: Use the tray menu to hide the window while keeping the app running in the background.

## File Structure

```
├── main.py             # Main application (PyQt6)
├── build.py            # Build script for creating exe
├── requirements.txt    # Python dependencies
├── assets/             # Sprite images
│   ├── paws-up.png
│   ├── paw-left-down.png
│   ├── paw-right-down.png
│   └── paws-down.png
└── README.md           # This file
```

## Customization

### Adjust key mappings
Edit `self.left_keys` and `self.right_keys` in `main.py` (around line 30-31).

### Change window size
Modify the `setGeometry()` call in the `init_ui()` method (line 60).

### Add sound effects
Import `playsound` and add audio playback in the `update_state()` method.

## Troubleshooting

- **Module not found errors**: Make sure you've activated the virtual environment and run `pip install -r requirements.txt`
- **Keyboard not detected**: Some applications capture keyboard input. Try toggling between windows.
- **Build fails**: Ensure PyInstaller installed correctly: `pip install --upgrade PyInstaller`

## License

MIT - Feel free to use and modify!
