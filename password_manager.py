"""Compatibility shim: reuse the secured database module.

This file historically duplicated the CRUD logic. It now re-exports the
vault-backed functions from database.py to keep a single source of truth.
"""

from database import (
    DB_FILE,
    Color,
    create_tables,
    delete_password_entry,
    export_passwords,
    generate_secure_password,
    get_password_details,
    list_passwords,
    main,
    migrate_down,
    migrate_up,
    store_password,
    update_password,
)

# --- Main CLI Logic ---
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
            with open("Exported.json", 'r') as f:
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