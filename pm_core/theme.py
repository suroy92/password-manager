"""
Theme management for the password manager.
Supports light, dark, and system-based themes with brand colors.
"""
from enum import Enum
from PySide6.QtGui import QPalette, QColor
from PySide6.QtCore import Qt, QSettings
import json


class ThemeMode(Enum):
    LIGHT = "light"
    DARK = "dark"
    SYSTEM = "system"


class Theme:
    """Theme manager with brand colors."""
    
    # Brand colors
    DARK_THEME = {
        'bg_color': '#0f131a',
        'text_color': '#e9eef5',
        'card_bg': '#141b24',
        'primary': '#ff6b4a',
        'accent': '#3bc9db',
        'border': '#1f2937',
        'hover': '#1a2130',
        'selected_bg': '#ff6b4a',
        'selected_text': '#ffffff',
        'disabled': '#6b7280',
        'header_bg': '#1a2130',
        'header_text': '#e9eef5'
    }
    
    LIGHT_THEME = {
        'bg_color': '#fdfdfd',
        'text_color': '#222',
        'card_bg': '#f4f4f4',
        'primary': '#e94e2b',
        'accent': '#0099b8',
        'border': '#e0e0e0',
        'hover': '#e8e8e8',
        'selected_bg': '#e94e2b',
        'selected_text': '#ffffff',
        'disabled': '#9e9e9e',
        'header_bg': '#e8e8e8',
        'header_text': '#222'
    }
    
    def __init__(self):
        self.settings = QSettings('PasswordManager', 'Theme')
        self.current_mode = self._load_theme_mode()
        
    def _load_theme_mode(self) -> ThemeMode:
        """Load saved theme mode from settings."""
        saved = self.settings.value('theme_mode', 'system')
        try:
            return ThemeMode(saved)
        except ValueError:
            return ThemeMode.SYSTEM
            
    def save_theme_mode(self, mode: ThemeMode):
        """Save theme mode to settings."""
        self.settings.setValue('theme_mode', mode.value)
        self.current_mode = mode
        
    def get_theme_mode(self) -> ThemeMode:
        """Get current theme mode."""
        return self.current_mode
        
    def is_dark_mode(self) -> bool:
        """Determine if dark mode should be used."""
        if self.current_mode == ThemeMode.DARK:
            return True
        elif self.current_mode == ThemeMode.LIGHT:
            return False
        else:  # SYSTEM
            return self._is_system_dark_mode()
            
    def _is_system_dark_mode(self) -> bool:
        """Detect if system is using dark mode."""
        try:
            # Qt 6.5+ has better dark mode detection
            from PySide6.QtGui import QGuiApplication
            palette = QGuiApplication.palette()
            bg_color = palette.color(QPalette.Window)
            # If background is dark (luminance < 128), we're in dark mode
            return bg_color.lightness() < 128
        except Exception:
            return False
            
    def get_stylesheet(self) -> str:
        """Get complete stylesheet for current theme."""
        colors = self.DARK_THEME if self.is_dark_mode() else self.LIGHT_THEME
        
        return f"""
            QMainWindow {{
                background-color: {colors['bg_color']};
            }}
            QWidget {{
                color: {colors['text_color']};
                background-color: {colors['bg_color']};
            }}
            QLabel {{
                color: {colors['text_color']};
                background-color: transparent;
            }}
            
            /* Table Styling */
            QTableWidget {{
                border: 1px solid {colors['border']};
                border-radius: 4px;
                background-color: {colors['card_bg']};
                color: {colors['text_color']};
                gridline-color: {colors['border']};
            }}
            QTableWidget::item {{
                padding: 8px;
                color: {colors['text_color']};
                border: none;
            }}
            QTableWidget::item:selected {{
                background-color: {colors['selected_bg']};
                color: {colors['selected_text']};
            }}
            QTableWidget::item:hover {{
                background-color: {colors['hover']};
            }}
            QHeaderView::section {{
                background-color: {colors['header_bg']};
                color: {colors['header_text']};
                padding: 8px;
                border: none;
                border-bottom: 2px solid {colors['border']};
                font-weight: bold;
            }}
            
            /* Input Fields */
            QLineEdit {{
                padding: 8px;
                border: 1px solid {colors['border']};
                border-radius: 4px;
                background-color: {colors['card_bg']};
                color: {colors['text_color']};
            }}
            QLineEdit:focus {{
                border: 2px solid {colors['accent']};
            }}
            QLineEdit:disabled {{
                color: {colors['disabled']};
                background-color: {colors['hover']};
            }}
            
            /* Text Edit */
            QTextEdit {{
                padding: 8px;
                border: 1px solid {colors['border']};
                border-radius: 4px;
                background-color: {colors['card_bg']};
                color: {colors['text_color']};
            }}
            
            /* Buttons */
            QPushButton {{
                padding: 8px 16px;
                border: none;
                border-radius: 4px;
                background-color: {colors['primary']};
                color: white;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {colors['accent']};
            }}
            QPushButton:pressed {{
                background-color: {colors['primary']};
                padding: 9px 15px 7px 17px;
            }}
            QPushButton:disabled {{
                background-color: {colors['disabled']};
                color: {colors['border']};
            }}
            
            /* Toolbar */
            QToolBar {{
                background-color: {colors['card_bg']};
                border-bottom: 1px solid {colors['border']};
                spacing: 8px;
                padding: 4px;
            }}
            QToolBar QToolButton {{
                color: {colors['text_color']};
                padding: 6px;
                border-radius: 4px;
            }}
            QToolBar QToolButton:hover {{
                background-color: {colors['hover']};
            }}
            QToolBar QToolButton:disabled {{
                color: {colors['disabled']};
            }}
            
            /* Menu Bar */
            QMenuBar {{
                background-color: {colors['card_bg']};
                border-bottom: 1px solid {colors['border']};
                color: {colors['text_color']};
            }}
            QMenuBar::item {{
                color: {colors['text_color']};
                padding: 6px 12px;
                background-color: transparent;
            }}
            QMenuBar::item:selected {{
                background-color: {colors['hover']};
            }}
            
            /* Menus */
            QMenu {{
                background-color: {colors['card_bg']};
                color: {colors['text_color']};
                border: 1px solid {colors['border']};
                padding: 4px;
            }}
            QMenu::item {{
                padding: 6px 24px;
                border-radius: 4px;
            }}
            QMenu::item:selected {{
                background-color: {colors['hover']};
            }}
            QMenu::separator {{
                height: 1px;
                background-color: {colors['border']};
                margin: 4px 0;
            }}
            
            /* Status Bar */
            QStatusBar {{
                background-color: {colors['card_bg']};
                border-top: 1px solid {colors['border']};
                color: {colors['text_color']};
            }}
            
            /* Dialogs */
            QDialog {{
                background-color: {colors['bg_color']};
                color: {colors['text_color']};
            }}
            
            /* Checkboxes */
            QCheckBox {{
                color: {colors['text_color']};
                spacing: 8px;
            }}
            QCheckBox::indicator {{
                width: 18px;
                height: 18px;
                border: 2px solid {colors['border']};
                border-radius: 4px;
                background-color: {colors['card_bg']};
            }}
            QCheckBox::indicator:checked {{
                background-color: {colors['primary']};
                border-color: {colors['primary']};
            }}
            
            /* Spin Box */
            QSpinBox {{
                padding: 6px;
                border: 1px solid {colors['border']};
                border-radius: 4px;
                background-color: {colors['card_bg']};
                color: {colors['text_color']};
            }}
            
            /* Form Labels */
            QFormLayout QLabel {{
                color: {colors['text_color']};
            }}
            
            /* Scroll Bars */
            QScrollBar:vertical {{
                background-color: {colors['bg_color']};
                width: 12px;
                border: none;
            }}
            QScrollBar::handle:vertical {{
                background-color: {colors['disabled']};
                border-radius: 6px;
                min-height: 20px;
            }}
            QScrollBar::handle:vertical:hover {{
                background-color: {colors['accent']};
            }}
            
            /* === THREE PANEL LAYOUT === */
            
            /* Sidebar */
            #sidebar {{
                background-color: {colors['header_bg']};
                border-right: 1px solid {colors['border']};
            }}
            
            #navButton {{
                text-align: left;
                padding: 10px 16px;
                border: none;
                border-radius: 6px;
                background-color: transparent;
                color: {colors['text_color']};
                font-size: 13px;
                font-weight: normal;
            }}
            
            #navButton:hover {{
                background-color: {colors['hover']};
            }}
            
            #navButton:checked {{
                background-color: {colors['primary']};
                color: white;
                font-weight: bold;
            }}
            
            #categoryList {{
                background-color: transparent;
                border: none;
                outline: none;
            }}
            
            #categoryList::item {{
                padding: 8px 12px;
                border-radius: 4px;
                color: {colors['text_color']};
            }}
            
            #categoryList::item:hover {{
                background-color: {colors['hover']};
            }}
            
            #categoryList::item:selected {{
                background-color: {colors['primary']};
                color: white;
            }}
            
            #addCategoryBtn {{
                background-color: transparent;
                color: {colors['text_color']};
                border: 1px solid {colors['border']};
                border-radius: 12px;
                padding: 2px;
                font-size: 12px;
                font-weight: bold;
            }}
            
            #addCategoryBtn:hover {{
                background-color: {colors['hover']};
            }}
            
            #newItemBtn {{
                background-color: {colors['accent']};
                color: white;
                font-weight: bold;
                border: none;
                border-radius: 6px;
                padding: 10px;
            }}
            
            #newItemBtn:hover {{
                background-color: {colors['primary']};
            }}
            
            /* Item List Panel */
            #itemListPanel {{
                background-color: {colors['bg_color']};
            }}
            
            #searchContainer {{
                background-color: {colors['header_bg']};
                border-bottom: 1px solid {colors['border']};
            }}
            
            #searchInput {{
                background-color: {colors['card_bg']};
                border: 1px solid {colors['border']};
                border-radius: 18px;
                padding: 8px 16px;
                font-size: 13px;
            }}
            
            #searchInput:focus {{
                border: 1px solid {colors['accent']};
            }}
            
            #itemList {{
                background-color: {colors['bg_color']};
                border: none;
                outline: none;
            }}
            
            #itemList::item {{
                border-bottom: 1px solid {colors['border']};
                background-color: transparent;
            }}
            
            #itemList::item:hover {{
                background-color: {colors['hover']};
            }}
            
            #itemList::item:selected {{
                background-color: {colors['selected_bg']};
            }}
            
            #itemWidget {{
                background-color: transparent;
            }}
            
            #subtitleLabel {{
                color: {colors['disabled']};
            }}
            
            /* Detail Panel */
            #detailPanel {{
                background-color: {colors['bg_color']};
            }}
            
            #detailScroll {{
                border: none;
                background-color: {colors['bg_color']};
            }}
            
            #actionBtn {{
                background-color: transparent;
                border: 1px solid {colors['border']};
                border-radius: 16px;
                padding: 6px;
                font-size: 14px;
            }}
            
            #actionBtn:hover {{
                background-color: {colors['hover']};
            }}
            
            #fieldLabel {{
                color: {colors['disabled']};
                font-size: 10px;
                font-weight: bold;
                text-transform: uppercase;
            }}
            
            #copyBtn {{
                background-color: transparent;
                border: 1px solid {colors['border']};
                border-radius: 14px;
                padding: 4px;
            }}
            
            #copyBtn:hover {{
                background-color: {colors['hover']};
            }}
            
            #separator {{
                color: {colors['border']};
            }}
            
            #emptyLabel {{
                color: {colors['disabled']};
            }}
            
            #panelSeparator {{
                background-color: {colors['border']};
            }}
        """
        
    def apply_to_app(self, app):
        """Apply theme to QApplication."""
        app.setStyleSheet(self.get_stylesheet())


# Global theme instance
_theme_instance = None

def get_theme() -> Theme:
    """Get or create global theme instance."""
    global _theme_instance
    if _theme_instance is None:
        _theme_instance = Theme()
    return _theme_instance
