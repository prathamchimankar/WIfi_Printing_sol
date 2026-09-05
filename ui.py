# printer_frontend.py
import streamlit as st
import tempfile
import os
from PyPDF2 import PdfReader
from main2 import add_to_queue, print_queue
from payment import process_payment  # import payment logic
import qrcode
from PIL import Image
import io

st.set_page_config(page_title="Wi-Fi Smart Printer", page_icon="🖨️", layout="centered")
st.title("🖨️ Smart Wi-Fi Printer Dashboard")
st.write("Upload a file, preview details, calculate cost, get a token, and print automatically.")

# --- User input ---
username = st.text_input("Enter your name:")
uploaded_file = st.file_uploader("📂 Upload your new  document (PDF preferred):", type=["pdf", "txt", "docx"])

if uploaded_file and username:
    temp_dir = tempfile.mkdtemp()
    temp_path = os.path.join(temp_dir, uploaded_file.name)
    with open(temp_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    st.success(f"✅ File saved at new {temp_path}")

    # --- Page counting (PDF only) ---
    num_pages = None
    if uploaded_file.name.lower().endswith(".pdf"):
        try:
            reader = PdfReader(temp_path)
            num_pages = len(reader.pages)
        except Exception:
            st.warning("Could not read pages from PDF file.")
    else:
        st.info("Only PDFs support page counting currently.")

    # --- Billing ---
    page_count = num_pages or 1
    cost_per_page = 2
    total_cost = page_count * cost_per_page

    st.subheader("🧾 Print Summary")
    st.write(f"**File:** {uploaded_file.name}")
    st.write(f"**Pages:** {page_count}")
    st.write(f"**Rate:** ₹{cost_per_page} per page")
    st.write(f"**Total Bill:** ₹{total_cost}")

    # --- Call payment logic ---
    payment_confirmed = process_payment(total_cost)

    # --- Add to queue after payment ---
    if payment_confirmed:
        token = add_to_queue(temp_path, username)
        st.success(f"🎫 Your print job token: {token}")
        st.info("Your job will be printed in the order of the queue automatically.")

        # --- Generate QR code for token ---
        qr_data = f"User:{username}|Token:{token}"  # Change this to a URL or other identifier if needed
        qr_img = qrcode.make(qr_data)

        # Convert QR to BytesIO for Streamlit
        buf = io.BytesIO()
        qr_img.save(buf, format="PNG")
        buf.seek(0)

        st.subheader("📱 Scan this QR Code for your job")
        st.image(buf, use_container_width=True)  # fixed deprecation warning

# --- Display current queue ---
st.subheader("📝 Current Print Queue (FCFS)")
if not print_queue.empty():
    for idx, job in enumerate(list(print_queue.queue)):
        st.write(f"{idx+1}. User: {job['user']} | Token: {job['token']} | File: {os.path.basename(job['file_path'])}")
else:
    st.write("Queue is empty. Upload a file to start printing.")
