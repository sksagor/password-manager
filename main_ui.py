import tkinter as tk
from tkinter import simpledialog, messagebox, ttk
import pyperclip

from utils.encryption import PasswordEncryptor, generate_salt, load_salt, save_salt
from utils.storage import load_encrypted_data, save_encrypted_data, serialize_entries, deserialize_entries, DATA_FILE, SALT_FILE

class PasswordManagerUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Mac Password Manager")
        self.entries = []
        self.encryptor = None
        self.master_password = None

        self.authenticate()
        if self.encryptor:
            self.load_entries()
            self.build_dashboard()

    def authenticate(self):
        # Load or create salt
        salt = load_salt(SALT_FILE)
        if salt is None:
            salt = generate_salt()
            save_salt(salt, SALT_FILE)
            messagebox.showinfo("Setup", "No salt found — creating new.")
            new_pwd = simpledialog.askstring("Master Password", "Set Master Password:", show='*')
            confirm_pwd = simpledialog.askstring("Confirm", "Confirm Master Password:", show='*')
            if new_pwd != confirm_pwd:
                messagebox.showerror("Error", "Passwords do not match.")
                self.root.destroy()
                return
            self.master_password = new_pwd
        else:
            pwd = simpledialog.askstring("Login", "Enter Master Password:", show='*')
            self.master_password = pwd

        try:
            self.encryptor = PasswordEncryptor(self.master_password, salt)
            # Test with existing data
            encrypted_raw_data = load_encrypted_data(DATA_FILE)
            if encrypted_raw_data:
                self.encryptor.decrypt_data(encrypted_raw_data)
        except Exception:
            messagebox.showerror("Auth Failed", "Incorrect Master Password.")
            self.root.destroy()

    def load_entries(self):
        encrypted_raw_data = load_encrypted_data(DATA_FILE)
        if encrypted_raw_data:
            try:
                decrypted_json = self.encryptor.decrypt_data(encrypted_raw_data)
                self.entries = deserialize_entries(decrypted_json)
            except Exception:
                messagebox.showerror("Error", "Failed to decrypt data.")
                self.entries = []
        else:
            self.entries = []

    def save_entries(self):
        serialized_entries = serialize_entries(self.entries)
        encrypted_data = self.encryptor.encrypt_data(serialized_entries)
        save_encrypted_data(encrypted_data, DATA_FILE)

    def build_dashboard(self):
        # Table
        self.tree = ttk.Treeview(self.root, columns=("Service", "Username", "Password"), show="headings")
        self.tree.heading("Service", text="Service")
        self.tree.heading("Username", text="Username")
        self.tree.heading("Password", text="Password")
        self.tree.pack(fill=tk.BOTH, expand=True)

        self.refresh_table()

        # Buttons
        frame = tk.Frame(self.root)
        frame.pack(fill=tk.X)

        tk.Button(frame, text="Add Entry", command=self.add_entry).pack(side=tk.LEFT, padx=5, pady=5)
        tk.Button(frame, text="Edit Entry", command=self.edit_entry).pack(side=tk.LEFT, padx=5, pady=5)
        tk.Button(frame, text="Copy Password", command=self.copy_password).pack(side=tk.LEFT, padx=5, pady=5)

    def refresh_table(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for entry in self.entries:
            self.tree.insert("", tk.END, values=(entry['service'], entry['username'], entry['password']))

    def add_entry(self):
        service = simpledialog.askstring("Service", "Service/Website:")
        username = simpledialog.askstring("Username", "Username/Email:")
        password = simpledialog.askstring("Password", "Password:", show='*')
        if service and username and password:
            self.entries.append({'service': service, 'username': username, 'password': password})
            self.save_entries()
            self.refresh_table()

    def edit_entry(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Edit", "Select an entry to edit.")
            return
        idx = self.tree.index(selected[0])
        entry = self.entries[idx]

        service = simpledialog.askstring("Service", "Service:", initialvalue=entry['service'])
        username = simpledialog.askstring("Username", "Username:", initialvalue=entry['username'])
        password = simpledialog.askstring("Password", "Password:", show='*') or entry['password']

        self.entries[idx] = {'service': service, 'username': username, 'password': password}
        self.save_entries()
        self.refresh_table()

    def copy_password(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Copy", "Select an entry to copy.")
            return
        idx = self.tree.index(selected[0])
        pyperclip.copy(self.entries[idx]['password'])
        messagebox.showinfo("Copied", "Password copied to clipboard.")

if __name__ == "__main__":
    root = tk.Tk()
    app = PasswordManagerUI(root)
    root.mainloop()