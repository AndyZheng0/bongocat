import sys
import os
from pathlib import Path
from PyQt6.QtWidgets import QApplication, QMainWindow, QLabel, QSystemTrayIcon, QMenu
from PyQt6.QtGui import QPixmap, QIcon, QAction
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QObject
from pynput import keyboard

class KeyboardSignals(QObject):
    """Emit signals from keyboard listener thread to main thread"""
    key_pressed = pyqtSignal(str)
    key_released = pyqtSignal(str)

class BongoCat(QMainWindow):
    def __init__(self):
        super().__init__()
        
        # Get the directory where the script is located
        self.app_dir = Path(__file__).parent
        self.assets_dir = self.app_dir / "assets"
        
        # State management
        self.current_state = "idle"
        self.idle_timer = None
        self.left_pressed = False
        self.right_pressed = False
        self.active_keys = set()
        
        # Key mapping
        self.left_keys = set("abcdefghqwrtzx")
        self.right_keys = set("uiopyjklmn")
        
        # Sprites
        self.sprites = {
            "idle": self.load_sprite("paws-up.png"),
            "left": self.load_sprite("paw-left-down.png"),
            "right": self.load_sprite("paw-right-down.png"),
            "both": self.load_sprite("paws-down.png"),
        }
        
        # Setup window
        self.init_ui()
        
        # Setup keyboard signals
        self.keyboard_signals = KeyboardSignals()
        self.keyboard_signals.key_pressed.connect(self.on_key_press)
        self.keyboard_signals.key_released.connect(self.on_key_release)
        
        # Setup keyboard listener
        self.listener = keyboard.Listener(
            on_press=self.listener_on_press,
            on_release=self.listener_on_release
        )
        self.listener.start()
    
    def listener_on_press(self, key):
        """Called by pynput listener (in separate thread) - emit signal"""
        try:
            char = key.char
            if char is not None:
                self.keyboard_signals.key_pressed.emit(char)
        except AttributeError:
            # Special keys (like space) go here
            try:
                if key == keyboard.Key.space:
                    self.keyboard_signals.key_pressed.emit(' ')
            except Exception:
                pass
    
    def listener_on_release(self, key):
        """Called by pynput listener (in separate thread) - emit signal"""
        try:
            char = key.char
            if char is not None:
                self.keyboard_signals.key_released.emit(char)
        except AttributeError:
            try:
                if key == keyboard.Key.space:
                    self.keyboard_signals.key_released.emit(' ')
            except Exception:
                pass
    
    def init_ui(self):
        """Initialize the UI"""
        self.setWindowTitle("Bongo Cat")
        self.window_width = 300
        self.window_height = 300
        self.setGeometry(100, 100, self.window_width, self.window_height)
        
        # Make window transparent and always on top
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        # Create label for sprite display
        self.sprite_label = QLabel(self)
        self.sprite_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.sprite_label.setGeometry(0, 0, self.window_width, self.window_height)
        
        # Display initial sprite
        self.update_sprite()
        # Create system tray icon and menu
        self.create_tray()

        # Enable dragging
        self.drag_position = None

    def create_tray(self):
        """Create a system tray icon with a simple menu"""
        icon_path = self.assets_dir / "paws-up.png"
        tray_icon = QIcon(str(icon_path)) if icon_path.exists() else QIcon()

        self.tray = QSystemTrayIcon(self)
        self.tray.setIcon(tray_icon)
        self.tray.setVisible(True)
        self.tray.setToolTip("Bongo Cat")

        menu = QMenu()
        show_action = QAction("Show")
        hide_action = QAction("Hide")
        quit_action = QAction("Quit")

        show_action.triggered.connect(self.show)
        hide_action.triggered.connect(self.hide)
        quit_action.triggered.connect(QApplication.instance().quit)

        menu.addAction(show_action)
        menu.addAction(hide_action)
        menu.addSeparator()
        menu.addAction(quit_action)

        self.tray.setContextMenu(menu)
        self.tray.activated.connect(self._on_tray_activated)

    def _on_tray_activated(self, reason):
        try:
            if reason == QSystemTrayIcon.ActivationReason.Trigger or reason == QSystemTrayIcon.ActivationReason.DoubleClick:
                if self.isVisible():
                    self.hide()
                else:
                    self.show()
        except Exception:
            pass
    
    def load_sprite(self, filename):
        """Load a sprite image"""
        sprite_path = self.assets_dir / filename
        if sprite_path.exists():
            return QPixmap(str(sprite_path))
        else:
            print(f"Warning: {filename} not found at {sprite_path}")
            return QPixmap()
    
    def update_sprite(self):
        """Update the displayed sprite based on current state"""
        sprite = self.sprites.get(self.current_state, self.sprites["idle"])
        if sprite and not sprite.isNull():
            # Scale sprite to fit window while maintaining aspect ratio
            scaled_sprite = sprite.scaledToWidth(
                self.window_width - 20,  # 10px padding on each side
                Qt.TransformationMode.SmoothTransformation
            )
            self.sprite_label.setPixmap(scaled_sprite)
        else:
            self.sprite_label.setPixmap(sprite)
    
    def update_state(self):
        """Update the current state based on key presses"""
        if self.left_pressed and self.right_pressed:
            new_state = "both"
        elif self.left_pressed:
            new_state = "left"
        elif self.right_pressed:
            new_state = "right"
        else:
            new_state = "idle"
        
        if new_state != self.current_state:
            self.current_state = new_state
            self.update_sprite()
    
    def on_key_press(self, char):
        """Handle key press (called from main thread via signal)"""
        # char may be a space character ' ' for the spacebar
        char_lower = char.lower() if isinstance(char, str) else char
        
        # Skip if already pressed
        if char_lower in self.active_keys:
            return
        
        self.active_keys.add(char_lower)
        
        # Space triggers both paws
        if char_lower == ' ':
            self.left_pressed = True
            self.right_pressed = True
        else:
            # Check which side
            if char_lower in self.left_keys:
                self.left_pressed = True
            if char_lower in self.right_keys:
                self.right_pressed = True
        
        # Clear idle timer and update state
        if self.idle_timer:
            self.idle_timer.stop()
            self.idle_timer = None
        
        self.update_state()
    
    def on_key_release(self, char):
        """Handle key release (called from main thread via signal)"""
        char_lower = char.lower() if isinstance(char, str) else char
        self.active_keys.discard(char_lower)

        # Update pressed states; if space released, recompute based on remaining keys
        self.left_pressed = any(k in self.left_keys for k in self.active_keys)
        self.right_pressed = any(k in self.right_keys for k in self.active_keys)
        
        self.update_state()
        
        # Return to idle after delay if no keys pressed
        if not self.active_keys:
            self.idle_timer = QTimer()
            self.idle_timer.setSingleShot(True)
            self.idle_timer.timeout.connect(self.return_to_idle)
            self.idle_timer.start(100)
    
    def return_to_idle(self):
        """Return to idle state"""
        self.current_state = "idle"
        self.update_sprite()
        self.idle_timer = None
    
    def mousePressEvent(self, event):
        """Handle mouse press for dragging"""
        self.drag_position = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
    
    def mouseMoveEvent(self, event):
        """Handle mouse move for dragging"""
        if self.drag_position is not None:
            self.move(event.globalPosition().toPoint() - self.drag_position)
    
    def mouseReleaseEvent(self, event):
        """Handle mouse release"""
        self.drag_position = None
    
    def closeEvent(self, event):
        """Clean up on close"""
        self.listener.stop()
        super().closeEvent(event)


def main():
    app = QApplication(sys.argv)
    cat = BongoCat()
    cat.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
