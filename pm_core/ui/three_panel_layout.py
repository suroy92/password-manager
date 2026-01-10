"""
Modern three-panel UI layout for Password Manager.
Replicates professional vault-style design with sidebar, list, and detail panels.
"""

from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QListWidget, QListWidgetItem,
    QLabel, QPushButton, QLineEdit, QFrame, QScrollArea, QSpacerItem, QSizePolicy
)
from PySide6.QtCore import Qt, Signal, QSize
from PySide6.QtGui import QIcon, QFont, QPixmap, QPainter
from PySide6.QtSvg import QSvgRenderer
import os


class Sidebar(QWidget):
    """Left sidebar with navigation and categories."""
    
    navigation_changed = Signal(str)  # Emits: "logins", "cards", "notes", "favorites"
    category_clicked = Signal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(250)
        self.setObjectName("sidebar")
        self._setup_ui()
        
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 20, 16, 16)
        layout.setSpacing(12)
        
        # App branding with SVG icon
        brand_layout = QHBoxLayout()
        
        # Load SVG icon using QPixmap rendering
        current_file = os.path.abspath(__file__)
        # Go up 3 levels: three_panel_layout.py -> ui -> pm_core -> Password Manager
        root_dir = os.path.dirname(os.path.dirname(os.path.dirname(current_file)))
        icon_path = os.path.join(root_dir, "icon.svg")
        
        print(f"[DEBUG] Looking for icon at: {icon_path}")
        print(f"[DEBUG] Icon exists: {os.path.exists(icon_path)}")
        
        brand_icon = QLabel()
        if os.path.exists(icon_path):
            try:
                # Render SVG to pixmap
                renderer = QSvgRenderer(icon_path)
                pixmap = QPixmap(28, 28)
                pixmap.fill(Qt.transparent)
                painter = QPainter(pixmap)
                renderer.render(painter)
                painter.end()
                
                brand_icon.setPixmap(pixmap)
                brand_icon.setFixedSize(28, 28)
                print(f"[DEBUG] Successfully loaded and rendered SVG")
            except Exception as e:
                print(f"[DEBUG] Failed to render SVG: {e}")
                brand_icon.setText("🔐")
                brand_icon.setFont(QFont("Segoe UI", 16))
        else:
            print(f"[DEBUG] Icon not found at: {icon_path}")
            brand_icon.setText("🔐")
            brand_icon.setFont(QFont("Segoe UI", 16))
        
        brand_layout.addWidget(brand_icon)
        
        brand_label = QLabel("Vault")
        brand_label.setFont(QFont("Segoe UI", 16, QFont.Bold))
        brand_layout.addWidget(brand_label)
        brand_layout.addStretch()
        
        layout.addLayout(brand_layout)
        
        # Spacing
        layout.addSpacing(20)
        
        # Navigation items
        self.nav_buttons = {}
        nav_items = [
            ("logins", "🔑", "Logins"),
            ("cards", "💳", "Credit cards"),
            ("notes", "📝", "Notes"),
            ("favorites", "⭐", "Favourites")
        ]
        
        for key, icon, label in nav_items:
            btn = self._create_nav_button(icon, label, key)
            self.nav_buttons[key] = btn
            layout.addWidget(btn)
            
        layout.addSpacing(16)
        
        # Categories section
        cat_header = QHBoxLayout()
        cat_label = QLabel("Categories")
        cat_label.setFont(QFont("Segoe UI", 11, QFont.Bold))
        cat_header.addWidget(cat_label)
        cat_header.addStretch()
        
        add_cat_btn = QPushButton("+")
        add_cat_btn.setFixedSize(24, 24)
        add_cat_btn.setFont(QFont("Segoe UI", 14))
        add_cat_btn.setObjectName("addCategoryBtn")
        cat_header.addWidget(add_cat_btn)
        
        layout.addLayout(cat_header)
        
        # Category list
        self.category_list = QListWidget()
        self.category_list.setObjectName("categoryList")
        self.category_list.itemClicked.connect(self._on_category_clicked)
        
        # Default categories
        default_categories = [
            ("🔴", "Important"),
            ("📱", "Social media"),
            ("📺", "Streaming"),
            ("🛠️", "Work tools")
        ]
        
        for icon, name in default_categories:
            item = QListWidgetItem(f"{icon}  {name}")
            item.setData(Qt.UserRole, name)
            self.category_list.addItem(item)
            
        layout.addWidget(self.category_list)
        
        # Spacer to push New Item button to bottom
        layout.addStretch()
        
        # New Item button
        new_item_btn = QPushButton("➕ New item")
        new_item_btn.setObjectName("newItemBtn")
        new_item_btn.setMinimumHeight(40)
        new_item_btn.clicked.connect(lambda: self.navigation_changed.emit("new_item"))
        layout.addWidget(new_item_btn)
        
    def _create_nav_button(self, icon, label, key):
        btn = QPushButton(f"{icon}  {label}")
        btn.setObjectName("navButton")
        btn.setCheckable(True)
        btn.setMinimumHeight(36)
        btn.clicked.connect(lambda: self._on_nav_clicked(key))
        return btn
        
    def _on_nav_clicked(self, key):
        # Uncheck all other buttons
        for k, btn in self.nav_buttons.items():
            btn.setChecked(k == key)
        self.navigation_changed.emit(key)
        
    def _on_category_clicked(self, item):
        category = item.data(Qt.UserRole)
        self.category_clicked.emit(category)
        
    def set_active_navigation(self, key):
        """Set the active navigation button."""
        for k, btn in self.nav_buttons.items():
            btn.setChecked(k == key)


class ItemListPanel(QWidget):
    """Middle panel showing list of items (passwords, cards, notes)."""
    
    item_selected = Signal(int)  # Emits item ID
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumWidth(350)
        self.setObjectName("itemListPanel")
        self._setup_ui()
        
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Search bar
        search_container = QWidget()
        search_container.setObjectName("searchContainer")
        search_layout = QHBoxLayout(search_container)
        search_layout.setContentsMargins(16, 16, 16, 16)
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍  Search...")
        self.search_input.setObjectName("searchInput")
        self.search_input.setMinimumHeight(36)
        search_layout.addWidget(self.search_input)
        
        layout.addWidget(search_container)
        
        # Item list
        self.item_list = QListWidget()
        self.item_list.setObjectName("itemList")
        self.item_list.itemClicked.connect(self._on_item_clicked)
        layout.addWidget(self.item_list)
        
    def _on_item_clicked(self, item):
        item_id = item.data(Qt.UserRole)
        if item_id:
            self.item_selected.emit(item_id)
            
    def clear_items(self):
        """Clear all items from the list."""
        self.item_list.clear()
        
    def add_item(self, item_id, icon, title, subtitle):
        """Add an item to the list."""
        item_widget = self._create_item_widget(icon, title, subtitle)
        
        item = QListWidgetItem(self.item_list)
        item.setData(Qt.UserRole, item_id)
        item.setSizeHint(item_widget.sizeHint())
        
        self.item_list.addItem(item)
        self.item_list.setItemWidget(item, item_widget)
        
    def _create_item_widget(self, icon, title, subtitle):
        """Create a custom widget for list item."""
        widget = QWidget()
        widget.setObjectName("itemWidget")
        
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(12)
        
        # Icon
        icon_label = QLabel(icon)
        icon_label.setFont(QFont("Segoe UI", 20))
        icon_label.setFixedSize(40, 40)
        icon_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(icon_label)
        
        # Text content
        text_layout = QVBoxLayout()
        text_layout.setSpacing(4)
        
        title_label = QLabel(title)
        title_label.setFont(QFont("Segoe UI", 11, QFont.Bold))
        text_layout.addWidget(title_label)
        
        subtitle_label = QLabel(subtitle)
        subtitle_label.setFont(QFont("Segoe UI", 9))
        subtitle_label.setObjectName("subtitleLabel")
        text_layout.addWidget(subtitle_label)
        
        layout.addLayout(text_layout)
        layout.addStretch()
        
        return widget


class DetailPanel(QWidget):
    """Right panel showing details of selected item."""
    
    edit_clicked = Signal()
    delete_clicked = Signal()
    favorite_clicked = Signal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumWidth(400)
        self.setObjectName("detailPanel")
        self._setup_ui()
        
    def _setup_ui(self):
        # Use scroll area for content
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setObjectName("detailScroll")
        
        container = QWidget()
        self.main_layout = QVBoxLayout(container)
        self.main_layout.setContentsMargins(24, 24, 24, 24)
        self.main_layout.setSpacing(20)
        
        scroll.setWidget(container)
        
        panel_layout = QVBoxLayout(self)
        panel_layout.setContentsMargins(0, 0, 0, 0)
        panel_layout.addWidget(scroll)
        
        # Show empty state by default
        self.show_empty_state()
        
    def show_empty_state(self):
        """Show empty state when no item is selected."""
        self.clear_content()
        
        empty_widget = QWidget()
        empty_layout = QVBoxLayout(empty_widget)
        empty_layout.setAlignment(Qt.AlignCenter)
        
        empty_icon = QLabel("🔐")
        empty_icon.setFont(QFont("Segoe UI", 48))
        empty_icon.setAlignment(Qt.AlignCenter)
        empty_layout.addWidget(empty_icon)
        
        empty_label = QLabel("Select an item to view details")
        empty_label.setFont(QFont("Segoe UI", 12))
        empty_label.setAlignment(Qt.AlignCenter)
        empty_label.setObjectName("emptyLabel")
        empty_layout.addWidget(empty_label)
        
        self.main_layout.addStretch()
        self.main_layout.addWidget(empty_widget)
        self.main_layout.addStretch()
        
    def clear_content(self):
        """Clear all content from detail panel."""
        while self.main_layout.count():
            item = self.main_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
                
    def show_item_details(self, icon, title, details_dict):
        """Show details for a selected item."""
        self.clear_content()
        
        # Header with icon and title
        header_layout = QHBoxLayout()
        
        icon_label = QLabel(icon)
        icon_label.setFont(QFont("Segoe UI", 32))
        header_layout.addWidget(icon_label)
        
        title_label = QLabel(title)
        title_label.setFont(QFont("Segoe UI", 18, QFont.Bold))
        header_layout.addWidget(title_label)
        
        header_layout.addStretch()
        
        # Action buttons
        fav_btn = QPushButton("⭐")
        fav_btn.setObjectName("actionBtn")
        fav_btn.setFixedSize(32, 32)
        fav_btn.clicked.connect(self.favorite_clicked.emit)
        header_layout.addWidget(fav_btn)
        
        edit_btn = QPushButton("✏️")
        edit_btn.setObjectName("actionBtn")
        edit_btn.setFixedSize(32, 32)
        edit_btn.clicked.connect(self.edit_clicked.emit)
        header_layout.addWidget(edit_btn)
        
        menu_btn = QPushButton("⋯")
        menu_btn.setObjectName("actionBtn")
        menu_btn.setFixedSize(32, 32)
        header_layout.addWidget(menu_btn)
        
        self.main_layout.addLayout(header_layout)
        
        # Details
        for label, value, show_copy in details_dict:
            detail_widget = self._create_detail_field(label, value, show_copy)
            self.main_layout.addWidget(detail_widget)
            
        self.main_layout.addStretch()
        
    def _create_detail_field(self, label, value, show_copy=False):
        """Create a detail field widget."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 8)
        layout.setSpacing(6)
        
        # Label
        label_widget = QLabel(label)
        label_widget.setFont(QFont("Segoe UI", 9))
        label_widget.setObjectName("fieldLabel")
        layout.addWidget(label_widget)
        
        # Value row
        value_layout = QHBoxLayout()
        
        value_widget = QLabel(value)
        value_widget.setFont(QFont("Segoe UI", 11))
        value_widget.setTextInteractionFlags(Qt.TextSelectableByMouse)
        value_widget.setWordWrap(True)
        value_layout.addWidget(value_widget, stretch=1)
        
        if show_copy:
            copy_btn = QPushButton("📋")
            copy_btn.setObjectName("copyBtn")
            copy_btn.setFixedSize(28, 28)
            value_layout.addWidget(copy_btn)
            
        layout.addLayout(value_layout)
        
        # Separator line
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setObjectName("separator")
        layout.addWidget(line)
        
        return widget


class ThreePanelLayout(QWidget):
    """Main three-panel layout container."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()
        
    def _setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Sidebar
        self.sidebar = Sidebar()
        layout.addWidget(self.sidebar)
        
        # Separator
        sep1 = QFrame()
        sep1.setFrameShape(QFrame.VLine)
        sep1.setObjectName("panelSeparator")
        layout.addWidget(sep1)
        
        # Item list
        self.item_list_panel = ItemListPanel()
        layout.addWidget(self.item_list_panel)
        
        # Separator
        sep2 = QFrame()
        sep2.setFrameShape(QFrame.VLine)
        sep2.setObjectName("panelSeparator")
        layout.addWidget(sep2)
        
        # Detail panel
        self.detail_panel = DetailPanel()
        layout.addWidget(self.detail_panel, stretch=1)
        
        # Connect signals
        self._connect_signals()
        
    def _connect_signals(self):
        """Connect panel signals."""
        self.sidebar.navigation_changed.connect(self._on_navigation_changed)
        self.sidebar.category_clicked.connect(self._on_category_clicked)
        self.item_list_panel.item_selected.connect(self._on_item_selected)
        
    def _on_navigation_changed(self, key):
        """Handle navigation change."""
        print(f"Navigation changed to: {key}")
        
    def _on_category_clicked(self, category):
        """Handle category click."""
        print(f"Category clicked: {category}")
        
    def _on_item_selected(self, item_id):
        """Handle item selection."""
        print(f"Item selected: {item_id}")
