"""SQLite persistence with vault-key encryption.

All secret fields are encrypted with the runtime vault key provided by
encryption.encrypt()/decrypt(), which are bound to the user’s master password.
"""

from __future__ import annotations

import json
import os
import random
import sqlite3
import string
from datetime import datetime

from encryption import encrypt, decrypt

DB_FILE = "passwords.db"


def get_db_connection():
    conn = sqlite3.connect(DB_FILE)
    return conn


def create_tables():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Passwords table
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS passwords (
            id INTEGER PRIMARY KEY,
            title TEXT NOT NULL,
            username TEXT,
            password BLOB NOT NULL,
            recovery_codes BLOB,
            category TEXT,
            is_favorite INTEGER DEFAULT 0,
            website TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT
        )
        """
    )
    
    # Credit cards table
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS credit_cards (
            id INTEGER PRIMARY KEY,
            title TEXT NOT NULL,
            cardholder_name BLOB NOT NULL,
            card_number BLOB NOT NULL,
            expiry_month BLOB NOT NULL,
            expiry_year BLOB NOT NULL,
            cvv BLOB NOT NULL,
            category TEXT,
            is_favorite INTEGER DEFAULT 0,
            created_at TEXT NOT NULL,
            updated_at TEXT
        )
        """
    )
    
    # Notes table
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY,
            title TEXT NOT NULL,
            content BLOB NOT NULL,
            category TEXT,
            is_favorite INTEGER DEFAULT 0,
            created_at TEXT NOT NULL,
            updated_at TEXT
        )
        """
    )
    
    # Categories table
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL UNIQUE,
            icon TEXT,
            created_at TEXT NOT NULL
        )
        """
    )
    
    conn.commit()
    conn.close()
    
    # Upgrade existing schema if needed
    upgrade_schema()


def upgrade_schema():
    """Upgrade existing database schema to add new columns."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Check if passwords table has the new columns
        cursor.execute("PRAGMA table_info(passwords)")
        columns = {col[1] for col in cursor.fetchall()}
        
        # Add missing columns to passwords table
        if 'category' not in columns:
            cursor.execute("ALTER TABLE passwords ADD COLUMN category TEXT")
        if 'is_favorite' not in columns:
            cursor.execute("ALTER TABLE passwords ADD COLUMN is_favorite INTEGER DEFAULT 0")
        if 'website' not in columns:
            cursor.execute("ALTER TABLE passwords ADD COLUMN website TEXT")
        if 'updated_at' not in columns:
            cursor.execute("ALTER TABLE passwords ADD COLUMN updated_at TEXT")
            
        conn.commit()
    except Exception as e:
        print(f"Schema upgrade info: {e}")
    finally:
        conn.close()


def generate_secure_password(length=10, numbers=False, symbols=False):
    """Generates a random, secure password."""
    chars = string.ascii_letters
    if numbers:
        chars += string.digits
    if symbols:
        chars += string.punctuation

    if length < 10:
        length = 10  # Minimum password length

    return "".join(random.choice(chars) for _ in range(length))


def store_password(title, username, password, recovery_codes=None, category=None, website=None):
    conn = get_db_connection()
    cursor = conn.cursor()
    encrypted_password = encrypt(password)
    encrypted_codes = encrypt(recovery_codes) if recovery_codes else None

    cursor.execute(
        """
        INSERT INTO passwords (title, username, password, recovery_codes, category, website, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (title, username, encrypted_password, encrypted_codes, category, website, 
         datetime.now().isoformat(), datetime.now().isoformat()),
    )
    conn.commit()
    conn.close()
    return True


def list_passwords():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, username, category, is_favorite FROM passwords ORDER BY title")
    rows = cursor.fetchall()
    conn.close()
    return rows


def get_password_details(entry_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM passwords WHERE id = ?", (entry_id,))
    row = cursor.fetchone()
    conn.close()

    if row:
        decrypted_password = decrypt(row[3])
        decrypted_codes = decrypt(row[4]) if row[4] else None
        return {
            "id": row[0],
            "title": row[1],
            "username": row[2],
            "password": decrypted_password,
            "recovery_codes": decrypted_codes,
            "category": row[5],
            "is_favorite": row[6],
            "website": row[7],
            "created_at": row[8],
            "updated_at": row[9],
        }
    return None


def update_password(entry_id, title, username, password, recovery_codes=None, category=None, website=None):
    conn = get_db_connection()
    cursor = conn.cursor()
    encrypted_password = encrypt(password)
    encrypted_codes = encrypt(recovery_codes) if recovery_codes else None

    cursor.execute(
        """
        UPDATE passwords
        SET title = ?, username = ?, password = ?, recovery_codes = ?, category = ?, website = ?, updated_at = ?
        WHERE id = ?
        """,
        (title, username, encrypted_password, encrypted_codes, category, website, 
         datetime.now().isoformat(), entry_id),
    )
    conn.commit()
    conn.close()
    return True


def delete_password_entry(entry_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM passwords WHERE id = ?", (entry_id,))
    conn.commit()
    conn.close()
    return True


def migrate_up(data):
    """Migrates passwords from a JSON file into the database."""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("BEGIN TRANSACTION")
    try:
        for item in data:
            encrypted_password = encrypt(item['password'])
            encrypted_codes = encrypt(item.get('recovery_codes')) if item.get('recovery_codes') else None
            cursor.execute(
                """
                INSERT INTO passwords (title, username, password, recovery_codes, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (item['title'], item['username'], encrypted_password, encrypted_codes, datetime.now().isoformat()),
            )
        conn.commit()
        return "Migration successful!"
    except Exception as e:
        conn.rollback()
        return f"Migration failed: {e}"
    finally:
        conn.close()


def migrate_down():
    """Deletes all passwords from the database."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM passwords")
    conn.commit()
    conn.close()
    return "All passwords cleared from DB."


def export_passwords():
    """Exports all passwords to a JSON file."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM passwords")
    records = cursor.fetchall()
    conn.close()

    exported_data = []
    for record in records:
        decrypted_password = decrypt(record[3])
        decrypted_codes = decrypt(record[4]) if record[4] else None
        exported_data.append({
            "id": record[0],
            "title": record[1],
            "username": record[2],
            "password": decrypted_password,
            "recovery_codes": decrypted_codes,
            "created_at": record[5]
        })

    file_path = os.path.join(os.getcwd(), "Exported.json")
    with open(file_path, "w", encoding="utf-8") as f_json:
        json.dump(exported_data, f_json, indent=4)

    return f"Passwords exported to {file_path}"


# ========== CREDIT CARDS ==========

def store_credit_card(title, cardholder_name, card_number, expiry_month, expiry_year, cvv, category=None):
    """Store a new credit card."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    encrypted_name = encrypt(cardholder_name)
    encrypted_number = encrypt(card_number)
    encrypted_month = encrypt(expiry_month)
    encrypted_year = encrypt(expiry_year)
    encrypted_cvv = encrypt(cvv)
    
    cursor.execute(
        """
        INSERT INTO credit_cards (title, cardholder_name, card_number, expiry_month, expiry_year, cvv, category, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (title, encrypted_name, encrypted_number, encrypted_month, encrypted_year, encrypted_cvv, category,
         datetime.now().isoformat(), datetime.now().isoformat()),
    )
    conn.commit()
    conn.close()
    return True


def list_credit_cards():
    """List all credit cards (returns only non-sensitive data)."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, category, is_favorite FROM credit_cards ORDER BY title")
    rows = cursor.fetchall()
    conn.close()
    return rows


def get_credit_card_details(card_id):
    """Get full credit card details."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM credit_cards WHERE id = ?", (card_id,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return {
            "id": row[0],
            "title": row[1],
            "cardholder_name": decrypt(row[2]),
            "card_number": decrypt(row[3]),
            "expiry_month": decrypt(row[4]),
            "expiry_year": decrypt(row[5]),
            "cvv": decrypt(row[6]),
            "category": row[7],
            "is_favorite": row[8],
            "created_at": row[9],
            "updated_at": row[10],
        }
    return None


def update_credit_card(card_id, title, cardholder_name, card_number, expiry_month, expiry_year, cvv, category=None):
    """Update a credit card."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    encrypted_name = encrypt(cardholder_name)
    encrypted_number = encrypt(card_number)
    encrypted_month = encrypt(expiry_month)
    encrypted_year = encrypt(expiry_year)
    encrypted_cvv = encrypt(cvv)
    
    cursor.execute(
        """
        UPDATE credit_cards
        SET title = ?, cardholder_name = ?, card_number = ?, expiry_month = ?, expiry_year = ?, cvv = ?, category = ?, updated_at = ?
        WHERE id = ?
        """,
        (title, encrypted_name, encrypted_number, encrypted_month, encrypted_year, encrypted_cvv, category,
         datetime.now().isoformat(), card_id),
    )
    conn.commit()
    conn.close()
    return True


def delete_credit_card(card_id):
    """Delete a credit card."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM credit_cards WHERE id = ?", (card_id,))
    conn.commit()
    conn.close()
    return True


# ========== NOTES ==========

def store_note(title, content, category=None):
    """Store a new encrypted note."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    encrypted_content = encrypt(content)
    
    cursor.execute(
        """
        INSERT INTO notes (title, content, category, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?)
        """,
        (title, encrypted_content, category, datetime.now().isoformat(), datetime.now().isoformat()),
    )
    conn.commit()
    conn.close()
    return True


def list_notes():
    """List all notes."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, category, is_favorite FROM notes ORDER BY title")
    rows = cursor.fetchall()
    conn.close()
    return rows


def get_note_details(note_id):
    """Get full note details."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM notes WHERE id = ?", (note_id,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return {
            "id": row[0],
            "title": row[1],
            "content": decrypt(row[2]),
            "category": row[3],
            "is_favorite": row[4],
            "created_at": row[5],
            "updated_at": row[6],
        }
    return None


def update_note(note_id, title, content, category=None):
    """Update a note."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    encrypted_content = encrypt(content)
    
    cursor.execute(
        """
        UPDATE notes
        SET title = ?, content = ?, category = ?, updated_at = ?
        WHERE id = ?
        """,
        (title, encrypted_content, category, datetime.now().isoformat(), note_id),
    )
    conn.commit()
    conn.close()
    return True


def delete_note(note_id):
    """Delete a note."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM notes WHERE id = ?", (note_id,))
    conn.commit()
    conn.close()
    return True


# ========== CATEGORIES ==========

def add_category(name, icon="📁"):
    """Add a new category."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute(
            """
            INSERT INTO categories (name, icon, created_at)
            VALUES (?, ?, ?)
            """,
            (name, icon, datetime.now().isoformat()),
        )
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        conn.close()
        return False  # Category already exists


def list_categories():
    """List all categories."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, icon FROM categories ORDER BY name")
    rows = cursor.fetchall()
    conn.close()
    return rows


def delete_category(category_id):
    """Delete a category."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM categories WHERE id = ?", (category_id,))
    conn.commit()
    conn.close()
    return True


# ========== FAVORITES ==========

def toggle_favorite(item_type, item_id):
    """Toggle favorite status for an item (password, card, or note)."""
    table_map = {
        "password": "passwords",
        "card": "credit_cards",
        "note": "notes"
    }
    
    if item_type not in table_map:
        return False
        
    table = table_map[item_type]
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Get current status
    cursor.execute(f"SELECT is_favorite FROM {table} WHERE id = ?", (item_id,))
    row = cursor.fetchone()
    
    if row:
        new_status = 0 if row[0] else 1
        cursor.execute(f"UPDATE {table} SET is_favorite = ? WHERE id = ?", (new_status, item_id))
        conn.commit()
        conn.close()
        return True
    
    conn.close()
    return False


def get_favorites():
    """Get all favorite items."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    favorites = {
        "passwords": [],
        "cards": [],
        "notes": []
    }
    
    # Get favorite passwords
    cursor.execute("SELECT id, title, username FROM passwords WHERE is_favorite = 1 ORDER BY title")
    favorites["passwords"] = cursor.fetchall()
    
    # Get favorite cards
    cursor.execute("SELECT id, title FROM credit_cards WHERE is_favorite = 1 ORDER BY title")
    favorites["cards"] = cursor.fetchall()
    
    # Get favorite notes
    cursor.execute("SELECT id, title FROM notes WHERE is_favorite = 1 ORDER BY title")
    favorites["notes"] = cursor.fetchall()
    
    conn.close()
    return favorites


class Color:
    """ANSI escape codes for console text colors."""
    PURPLE = '\033[95m'
    CYAN = '\033[96m'
    DARKCYAN = '\033[36m'
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    END = '\033[0m'


def main():
    """Main function to run the command-line interface."""
    create_tables()

    while True:
        print(f"\n{Color.CYAN}--- Password Manager Menu ---{Color.END}")
        print(f"{Color.CYAN}1. Generate a new password{Color.END}")
        print(f"{Color.CYAN}2. Store a new password{Color.END}")
        print(f"{Color.CYAN}3. List all passwords{Color.END}")
        print(f"{Color.CYAN}4. Show details of a specific password{Color.END}")
        print(f"{Color.CYAN}5. Update an existing password{Color.END}")
        print(f"{Color.CYAN}6. Migrate passwords from a file{Color.END}")
        print(f"{Color.CYAN}7. Clear all passwords{Color.END}")
        print(f"{Color.CYAN}8. Export all passwords to a file{Color.END}")
        print(f"{Color.CYAN}9. Exit{Color.END}")
        print(f"{Color.CYAN}----------------------------{Color.END}")

        choice = input(f"{Color.BLUE}Enter your choice (1-9): {Color.END}")

        if choice == '1':
            print(f"\n{Color.YELLOW}Generating a secure password...{Color.END}")
            length_input = input(f"{Color.GREEN}Enter password length (min 10): {Color.END}") or "10"
            length = max(10, int(length_input))

            include_numbers = input(f"{Color.GREEN}Include numbers? (y/n): {Color.END}").lower() == 'y'
            include_symbols = input(f"{Color.GREEN}Include symbols? (y/n): {Color.END}").lower() == 'y'

            password = generate_secure_password(length, include_numbers, include_symbols)
            print(f"{Color.YELLOW}Generated Password:{Color.END} {Color.BOLD}{password}{Color.END}")

            save_option = input(f"{Color.GREEN}Do you want to save this password? (y/n): {Color.END}").lower()
            if save_option == 'y':
                title = input(f"{Color.GREEN}Enter title: {Color.END}")
                username = input(f"{Color.GREEN}Enter username: {Color.END}")
                recovery_codes = input(f"{Color.GREEN}Enter recovery codes (comma-separated): {Color.END}")
                store_password(title, username, password, recovery_codes)
                print(f"{Color.GREEN}Password stored successfully!{Color.END}")

        elif choice == '2':
            print(f"\n{Color.YELLOW}Storing a new password...{Color.END}")
            title = input(f"{Color.GREEN}Enter title: {Color.END}")
            username = input(f"{Color.GREEN}Enter username: {Color.END}")
            password = input(f"{Color.GREEN}Enter password: {Color.END}")
            recovery_codes = input(f"{Color.GREEN}Enter recovery codes (comma-separated): {Color.END}")
            store_password(title, username, password, recovery_codes)
            print(f"{Color.GREEN}Password stored successfully!{Color.END}")

        elif choice == '3':
            print(f"\n{Color.YELLOW}Listing all passwords...{Color.END}")
            passwords = list_passwords()
            if passwords:
                print(f"{Color.BOLD}{Color.UNDERLINE}{Color.CYAN}{'ID':<5} {'Title':<50} {'Username':<50}{Color.END}")
                print("-" * 105)
                for pwd in passwords:
                    print(f"{Color.YELLOW}{pwd[0]:<5}{Color.END} {pwd[1]:<50} {pwd[2]:<50}")
            else:
                print(f"{Color.RED}No passwords found.{Color.END}")

        elif choice == '4':
            print(f"\n{Color.YELLOW}Showing password details...{Color.END}")
            try:
                password_id = int(input(f"{Color.GREEN}Enter password ID: {Color.END}"))
                details = get_password_details(password_id)
                if details:
                    print(f"\n{Color.YELLOW}Password Details:{Color.END}")
                    print("-" * 30)
                    for key, value in details.items():
                        print(f"{Color.DARKCYAN}{key:<20}: {Color.END}{value}")
                else:
                    print(f"{Color.RED}No password found with ID {password_id}{Color.END}")
            except ValueError:
                print(f"{Color.RED}Invalid input. Please enter a number.{Color.END}")

        elif choice == '5':
            print(f"\n{Color.YELLOW}Updating an existing password...{Color.END}")
            try:
                password_id = int(input(f"{Color.GREEN}Enter the ID of the password to update: {Color.END}"))
                details = get_password_details(password_id)
                if not details:
                    print(f"{Color.RED}No password found with ID {password_id}{Color.END}")
                    continue

                print(f"{Color.BLUE}Current details for ID {password_id}:{Color.END}")
                print(f"Title: {details['title']}")
                print(f"Username: {details['username']}")
                print("Password: [Hidden]")

                new_title = input(f"{Color.GREEN}Enter new title (or press Enter to keep '{details['title']}'): {Color.END}") or details['title']
                new_username = input(f"{Color.GREEN}Enter new username (or press Enter to keep '{details['username']}'): {Color.END}") or details['username']
                new_password = input(f"{Color.GREEN}Enter new password (or press Enter to keep current): {Color.END}")
                new_password = new_password or details['password']
                new_recovery_codes = input(f"{Color.GREEN}Enter new recovery codes (or press Enter to keep '{details['recovery_codes']}'): {Color.END}") or details['recovery_codes']

                if update_password(password_id, new_title, new_username, new_password, new_recovery_codes):
                    print(f"{Color.GREEN}Password updated successfully! ✅{Color.END}")
                else:
                    print(f"{Color.RED}Failed to update password. 😔{Color.END}")

            except ValueError:
                print(f"{Color.RED}Invalid input. Please enter a valid password ID.{Color.END}")

        elif choice == '6':
            print(f"\n{Color.YELLOW}Starting migration...{Color.END}")
            if not os.path.exists("Exported.json"):
                print(f"{Color.RED}Error: Exported.json file not found.{Color.END}")
                continue
            with open("Exported.json", 'r', encoding="utf-8") as f:
                records = json.load(f)
            response = migrate_up(records)
            print(response)

        elif choice == '7':
            response = migrate_down()
            print(f"{Color.GREEN}{response}{Color.END}")

        elif choice == '8':
            response = export_passwords()
            print(f"{Color.GREEN}{response}{Color.END}")

        elif choice == '9':
            print(f"{Color.GREEN}Exiting. Goodbye! 👋{Color.END}")
            break

        else:
            print(f"{Color.RED}Invalid choice. Please enter a number from 1 to 9.{Color.END}")


if __name__ == "__main__":
    main()
