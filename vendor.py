# vendor_dashboard.py
import streamlit as st
import json
import os
from streamlit_autorefresh import st_autorefresh

st.set_page_config(page_title="Vendor Dashboard", page_icon="🛠️", layout="wide")
st.title("🛠️ Vendor Printer Dashboard (Real-Time)")

# Auto-refresh every 3 seconds
st_autorefresh(interval=3000, limit=None, key="vendor_refresh")

DATA_FILE = "print_jobs.json"

# -------------------
# Helper: Load Data
# -------------------
def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r") as f:
                data = json.load(f)
            completed_jobs = data.get("completed_jobs", [])
            user_payments = data.get("user_payments", [])
            return completed_jobs, user_payments
        except json.JSONDecodeError:
            st.error("⚠️ Data file corrupted or unreadable.")
            return [], []
    else:
        st.info("ℹ️ No data file found yet. Waiting for backend to generate it...")
        return [], []

# -------------------
# Load live data
# -------------------
completed_jobs, user_payments = load_data()

# -------------------
# Pending Queue Summary (derived)
# -------------------
st.subheader("📄 Pending Queue (Waiting to be Printed)")
pending_jobs = [job for job in completed_jobs if job.get("status") == "Pending"]
if pending_jobs:
    for idx, job in enumerate(pending_jobs):
        st.write(
            f"{idx+1}. User: {job['user']} | Token: {job['token']} | File: {os.path.basename(job['file_path'])} | "
            f"Pages: {job.get('pages',1)} | Cost: ₹{job.get('cost',2)} | Submitted: {job.get('submitted_at')}"
        )
else:
    st.write("✅ No pending jobs — printer queue is clear.")

# -------------------
# Completed Jobs
# -------------------
st.subheader("✅ Completed Print Jobs")

if completed_jobs:
    completed_only = [j for j in completed_jobs if j.get("status") in ["Success", "Failed"]]
    total_earnings = sum(job.get("cost", 0) for job in completed_only if job.get("status") == "Success")

    if completed_only:
        for job in completed_only[::-1]:  # latest first
            st.write(
                f"User: {job['user']} | Token: {job['token']} | File: {os.path.basename(job['file_path'])} | "
                f"Pages: {job.get('pages',1)} | Cost: ₹{job.get('cost',2)} | Status: {job.get('status')} | "
                f"Printed: {job.get('printed_at', '-')}"
            )

        st.markdown(f"### 💰 **Total Earnings: ₹{total_earnings}**")
    else:
        st.write("No jobs have finished printing yet.")
else:
    st.write("No job records available.")

# -------------------
# User Payments Summary
# -------------------
st.subheader("💳 User Payment Summary")

if user_payments:
    total = sum(payment.get("cost", 0) for payment in user_payments)
    for payment in user_payments[::-1]:
        st.write(f"User: {payment['user']} | Token: {payment['token']} | Cost: ₹{payment['cost']} | Status: {payment.get('status', 'Unknown')}")
    st.markdown(f"### 💵 **Total Payment Received: ₹{total}**")
else:
    st.write("No payments recorded yet.")
