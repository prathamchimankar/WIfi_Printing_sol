# main.py
import os
import win32api
import win32print
import threading
import queue
import time
import uuid
import json
from datetime import datetime

# -------------------
# Configurable file for persistent tracking
# -------------------
DATA_FILE = "print_jobs.json"

# -------------------
# Thread-safe print queue
# -------------------
print_queue = queue.Queue()  # FCFS queue
completed_jobs = []          # Finished jobs
user_payments = []           # For vendor dashboard

# -------------------
# Helper: Load and Save Data
# -------------------
def load_data():
    """Load saved job data from file."""
    global completed_jobs, user_payments
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r") as f:
                data = json.load(f)
                completed_jobs[:] = data.get("completed_jobs", [])
                user_payments[:] = data.get("user_payments", [])
        except json.JSONDecodeError:
            print("⚠️ Could not load previous job data (corrupted file).")

def save_data():
    """Save job and payment data to file."""
    data = {
        "completed_jobs": completed_jobs,
        "user_payments": user_payments
    }
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)

# Load existing jobs on startup
load_data()

# -------------------
# Print function
# -------------------
def print_file(file_path):
    if not os.path.exists(file_path):
        return {"success": False, "message": f"File not found: {file_path}"}

    try:
        default_printer = win32print.GetDefaultPrinter()
        win32api.ShellExecute(0, "print", file_path, None, ".", 0)
        return {"success": True, "message": f"File sent to printer '{default_printer}'"}
    except Exception as e:
        return {"success": False, "message": f"Printing failed: {e}"}

# -------------------
# Add job to queue
# -------------------
def add_to_queue(file_path, username, page_count=1, cost_per_page=2):
    token = str(uuid.uuid4())[:8]
    total_cost = page_count * cost_per_page
    job = {
        "token": token,
        "file_path": file_path,
        "user": username,
        "pages": page_count,
        "cost": total_cost,
        "status": "Pending",
        "submitted_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    print_queue.put(job)
    print(f"🕒 Added to queue: {job}")
    return token

# -------------------
# Process queue in background
# -------------------
def process_queue():
    while True:
        if not print_queue.empty():
            job = print_queue.get()
            print(f"🖨️ Printing job token: {job['token']} from user: {job['user']}")
            result = print_file(job["file_path"])

            # Update job details
            job["status"] = "Success" if result["success"] else "Failed"
            job["message"] = result["message"]
            job["printed_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            # Add to completed and payment logs
            completed_jobs.append(job)
            user_payments.append({
                "token": job["token"],
                "user": job["user"],
                "cost": job["cost"],
                "status": job["status"],
                "printed_at": job["printed_at"]
            })

            # Persist data for vendor dashboard
            save_data()
            print(f"✅ {result['message']}")
        else:
            time.sleep(1)

# -------------------
# Start background thread
# -------------------
threading.Thread(target=process_queue, daemon=True).start()

# -------------------
# Optional: manual test
# -------------------
if __name__ == "__main__":
    test_file = r"C:\Users\Pratham\Downloads\G582Q71ApplicationForm.pdf"
    test_user = "Pratham"
    token = add_to_queue(test_file, test_user, page_count=2)
    print(f"Test job added with token: {token}")
