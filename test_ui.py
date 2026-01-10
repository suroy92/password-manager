"""
Quick test script for the new UI components
Tests the three-panel layout without requiring full app initialization
"""

import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QFont

from pm_core.ui.three_panel_layout import ThreePanelLayout
from pm_core.theme import get_theme


def test_three_panel_layout():
    """Test the three-panel layout with sample data."""
    app = QApplication(sys.argv)
    app.setApplicationName("UI Test")
    
    # Set font
    font = QFont("Segoe UI", 10)
    app.setFont(font)
    
    # Create layout
    layout = ThreePanelLayout()
    layout.setWindowTitle("Three Panel Layout Test")
    layout.resize(1400, 800)
    
    # Apply theme
    theme = get_theme()
    theme.apply_to_app(app)
    
    # Add sample items to the list
    sample_items = [
        (1, "📦", "Amazon Prime", "scottlaw@netflix.com"),
        (2, "🍎", "Apple TV+", "scottlaw@gmail.com"),
        (3, "🏰", "Disney+", "scottlaw@gmail.com"),
        (4, "🎬", "HBO Max", "scottlaw@gmail.com"),
        (5, "📺", "Hulu", "scottlaw@gmail.com"),
        (6, "🏈", "NFL GamePass", "scottlaw@outlook.com"),
        (7, "🎥", "Netflix", "scottlaw@gmail.com"),
        (8, "🎵", "Spotify", "scottlaw@outlook.com"),
        (9, "🎮", "Twitch", "scottlaw@gmail.com"),
        (10, "📹", "Youtube", "scottlaw@gmail.com"),
    ]
    
    for item_id, icon, title, email in sample_items:
        layout.item_list_panel.add_item(item_id, icon, title, email)
    
    # Show sample detail when first item is clicked
    def show_sample_detail(item_id):
        details = [
            ("Website", "www.hulu.com", False),
            ("Username", "scottlaw@gmail.com", True),
            ("Password", "•" * 12, True),
            ("One-time password", "806 094", False),
            ("Shared with", "Emma Green\nemmagre@gmail.com", False),
            ("Last modified", "08/02/2022", False),
        ]
        layout.detail_panel.show_item_details("📺", "Hulu", details)
    
    layout.item_list_panel.item_selected.connect(show_sample_detail)
    
    # Show window
    layout.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    test_three_panel_layout()
