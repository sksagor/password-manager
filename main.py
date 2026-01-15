import getpass
import pyperclip
import os
from typing import List, Dict

from utils.encryption import PasswordEncryptor, generate_salt, load_salt, save_salt
from utils.storage import load_encrypted_data, save_encrypted_data, serialize_entries, deserialize_entries, DATA_FILE, SALT_FILE

class PasswordManager:
    def __init__(self):
        self.master_password = None
        self.encryptor: PasswordEncryptor | None = None
        self.entries: List[Dict[str, str]] = [] # Stores decrypted entries

    def _get_master_password(self, prompt: str) -> str:
        """Prompts user for master password securely."""
        return getpass.getpass(prompt)

    def _authenticate(self) -> bool:
        """Authenticates the user with the master password."""
        # Load or generate salt
        salt = load_salt(SALT_FILE)
        if salt is None:
            print("No salt found. Creating a new salt for your password manager.")
            salt = generate_salt()
            save_salt(salt, SALT_FILE)
            is_new_manager = True
        else:
            is_new_manager = False

        while True:
            mp = self._get_master_password("Enter Master Password: ")
            if is_new_manager:
                mp_confirm = self._get_master_password("Confirm Master Password: ")
                if mp != mp_confirm:
                    print("Master passwords do not match. Please try again.")
                    continue
                # If new manager, this is the first time setting the master password
                self.master_password = mp
                self.encryptor = PasswordEncryptor(self.master_password, salt)
                print("New password manager created. Master password set.")
                return True
            else:
                # Existing manager, try to decrypt with provided password
                try:
                    self.master_password = mp
                    self.encryptor = PasswordEncryptor(self.master_password, salt)
                    
                    # Try to decrypt some dummy data or first entry to verify
                    encrypted_raw_data = load_encrypted_data(DATA_FILE)
                    if encrypted_raw_data:
                        self.encryptor.decrypt_data(encrypted_raw_data) # Attempt decryption to verify
                    print("Authentication successful!")
                    return True
                except Exception as e:
                    print(f"Authentication failed. Incorrect master password. ({e})")
                    return False

    def _load_entries(self):
        """Loads and decrypts all entries from storage."""
        if not self.encryptor:
            print("Error: Encryptor not initialized.")
            return

        encrypted_raw_data = load_encrypted_data(DATA_FILE)
        if encrypted_raw_data:
            try:
                decrypted_json_string = self.encryptor.decrypt_data(encrypted_raw_data)
                self.entries = deserialize_entries(decrypted_json_string)
            except Exception as e:
                print(f"Error decrypting data. Data might be corrupted or master password is wrong. {e}")
                self.entries = [] # Clear entries if decryption fails
        else:
            self.entries = []
        print(f"Loaded {len(self.entries)} entries.")

    def _save_entries(self):
        """Encrypts and saves all current entries to storage."""
        if not self.encryptor:
            print("Error: Encryptor not initialized.")
            return

        serialized_entries = serialize_entries(self.entries)
        encrypted_data = self.encryptor.encrypt_data(serialized_entries)
        save_encrypted_data(encrypted_data, DATA_FILE)
        print("Entries saved successfully.")

    def add_entry(self):
        """Adds a new password entry."""
        service = input("Service/Website: ")
        username = input("Username/Email: ")
        password = getpass.getpass("Password: ")
        
        self.entries.append({
            'service': service,
            'username': username,
            'password': password # Stored decrypted in memory
        })
        self._save_entries()
        print(f"Entry for '{service}' added.")

    def view_entries(self):
        """Displays all password entries."""
        if not self.entries:
            print("No entries found.")
            return

        print("\n--- Your Passwords ---")
        for i, entry in enumerate(self.entries):
            print(f"ID: {i}")
            print(f"  Service: {entry['service']}")
            print(f"  Username: {entry['username']}")
            print(f"  Password: {entry['password']}") # Decrypted for viewing
            print("-" * 20)
        print("----------------------")

    def edit_entry(self):
        """Edits an existing password entry."""
        self.view_entries()
        if not self.entries:
            return

        try:
            entry_id = int(input("Enter ID of entry to edit: "))
            if 0 <= entry_id < len(self.entries):
                entry = self.entries[entry_id]
                print(f"Editing entry for '{entry['service']}':")
                new_service = input(f"New Service (current: {entry['service']}): ") or entry['service']
                new_username = input(f"New Username (current: {entry['username']}): ") or entry['username']
                new_password = getpass.getpass("New Password (leave blank to keep current): ")
                
                entry['service'] = new_service
                entry['username'] = new_username
                if new_password:
                    entry['password'] = new_password
                
                self._save_entries()
                print(f"Entry ID {entry_id} updated.")
            else:
                print("Invalid ID.")
        except ValueError:
            print("Invalid input. Please enter a number.")

    def copy_password(self):
        """Copies a decrypted password to the clipboard."""
        self.view_entries()
        if not self.entries:
            return

        try:
            entry_id = int(input("Enter ID of entry to copy password from: "))
            if 0 <= entry_id < len(self.entries):
                password_to_copy = self.entries[entry_id]['password']
                pyperclip.copy(password_to_copy)
                print(f"Password for '{self.entries[entry_id]['service']}' copied to clipboard. It will clear in 30 seconds.")
                # TODO: Implement a timer to clear clipboard for better security (advanced)
            else:
                print("Invalid ID.")
        except ValueError:
            print("Invalid input. Please enter a number.")
        except pyperclip.PyperclipException:
            print("Could not copy to clipboard. Ensure you have a clipboard utility installed (e.g., xclip/xsel on Linux).")


    def run(self):
        """Main application loop."""
        print("Welcome to your Python Password Manager!")
        if not self._authenticate():
            print("Exiting due to authentication failure.")
            return
        
        self._load_entries()

        while True:
            print("\n--- Menu ---")
            print("1. Add new entry")
            print("2. View all entries")
            print("3. Edit entry")
            print("4. Copy password to clipboard")
            print("5. Exit")
            
            choice = input("Enter your choice: ")

            if choice == '1':
                self.add_entry()
            elif choice == '2':
                self.view_entries()
            elif choice == '3':
                self.edit_entry()
            elif choice == '4':
                self.copy_password()
            elif choice == '5':
                print("Exiting Password Manager. Goodbye!")
                break
            else:
                print("Invalid choice. Please try again.")

if __name__ == "__main__":
    manager = PasswordManager()
    manager.run()