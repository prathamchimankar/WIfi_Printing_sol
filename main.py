import os
import time
import win32api
import win32print
from colorama import Fore, Style, init

# Initialize colorama for colored output
init(autoreset=True)

# === CONFIGURATION ===
FILE_PATH = r"C:\Users\Pratham\Downloads\G582Q71ApplicationForm.pdf"

# === DASHBOARD HEADER ===
def print_header():
    os.system('cls' if os.name == 'nt' else 'clear')
    print(Fore.CYAN + "=" * 60)
    print(Fore.YELLOW + "🖨️  PYTHON AUTO PRINT DASHBOARD".center(60))
    print(Fore.CYAN + "=" * 60 + Style.RESET_ALL)

# === STATUS UPDATER ===
def status(msg, color=Fore.WHITE, sleep_time=1):
    print(color + msg + Style.RESET_ALL)
    time.sleep(sleep_time)

# === MAIN PROCESS ===
def main():
    print_header()
    
    status("🔍 Checking file path...", Fore.CYAN)
    if not os.path.exists(FILE_PATH):
        status("❌ File not found! Check the path and try again.", Fore.RED)
        return
    
    status("📁 File found successfully.", Fore.GREEN)
    
    # Get default printer
    status("🖨️ Detecting default printer...", Fore.CYAN)
    try:
        default_printer = win32print.GetDefaultPrinter()
        status(f"✅ Default printer detected: {default_printer}", Fore.GREEN)
    except Exception as e:
        status(f"⚠️ Could not detect printer: {e}", Fore.RED)
        return

    # Attempt to print
    status("📄 Sending file to printer...", Fore.YELLOW)
    try:
        win32api.ShellExecute(0, "print", FILE_PATH, None, ".", 0)
        status("✅ Print command sent successfully!", Fore.GREEN)
    except Exception as e:
        status(f"⚠️ Printing failed: {e}", Fore.RED)
        return

    # Progress simulation
    status("⏳ Waiting for printer spooler to process job...", Fore.CYAN, 2)
    for i in range(3):
        print(Fore.WHITE + f"   Printing... {'.' * (i + 1)}" + Style.RESET_ALL)
        time.sleep(1)
    
    status("🎉 Done! Print job dispatched to the printer.", Fore.GREEN)
    status("🧾 You can check the queue in 'Devices and Printers'.", Fore.CYAN)

if __name__ == "__main__":
    main()
