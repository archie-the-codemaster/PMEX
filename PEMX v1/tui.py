
import sys
from pathlib import Path

from matrix import generate_alphabet
from keygen import keygen, keywrite
from keyread import keyread
from encryption import encrypt
from decryption import decrypt


# ============================================================
# CONFIGURATION
# ============================================================

PROJECT_DIR = Path(__file__).resolve().parent
KEY_DIR = PROJECT_DIR / "keys"

DEFAULT_KEY = KEY_DIR / "pmex.key"

DEFAULT_MULTIPLIER = 123456789


# ============================================================
# TERMINAL FORMATTING
# ============================================================

RESET = "\033[0m"
BOLD = "\033[1m"

RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
GRAY = "\033[90m"


def clear_screen():
    print("\033[2J\033[H", end="")


def print_header():
    clear_screen()

    print(CYAN + BOLD)
    print("  ██████╗ ███╗   ███╗███████╗██╗  ██╗")
    print("  ██╔══██╗████╗ ████║██╔════╝╚██╗██╔╝")
    print("  ██████╔╝██╔████╔██║█████╗   ╚███╔╝ ")
    print("  ██╔═══╝ ██║╚██╔╝██║██╔══╝   ██╔██╗ ")
    print("  ██║     ██║ ╚═╝ ██║███████╗██╔╝ ██╗")
    print("  ╚═╝     ╚═╝     ╚═╝╚══════╝╚═╝  ╚═╝")
    print(RESET)

    print(GRAY + "  PRIME MATRIX ENCRYPTION")
    print("  Educational cryptography project" + RESET)
    print()


def success(message):
    print(GREEN + "[+] " + message + RESET)


def error(message):
    print(RED + "[!] " + message + RESET)


def info(message):
    print(CYAN + "[*] " + message + RESET)


def pause():
    input("\nPress ENTER to continue...")


# ============================================================
# INPUT HELPERS
# ============================================================

def ask_path(prompt, default=None):
    value = input(prompt).strip()

    if not value and default is not None:
        return Path(default)

    path = Path(value).expanduser()

    if not path.is_absolute():
        path = PROJECT_DIR / path

    return path


def ask_multiplier():
    while True:
        value = input(
            f"Multiplier [{DEFAULT_MULTIPLIER}]: "
        ).strip()

        if not value:
            return DEFAULT_MULTIPLIER

        try:
            multiplier = int(value)

            if multiplier <= 0:
                error("Multiplier must be positive.")
                continue

            return multiplier

        except ValueError:
            error("Please enter a valid integer.")


def confirm(prompt):
    answer = input(f"{prompt} [y/N]: ").strip().lower()
    return answer == "y"


# ============================================================
# KEY MANAGEMENT
# ============================================================

def list_keys():
    KEY_DIR.mkdir(parents=True, exist_ok=True)

    return sorted(KEY_DIR.glob("*.key"))


def select_key():
    keys = list_keys()

    if not keys:
        error("No keys found.")
        return None

    print("\nAvailable keys:\n")

    for index, path in enumerate(keys, start=1):
        print(f"  {index}. {path.name}")

    print()

    while True:
        choice = input("Select a key (or ENTER to cancel): ").strip()

        if not choice:
            return None

        try:
            index = int(choice) - 1

            if 0 <= index < len(keys):
                return keys[index]

            error("Invalid selection.")

        except ValueError:
            error("Please enter a number.")


def inspect_key(path):
    try:
        entries = keyread(path)

        print(f"\nKey: {path.name}")
        print(f"Entries: {len(entries)}")
        print("-" * 45)

        for entry in entries:
            print(
                f"{entry['ID']}  "
                f"{entry['Determinant']}"
            )

        return entries

    except (OSError, ValueError, TypeError) as exc:
        error(f"Could not read key: {exc}")
        return None


def generate_new_key():
    print_header()
    print(BOLD + "GENERATE NEW KEY" + RESET)
    print()

    filename = ask_path(
        "Output filename [keys/pmex.key]: ",
        DEFAULT_KEY
    )

    if filename.suffix != ".key":
        filename = filename.with_suffix(".key")

    if filename.exists():
        error("That file already exists.")
        return

    try:
        info("Generating prime matrices...")
        alphabet_data = generate_alphabet()

        info("Serializing key...")
        key_data = keygen(alphabet_data)

        keywrite(key_data, filename)

        success("Key generated successfully!")
        print(f"\nSaved to: {filename}")
        print(f"Alphabet entries: {len(alphabet_data)}")
        print(f"File size: {filename.stat().st_size:,} bytes")

    except (OSError, ValueError, TypeError) as exc:
        error(f"Key generation failed: {exc}")


def manage_keys():
    while True:
        print_header()

        print(BOLD + "KEY MANAGEMENT" + RESET)
        print()
        print("  1. List keys")
        print("  2. Inspect a key")
        print("  3. Delete a key")
        print("  4. Return")
        print()

        choice = input("Select an option: ").strip()

        if choice == "1":
            keys = list_keys()

            if not keys:
                info("No keys found.")
            else:
                for path in keys:
                    print(f"  {path.name}")

            pause()

        elif choice == "2":
            path = select_key()

            if path:
                inspect_key(path)

            pause()

        elif choice == "3":
            path = select_key()

            if path:
                if confirm(f"Delete {path.name}?"):
                    try:
                        path.unlink()
                        success("Key deleted.")
                    except OSError as exc:
                        error(str(exc))

            pause()

        elif choice == "4":
            return

        else:
            error("Invalid option.")
            pause()


# ============================================================
# ENCRYPTION
# ============================================================

def encrypt_message():
    print_header()

    print(BOLD + "ENCRYPT MESSAGE" + RESET)
    print()

    key_path = select_key()

    if key_path is None:
        pause()
        return

    try:
        alphabet_data = keyread(key_path)

        multiplier = ask_multiplier()

        print()
        plaintext = input("Plaintext: ")

        ciphertext = encrypt(
            plaintext,
            alphabet_data,
            multiplier
        )

        output_path = ask_path(
            "\nOutput file [message.pmxc]: ",
            "message.pmxc"
        )

        if output_path.exists():
            if not confirm("File exists. Overwrite it?"):
                info("Operation cancelled.")
                pause()
                return

        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_bytes(ciphertext)

        success("Encryption completed!")
        print(f"\nSaved to: {output_path}")
        print(f"Original size: {len(plaintext.encode('utf-8')):,} bytes")
        print(f"Ciphertext size: {len(ciphertext):,} bytes")

    except (OSError, ValueError, TypeError) as exc:
        error(f"Encryption failed: {exc}")

    pause()


# ============================================================
# DECRYPTION
# ============================================================

def decrypt_message():
    print_header()

    print(BOLD + "DECRYPT CIPHERTEXT" + RESET)
    print()

    key_path = select_key()

    if key_path is None:
        pause()
        return

    try:
        alphabet_data = keyread(key_path)

        multiplier = ask_multiplier()

        print()

        ciphertext_path = ask_path(
            "Ciphertext file: "
        )

        if not ciphertext_path.is_file():
            error("Ciphertext file does not exist.")
            pause()
            return

        ciphertext = ciphertext_path.read_bytes()

        plaintext = decrypt(
            ciphertext,
            alphabet_data,
            multiplier
        )

        print()
        success("Decryption completed!")
        print("\nRecovered plaintext:")
        print("-" * 45)
        print(plaintext)
        print("-" * 45)

        if confirm("\nSave plaintext to a file?"):
            output_path = ask_path(
                "Output filename [decrypted.txt]: ",
                "decrypted.txt"
            )

            if output_path.exists():
                if not confirm("File exists. Overwrite it?"):
                    info("Saving cancelled.")
                    pause()
                    return

            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_text(
                plaintext,
                encoding="utf-8"
            )

            success(f"Saved to {output_path}")

    except (OSError, ValueError, TypeError) as exc:
        error(f"Decryption failed: {exc}")

    pause()


# ============================================================
# MAIN MENU
# ============================================================

def main():
    KEY_DIR.mkdir(parents=True, exist_ok=True)

    while True:
        print_header()

        print(BOLD + "MAIN MENU" + RESET)
        print()

        print("  1. Generate a new key")
        print("  2. Encrypt a message")
        print("  3. Decrypt a ciphertext")
        print("  4. Manage keys")
        print("  5. Exit")
        print()

        choice = input("Select an option: ").strip()

        if choice == "1":
            generate_new_key()
            pause()

        elif choice == "2":
            encrypt_message()

        elif choice == "3":
            decrypt_message()

        elif choice == "4":
            manage_keys()

        elif choice == "5":
            print()
            success("Exiting PMEX.")
            sys.exit(0)

        else:
            error("Invalid option.")
            pause()


if __name__ == "__main__":
    try:
        main()

    except KeyboardInterrupt:
        print("\n\nInterrupted. Exiting PMEX.")
        sys.exit(130)
