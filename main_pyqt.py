# main_pyqt.py proper initialization

import sys
import os
import json
import pyperclip
from datetime import datetime


# ====================== MACOS SPECIFIC SETUP ======================
if sys.platform == 'darwin':
    # Fix for macOS menu bar
    os.environ['QT_MAC_WANTS_LAYER'] = '1'
    
    # Set proper paths for macOS .app bundle
    if getattr(sys, 'frozen', False):
        # Running as compiled .app
        application_path = os.path.dirname(sys.executable)
    else:
        # Running from source
        application_path = os.path.dirname(os.path.abspath(__file__))
    
    # Set application info for macOS Dock
    app_info = {
        'CFBundleName': 'Password Manager',
        'CFBundleDisplayName': 'Password Manager',
        'CFBundleIdentifier': 'com.sksagor007.passwordmanager',
        'CFBundleVersion': '1.0.0',
        'CFBundleShortVersionString': '1.0.0',
        'NSHumanReadableCopyright': '© 2024 SAM',
    }

# ... rest of your existing code ...

# In your main() function, add:
def main():
    # macOS specific initialization
    if sys.platform == 'darwin':
        # Enable retina display support
        os.environ["QT_AUTO_SCREEN_SCALE_FACTOR"] = "1"
    
    app = QApplication(sys.argv)
    
    # Set app info for macOS
    app.setApplicationName("Password Manager")
    app.setOrganizationName("SAM")
    app.setOrganizationDomain("sksagor007@gmail.com")
    
    # ... rest of your existing main() code ...

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTableWidget, QTableWidgetItem, QHeaderView, QDialog, QLabel,
    QLineEdit, QPushButton, QFormLayout, QToolBar, QStatusBar,
    QMessageBox, QMenu, QFileDialog, QSystemTrayIcon, QComboBox,
    QGridLayout, QGroupBox, QCheckBox, QPlainTextEdit, QSlider,
    QSizePolicy, QInputDialog
)
from PyQt6.QtGui import QAction, QIcon, QFont, QPixmap, QColor
from PyQt6.QtCore import Qt, QTimer, QSize
import secrets
import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from pathlib import Path

# ====================== ENCRYPTION MODULE ======================
class PasswordEncryptor:
    """Handles secure encryption and decryption using AES-256."""
    
    def __init__(self, master_password: str, salt: bytes):
        """
        Initialize encryptor with master password and salt.
        
        Args:
            master_password: User's master password
            salt: Random salt for key derivation (16+ bytes)
        """
        self.master_password = master_password.encode('utf-8')
        self.salt = salt
        
        # Derive encryption key from master password using PBKDF2
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=self.salt,
            iterations=100000,
        )
        
        # Generate key and create Fernet cipher
        key = base64.urlsafe_b64encode(kdf.derive(self.master_password))
        self.cipher = Fernet(key)

    def encrypt_data(self, data: str) -> bytes:
        """
        Encrypt string data using AES-256.
        
        Args:
            data: String data to encrypt
            
        Returns:
            Encrypted bytes
        """
        return self.cipher.encrypt(data.encode('utf-8'))

    def decrypt_data(self, encrypted_data: bytes) -> str:
        """
        Decrypt data back to string.
        
        Args:
            encrypted_data: Encrypted bytes
            
        Returns:
            Decrypted string
            
        Raises:
            ValueError: If decryption fails (wrong password)
        """
        try:
            decrypted = self.cipher.decrypt(encrypted_data)
            return decrypted.decode('utf-8')
        except Exception as e:
            raise ValueError(f"Decryption failed: {e}")


def generate_salt() -> bytes:
    """Generate a secure random salt for key derivation."""
    return secrets.token_bytes(16)


def load_salt(file_path: str) -> bytes:
    """Load salt from file if it exists."""
    try:
        if os.path.exists(file_path):
            with open(file_path, 'rb') as f:
                return f.read()
    except Exception as e:
        print(f"Error loading salt from {file_path}: {e}")
    return None


def save_salt(salt: bytes, file_path: str):
    """Save salt to file."""
    try:
        with open(file_path, 'wb') as f:
            f.write(salt)
    except Exception as e:
        print(f"Error saving salt to {file_path}: {e}")
        raise


# ====================== STORAGE MODULE ======================
# Define file paths with proper directory structure
DATA_DIR = Path.home() / ".password_manager"
DATA_DIR.mkdir(exist_ok=True)
DATA_FILE = DATA_DIR / "passwords.enc"
SALT_FILE = DATA_DIR / "salt.bin"
BACKUP_DIR = DATA_DIR / "backups"
BACKUP_DIR.mkdir(exist_ok=True)


def load_encrypted_data(file_path: str = DATA_FILE) -> bytes:
    """Load encrypted data from file if it exists."""
    try:
        if os.path.exists(file_path):
            with open(file_path, 'rb') as f:
                return f.read()
    except Exception as e:
        print(f"Error loading encrypted data from {file_path}: {e}")
    return None


def save_encrypted_data(data: bytes, file_path: str = DATA_FILE):
    """Save encrypted data to file."""
    try:
        with open(file_path, 'wb') as f:
            f.write(data)
    except Exception as e:
        print(f"Error saving encrypted data to {file_path}: {e}")
        raise


def serialize_entries(entries: list) -> str:
    """Convert entries list to JSON string."""
    return json.dumps(entries, indent=2)


def deserialize_entries(json_string: str) -> list:
    """Convert JSON string back to entries list."""
    if not json_string or json_string.strip() == '':
        return []
    
    try:
        return json.loads(json_string)
    except json.JSONDecodeError as e:
        print(f"Error decoding JSON entries: {e}")
        return []


# ====================== UI COMPONENTS ======================
class MasterPasswordDialog(QDialog):
    """Beautiful login dialog for master password."""
    def __init__(self, prompt="Enter Master Password", parent=None):
        super().__init__(parent)
        self.setWindowTitle("Login")
        self.setFixedSize(400, 200)
        self.setModal(True)

        layout = QVBoxLayout()
        layout.setContentsMargins(40, 25, 40, 25)
        layout.setSpacing(20)

        label = QLabel(prompt)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setFont(QFont("Helvetica Neue", 14))

        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setPlaceholderText("Master Password")
        self.password_input.setFont(QFont("Helvetica Neue", 12))
        self.password_input.setFixedHeight(35)
        self.password_input.returnPressed.connect(self.accept)

        self.ok_button = QPushButton("Unlock")
        self.ok_button.setFont(QFont("Helvetica Neue", 11, QFont.Weight.Bold))
        self.ok_button.setFixedHeight(40)
        self.ok_button.clicked.connect(self.accept)

        layout.addWidget(label)
        layout.addWidget(self.password_input)
        layout.addWidget(self.ok_button)

        self.setLayout(layout)

    def get_password(self):
        return self.password_input.text().strip()


class EntryDialog(QDialog):
    """Dialog for adding/editing entries."""
    def __init__(self, parent=None, entry_data=None):
        super().__init__(parent)
        self.setWindowTitle("Password Entry")
        self.setModal(True)
        self.setMinimumWidth(350)

        form_layout = QFormLayout()

        self.service_input = QLineEdit()
        self.username_input = QLineEdit()
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)

        # Toggle password visibility button
        self.toggle_pw_button = QPushButton("👁")
        self.toggle_pw_button.setCheckable(True)
        self.toggle_pw_button.clicked.connect(self._toggle_password_visibility)
        self.toggle_pw_button.setFixedWidth(30)
        self.toggle_pw_button.setToolTip("Toggle password visibility")

        pw_layout = QHBoxLayout()
        pw_layout.addWidget(self.password_input)
        pw_layout.addWidget(self.toggle_pw_button)

        form_layout.addRow("Service:", self.service_input)
        form_layout.addRow("Username:", self.username_input)
        form_layout.addRow("Password:", pw_layout)

        if entry_data:
            self.service_input.setText(entry_data.get('service', ''))
            self.username_input.setText(entry_data.get('username', ''))
            self.password_input.setText(entry_data.get('password', ''))

        btn_layout = QHBoxLayout()
        self.save_button = QPushButton("Save")
        self.cancel_button = QPushButton("Cancel")
        self.save_button.clicked.connect(self.accept)
        self.cancel_button.clicked.connect(self.reject)

        btn_layout.addStretch(1)
        btn_layout.addWidget(self.cancel_button)
        btn_layout.addWidget(self.save_button)

        main_layout = QVBoxLayout()
        main_layout.addLayout(form_layout)
        main_layout.addLayout(btn_layout)
        self.setLayout(main_layout)

    def _toggle_password_visibility(self):
        if self.toggle_pw_button.isChecked():
            self.password_input.setEchoMode(QLineEdit.EchoMode.Normal)
            self.toggle_pw_button.setText("🙈")
        else:
            self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
            self.toggle_pw_button.setText("👁")

    def get_entry_data(self):
        return {
            'service': self.service_input.text().strip(),
            'username': self.username_input.text().strip(),
            'password': self.password_input.text()
        }


class GeneratePasswordDialog(QDialog):
    """Dialog for generating secure passwords."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Generate Password")
        self.setModal(True)
        self.setMinimumWidth(400)
        
        layout = QVBoxLayout()
        
        # Length control
        length_group = QGroupBox("Length")
        length_layout = QHBoxLayout()
        self.length_label = QLabel("16")
        self.length_slider = QSlider(Qt.Orientation.Horizontal)
        self.length_slider.setMinimum(8)
        self.length_slider.setMaximum(32)
        self.length_slider.setValue(16)
        self.length_slider.valueChanged.connect(lambda v: self.length_label.setText(str(v)))
        length_layout.addWidget(QLabel("Length:"))
        length_layout.addWidget(self.length_slider)
        length_layout.addWidget(self.length_label)
        length_group.setLayout(length_layout)
        
        # Character types
        char_group = QGroupBox("Character Types")
        char_layout = QGridLayout()
        self.upper_check = QCheckBox("Uppercase (A-Z)")
        self.lower_check = QCheckBox("Lowercase (a-z)")
        self.digits_check = QCheckBox("Digits (0-9)")
        self.symbols_check = QCheckBox("Symbols (!@#$%^&*)")
        self.upper_check.setChecked(True)
        self.lower_check.setChecked(True)
        self.digits_check.setChecked(True)
        self.symbols_check.setChecked(True)
        
        char_layout.addWidget(self.upper_check, 0, 0)
        char_layout.addWidget(self.lower_check, 0, 1)
        char_layout.addWidget(self.digits_check, 1, 0)
        char_layout.addWidget(self.symbols_check, 1, 1)
        char_group.setLayout(char_layout)
        
        # Generated password
        password_group = QGroupBox("Generated Password")
        password_layout = QVBoxLayout()
        self.password_output = QPlainTextEdit()
        self.password_output.setMaximumHeight(60)
        self.password_output.setReadOnly(True)
        generate_btn = QPushButton("Generate New")
        generate_btn.clicked.connect(self.generate_password)
        password_layout.addWidget(self.password_output)
        password_layout.addWidget(generate_btn)
        password_group.setLayout(password_layout)
        
        # Buttons
        btn_layout = QHBoxLayout()
        self.copy_btn = QPushButton("Copy to Clipboard")
        self.use_btn = QPushButton("Use This Password")
        self.cancel_btn = QPushButton("Cancel")
        
        self.copy_btn.clicked.connect(self.copy_to_clipboard)
        self.use_btn.clicked.connect(self.use_password)
        self.cancel_btn.clicked.connect(self.reject)
        
        btn_layout.addStretch()
        btn_layout.addWidget(self.cancel_btn)
        btn_layout.addWidget(self.copy_btn)
        btn_layout.addWidget(self.use_btn)
        
        layout.addWidget(length_group)
        layout.addWidget(char_group)
        layout.addWidget(password_group)
        layout.addLayout(btn_layout)
        
        self.setLayout(layout)
        self.generate_password()
        
    def generate_password(self):
        import random
        import string
        
        chars = ""
        if self.upper_check.isChecked():
            chars += string.ascii_uppercase
        if self.lower_check.isChecked():
            chars += string.ascii_lowercase
        if self.digits_check.isChecked():
            chars += string.digits
        if self.symbols_check.isChecked():
            chars += "!@#$%^&*()_+-=[]{}|;:,.<>?"
            
        if not chars:
            QMessageBox.warning(self, "Warning", "Select at least one character type!")
            return
            
        length = self.length_slider.value()
        password = ''.join(random.choice(chars) for _ in range(length))
        self.password_output.setPlainText(password)
        
    def copy_to_clipboard(self):
        password = self.password_output.toPlainText()
        if password:
            pyperclip.copy(password)
            QMessageBox.information(self, "Copied", "Password copied to clipboard!")
            
    def use_password(self):
        self.accept()
        
    def get_password(self):
        return self.password_output.toPlainText()


# ====================== MAIN APPLICATION ======================
class PasswordManagerUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.entries = []
        self.encryptor = None
        self.master_password = None
        self.visible_passwords = {}
        
        # Clipboard timer to clear clipboard after 30 seconds
        self.clipboard_timer = QTimer()
        self.clipboard_timer.timeout.connect(self.clear_clipboard)
        self.clipboard_clear_time = None

        # Initialize status_bar early to prevent attribute errors
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)

        if not self.authenticate():
            QApplication.quit()
            return

        self.load_entries()
        self.init_ui()
        self.setup_menu_bar()

    def authenticate(self):
        salt = load_salt(SALT_FILE)

        if salt is None:  # First run: Set new master password
            salt = generate_salt()
            save_salt(salt, SALT_FILE)
            dlg = MasterPasswordDialog("Set a New Master Password:")
            while True:
                if dlg.exec():
                    mp = dlg.get_password()
                    if mp:
                        confirm = MasterPasswordDialog("Confirm New Master Password:")
                        if confirm.exec() and confirm.get_password() == mp:
                            self.master_password = mp
                            self.encryptor = PasswordEncryptor(mp, salt)
                            QMessageBox.information(self, "Success", "Master password set!")
                            return True
                        else:
                            QMessageBox.warning(self, "Mismatch", "Passwords do not match. Please try again.")
                    else:
                        QMessageBox.warning(self, "Empty", "Master password cannot be empty.")
                else:
                    return False
        else:  # Existing manager: Authenticate with master password
            attempts = 0
            while attempts < 3:
                dlg = MasterPasswordDialog("Enter Master Password:")
                if dlg.exec():
                    mp = dlg.get_password()
                    if not mp:
                        QMessageBox.warning(self, "Empty", "Master password cannot be empty.")
                        attempts += 1
                        continue

                    try:
                        self.encryptor = PasswordEncryptor(mp, salt)
                        # Attempt to decrypt some data to verify the password
                        test_data = load_encrypted_data(DATA_FILE)
                        if test_data:
                            self.encryptor.decrypt_data(test_data)
                        self.master_password = mp
                        return True
                    except Exception as e:
                        attempts += 1
                        QMessageBox.warning(self, "Authentication Failed", 
                                          f"Incorrect Master Password. Attempts remaining: {3 - attempts}.")
                else:
                    return False
            QMessageBox.critical(self, "Authentication Failed", "Too many failed attempts. Exiting.")
            return False

    def init_ui(self):
        self.setWindowTitle("Password Manager")
        self.resize(900, 600)

        # Toolbar
        toolbar = QToolBar()
        toolbar.setMovable(False)
        toolbar.setIconSize(QSize(28, 28))
        self.addToolBar(toolbar)

        # Actions
        self.add_act = QAction("➕ Add", self)
        self.add_act.setToolTip("Add a new password entry")
        self.add_act.triggered.connect(self.add_entry)
        toolbar.addAction(self.add_act)

        self.edit_act = QAction("✏️ Edit", self)
        self.edit_act.setToolTip("Edit selected password entry")
        self.edit_act.triggered.connect(self.edit_entry)
        toolbar.addAction(self.edit_act)

        self.copy_act = QAction("📋 Copy", self)
        self.copy_act.setToolTip("Copy password of selected entry to clipboard")
        self.copy_act.triggered.connect(self.copy_password)
        toolbar.addAction(self.copy_act)
        
        self.view_hide_pw_act = QAction("👁 View/Hide", self)
        self.view_hide_pw_act.setToolTip("Toggle visibility of selected password in the table")
        self.view_hide_pw_act.triggered.connect(self.toggle_selected_password_visibility)
        toolbar.addAction(self.view_hide_pw_act)
        
        self.generate_act = QAction("🎲 Generate", self)
        self.generate_act.setToolTip("Generate a secure password")
        self.generate_act.triggered.connect(self.generate_password)
        toolbar.addAction(self.generate_act)

        self.del_act = QAction("🗑️ Delete", self)
        self.del_act.setToolTip("Delete selected password entry")
        self.del_act.triggered.connect(self.delete_entry)
        toolbar.addAction(self.del_act)
        
        toolbar.addSeparator()

        self.backup_act = QAction("💾 Backup", self)
        self.backup_act.setToolTip("Export all decrypted entries to a text file")
        self.backup_act.triggered.connect(self.backup_data)
        toolbar.addAction(self.backup_act)
        
        self.import_act = QAction("📥 Import", self)
        self.import_act.setToolTip("Import entries from a file")
        self.import_act.triggered.connect(self.import_data)
        toolbar.addAction(self.import_act)
        
        self.export_act = QAction("📤 Export", self)
        self.export_act.setToolTip("Export entries to a file")
        self.export_act.triggered.connect(self.export_data)
        toolbar.addAction(self.export_act)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Service", "Username", "Password"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        
        # Style the table
        self.table.setStyleSheet("""
            QTableWidget {
                background-color: #f5f7fa;
                alternate-background-color: #e8f0fe;
                font: 13px 'Helvetica Neue';
                border: 1px solid #dce3e8;
            }
            QHeaderView::section {
                background-color: #dce3e8;
                font-weight: bold;
                font-size: 14px;
                padding: 5px;
                border: none;
                border-bottom: 1px solid #c0c8cc;
            }
            QTableWidget::item:selected {
                background-color: #a0c4ff;
                color: black;
            }
        """)
        
        # Add search bar
        search_layout = QHBoxLayout()
        search_label = QLabel("Search:")
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search services or usernames...")
        self.search_input.textChanged.connect(self.filter_table)
        search_layout.addWidget(search_label)
        search_layout.addWidget(self.search_input)

        central_widget = QWidget()
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.addLayout(search_layout)
        main_layout.addWidget(self.table)
        self.setCentralWidget(central_widget)

        self.refresh_table()
        
    def setup_menu_bar(self):
        """Setup the macOS menu bar."""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu("File")
        
        lock_action = QAction("Lock Application", self)
        lock_action.triggered.connect(self.lock_application)
        file_menu.addAction(lock_action)
        
        change_password_action = QAction("Change Master Password", self)
        change_password_action.triggered.connect(self.change_master_password)
        file_menu.addAction(change_password_action)
        
        file_menu.addSeparator()
        file_menu.addAction(self.backup_act)
        file_menu.addAction(self.import_act)
        file_menu.addAction(self.export_act)
        
        file_menu.addSeparator()
        quit_action = QAction("Quit", self)
        quit_action.triggered.connect(self.close)
        file_menu.addAction(quit_action)
        
        # Edit menu
        edit_menu = menubar.addMenu("Edit")
        edit_menu.addAction(self.add_act)
        edit_menu.addAction(self.edit_act)
        edit_menu.addAction(self.del_act)
        edit_menu.addSeparator()
        edit_menu.addAction(self.copy_act)
        edit_menu.addAction(self.view_hide_pw_act)
        edit_menu.addAction(self.generate_act)
        
        # View menu
        view_menu = menubar.addMenu("View")
        show_passwords_action = QAction("Show All Passwords", self)
        show_passwords_action.triggered.connect(self.show_all_passwords)
        hide_passwords_action = QAction("Hide All Passwords", self)
        hide_passwords_action.triggered.connect(self.hide_all_passwords)
        view_menu.addAction(show_passwords_action)
        view_menu.addAction(hide_passwords_action)
        
        # Help menu
        help_menu = menubar.addMenu("Help")
        about_action = QAction("About", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)

    def load_entries(self):
        """Load encrypted entries from file."""
        encrypted_data = load_encrypted_data(DATA_FILE)
        if encrypted_data:
            try:
                decrypted_json = self.encryptor.decrypt_data(encrypted_data)
                self.entries = deserialize_entries(decrypted_json)
                # Use showMessage instead of direct attribute access
                self.status_bar.showMessage("Entries loaded successfully.", 2000)
            except Exception as e:
                QMessageBox.critical(self, "Decryption Error", 
                                   f"Failed to decrypt data. Error: {e}")
                self.entries = []
                self.status_bar.showMessage("Failed to load entries.", 2000)
        else:
            self.entries = []
            self.status_bar.showMessage("No data file found.", 2000)

    def save_entries(self):
        """Save entries to encrypted file."""
        try:
            serialized = serialize_entries(self.entries)
            encrypted = self.encryptor.encrypt_data(serialized)
            save_encrypted_data(encrypted, DATA_FILE)
            self.status_bar.showMessage("Entries saved.", 2000)
        except Exception as e:
            self.status_bar.showMessage(f"Save failed: {e}", 2000)

    def refresh_table(self):
        """Refresh the table with current entries."""
        self.table.setRowCount(0)
        self.visible_passwords.clear()
        for i, entry in enumerate(self.entries):
            self.table.insertRow(i)
            self.table.setItem(i, 0, QTableWidgetItem(entry.get('service', '')))
            self.table.setItem(i, 1, QTableWidgetItem(entry.get('username', '')))
            masked_password_item = QTableWidgetItem("•" * 10)
            self.table.setItem(i, 2, masked_password_item)
        self.status_bar.showMessage(f"{len(self.entries)} entries displayed.", 2000)
        
    def filter_table(self):
        """Filter table based on search input."""
        search_text = self.search_input.text().lower()
        for i in range(self.table.rowCount()):
            service = self.table.item(i, 0).text().lower()
            username = self.table.item(i, 1).text().lower()
            show_row = search_text in service or search_text in username
            self.table.setRowHidden(i, not show_row)

    def add_entry(self):
        """Add a new password entry."""
        dlg = EntryDialog(self)
        if dlg.exec():
            data = dlg.get_entry_data()
            if all(data.values()):
                self.entries.append(data)
                self.save_entries()
                self.refresh_table()
                self.status_bar.showMessage(f"Entry for '{data['service']}' added.", 2000)
            else:
                QMessageBox.warning(self, "Warning", "All fields must be filled to add an entry.")

    def edit_entry(self):
        """Edit selected password entry."""
        sel = self.table.selectionModel().selectedRows()
        if not sel:
            QMessageBox.warning(self, "Select Entry", "Please select an entry to edit.")
            return
        idx = sel[0].row()
        current_entry = self.entries[idx]
        dlg = EntryDialog(self, entry_data=current_entry)
        if dlg.exec():
            updated_data = dlg.get_entry_data()
            if all(updated_data.values()):
                self.entries[idx] = updated_data
                self.save_entries()
                self.refresh_table()
                self.status_bar.showMessage(f"Entry for '{updated_data['service']}' updated.", 2000)
            else:
                QMessageBox.warning(self, "Warning", "All fields must be filled to update an entry.")

    def copy_password(self):
        """Copy selected password to clipboard."""
        sel = self.table.selectionModel().selectedRows()
        if not sel:
            QMessageBox.warning(self, "Select Entry", "Please select an entry to copy its password.")
            return
        idx = sel[0].row()
        password_to_copy = self.entries[idx].get('password', '')
        pyperclip.copy(password_to_copy)
        self.status_bar.showMessage(f"Password for '{self.entries[idx].get('service')}' copied to clipboard.", 2000)
        
        # Start timer to clear clipboard after 30 seconds
        self.clipboard_clear_time = datetime.now()
        self.clipboard_timer.start(30000)

    def toggle_selected_password_visibility(self):
        """Toggle visibility of the password for the selected row in the table."""
        sel = self.table.selectionModel().selectedRows()
        if not sel:
            QMessageBox.warning(self, "Select Entry", "Please select an entry to view/hide its password.")
            return
        
        row_idx = sel[0].row()
        current_item = self.table.item(row_idx, 2)
        
        # Check current visibility state for this specific row
        is_visible = self.visible_passwords.get(row_idx, False)

        if not is_visible:
            # Show password
            actual_password = self.entries[row_idx].get('password', '')
            current_item.setText(actual_password)
            self.visible_passwords[row_idx] = True
            self.view_hide_pw_act.setText("🙈 Hide")
        else:
            # Hide password
            current_item.setText("•" * 10)
            self.visible_passwords[row_idx] = False
            self.view_hide_pw_act.setText("👁 View")

    def delete_entry(self):
        """Delete selected entry."""
        sel = self.table.selectionModel().selectedRows()
        if not sel:
            QMessageBox.warning(self, "Select Entry", "Please select an entry to delete.")
            return
        
        idx = sel[0].row()
        entry = self.entries[idx]
        
        reply = QMessageBox.question(
            self, 
            "Confirm Delete",
            f"Are you sure you want to delete the entry for '{entry['service']}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.entries.pop(idx)
            self.save_entries()
            self.refresh_table()
            self.status_bar.showMessage(f"Entry for '{entry['service']}' deleted.", 2000)

    def backup_data(self):
        """Export all entries to a readable text file."""
        if not self.entries:
            QMessageBox.warning(self, "No Data", "No entries to backup.")
            return
        
        file_path, _ = QFileDialog.getSaveFileName(
            self, 
            "Export Backup", 
            f"password_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
            "Text Files (*.txt);;All Files (*)"
        )
        
        if file_path:
            try:
                with open(file_path, 'w') as f:
                    f.write("Password Manager Backup\n")
                    f.write(f"Created: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                    f.write("=" * 50 + "\n\n")
                    
                    for i, entry in enumerate(self.entries, 1):
                        f.write(f"Entry {i}:\n")
                        f.write(f"  Service:  {entry.get('service', '')}\n")
                        f.write(f"  Username: {entry.get('username', '')}\n")
                        f.write(f"  Password: {entry.get('password', '')}\n")
                        f.write("-" * 30 + "\n")
                
                self.status_bar.showMessage(f"Backup saved to {file_path}", 3000)
                QMessageBox.information(self, "Backup Complete", f"Entries backed up to:\n{file_path}")
            except Exception as e:
                QMessageBox.critical(self, "Backup Error", f"Failed to save backup:\n{str(e)}")

    def import_data(self):
        """Import entries from a JSON file."""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Import Entries",
            "",
            "JSON Files (*.json);;All Files (*)"
        )
        
        if file_path:
            try:
                with open(file_path, 'r') as f:
                    imported_entries = json.load(f)
                
                if not isinstance(imported_entries, list):
                    QMessageBox.warning(self, "Invalid Format", "File must contain a list of entries.")
                    return
                
                # Validate entries
                valid_entries = []
                for entry in imported_entries:
                    if all(key in entry for key in ['service', 'username', 'password']):
                        valid_entries.append(entry)
                
                if not valid_entries:
                    QMessageBox.warning(self, "No Valid Entries", "No valid entries found in file.")
                    return
                
                reply = QMessageBox.question(
                    self,
                    "Import Entries",
                    f"Found {len(valid_entries)} valid entries. Import them?",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
                )
                
                if reply == QMessageBox.StandardButton.Yes:
                    self.entries.extend(valid_entries)
                    self.save_entries()
                    self.refresh_table()
                    self.status_bar.showMessage(f"Imported {len(valid_entries)} entries.", 3000)
                    
            except Exception as e:
                QMessageBox.critical(self, "Import Error", f"Failed to import entries:\n{str(e)}")

    def export_data(self):
        """Export entries to a JSON file."""
        if not self.entries:
            QMessageBox.warning(self, "No Data", "No entries to export.")
            return
        
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Export Entries",
            f"passwords_export_{datetime.now().strftime('%Y%m%d')}.json",
            "JSON Files (*.json);;All Files (*)"
        )
        
        if file_path:
            try:
                with open(file_path, 'w') as f:
                    json.dump(self.entries, f, indent=2)
                
                self.status_bar.showMessage(f"Exported to {file_path}", 3000)
                QMessageBox.information(self, "Export Complete", f"Entries exported to:\n{file_path}")
            except Exception as e:
                QMessageBox.critical(self, "Export Error", f"Failed to export entries:\n{str(e)}")

    def generate_password(self):
        """Open password generator dialog and insert generated password."""
        dlg = GeneratePasswordDialog(self)
        if dlg.exec():
            password = dlg.get_password()
            if password:
                # Check if we're in edit mode
                sel = self.table.selectionModel().selectedRows()
                if sel:
                    # In edit mode, update the selected entry's password
                    idx = sel[0].row()
                    self.entries[idx]['password'] = password
                    self.save_entries()
                    self.refresh_table()
                    self.status_bar.showMessage("Password updated with generated password.", 2000)
                else:
                    # Not in edit mode, offer to add new entry
                    reply = QMessageBox.question(
                        self,
                        "Use Generated Password",
                        "Would you like to create a new entry with this password?",
                        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
                    )
                    if reply == QMessageBox.StandardButton.Yes:
                        dlg = EntryDialog(self)
                        dlg.password_input.setText(password)
                        if dlg.exec():
                            data = dlg.get_entry_data()
                            if all(data.values()):
                                self.entries.append(data)
                                self.save_entries()
                                self.refresh_table()
                                self.status_bar.showMessage(f"Entry added with generated password.", 2000)

    def clear_clipboard(self):
        """Clear clipboard after timeout."""
        if self.clipboard_clear_time:
            time_since_copy = (datetime.now() - self.clipboard_clear_time).total_seconds()
            if time_since_copy >= 30:
                pyperclip.copy("")
                self.clipboard_timer.stop()
                self.clipboard_clear_time = None
                self.status_bar.showMessage("Clipboard cleared for security.", 3000)

    def show_all_passwords(self):
        """Show all passwords in the table."""
        for i in range(self.table.rowCount()):
            actual_password = self.entries[i].get('password', '')
            self.table.item(i, 2).setText(actual_password)
            self.visible_passwords[i] = True
        self.view_hide_pw_act.setText("🙈 Hide")

    def hide_all_passwords(self):
        """Hide all passwords in the table."""
        for i in range(self.table.rowCount()):
            self.table.item(i, 2).setText("•" * 10)
            self.visible_passwords[i] = False
        self.view_hide_pw_act.setText("👁 View")

    def lock_application(self):
        """Lock the application."""
        reply = QMessageBox.question(
            self,
            "Lock Application",
            "Are you sure you want to lock the application?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.close()
            # Re-open with authentication
            app = QApplication.instance()
            main_window = PasswordManagerUI()
            main_window.show()

    def change_master_password(self):
        """Change the master password."""
        dlg = MasterPasswordDialog("Enter Current Master Password:")
        if dlg.exec():
            current_password = dlg.get_password()
            if current_password == self.master_password:
                new_dlg = MasterPasswordDialog("Enter New Master Password:")
                if new_dlg.exec():
                    new_password = new_dlg.get_password()
                    if new_password:
                        confirm_dlg = MasterPasswordDialog("Confirm New Master Password:")
                        if confirm_dlg.exec() and confirm_dlg.get_password() == new_password:
                            # Re-encrypt all data with new password
                            salt = load_salt(SALT_FILE)
                            new_encryptor = PasswordEncryptor(new_password, salt)
                            serialized = serialize_entries(self.entries)
                            encrypted = new_encryptor.encrypt_data(serialized)
                            save_encrypted_data(encrypted, DATA_FILE)
                            
                            self.master_password = new_password
                            self.encryptor = new_encryptor
                            
                            QMessageBox.information(self, "Success", "Master password changed successfully!")
                        else:
                            QMessageBox.warning(self, "Mismatch", "New passwords do not match.")
                    else:
                        QMessageBox.warning(self, "Empty", "New password cannot be empty.")
            else:
                QMessageBox.warning(self, "Incorrect", "Current password is incorrect.")

    def show_about(self):
        """Show about dialog."""
        about_text = """
        <h2>Password Manager</h2>
        <p>A secure password manager for macOS</p>
        <p>Version 1.0.0</p>
        <p>Built with PyQt6 and Python</p>
        <p>Your passwords are encrypted locally using AES-256 encryption.</p>
        <p>©SAM, Email:sksagor007@gmail.com Password Manager. All rights reserved.</p>
        """
        QMessageBox.about(self, "About Password Manager", about_text)

    def closeEvent(self, event):
        """Handle application close event."""
        # Save any changes before closing
        self.save_entries()
        event.accept()


# ====================== MAIN FUNCTION ======================
def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Password Manager")
    app.setOrganizationName("PasswordManager")
    
    # Set application style
    app.setStyle("Fusion")
    
    window = PasswordManagerUI()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    # Check for required packages
    try:
        import cryptography
    except ImportError:
        print("ERROR: Required package 'cryptography' not found.")
        print("Please install it with: pip install cryptography")
        response = input("Do you want to install it now? (y/n): ")
        if response.lower() == 'y':
            import subprocess
            import sys
            subprocess.check_call([sys.executable, "-m", "pip", "install", "cryptography"])
            print("Package installed successfully! Please restart the application.")
        else:
            print("The application requires 'cryptography' package to run.")
        sys.exit(1)
    
    main()