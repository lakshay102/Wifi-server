# WiFi File Share (Laptop ↔ Android Browser)

A simple, lightweight file-sharing tool that lets you **transfer files between a Windows laptop and an Android phone** over the **same Wi-Fi network**, using nothing but a browser and a tiny Python HTTP server.

No cables.  
No cloud.  
No third-party apps.

---

## ✨ Features

- 📤 Upload files from Android → Laptop
- 📥 Download files from Laptop → Android
- 📦 **Multiple file uploads (sequential)**
- 📊 **Real-time upload progress**
  - Per-file progress
  - Overall progress
- ⚡ Handles large files efficiently
- 🧠 Beginner-friendly, readable code
- 🔌 Zero external dependencies

---

## 🛠 Tech Stack

- **Python 3** (built-in `http.server`)
- **HTML + JavaScript**
- **Android browser** (Chrome / Firefox recommended)
- **Local Wi-Fi network**

---

## 📂 Project Structure
    wifi-file-share/
    │
    ├── server.py # Python HTTP server
    ├── upload.html # Browser UI for uploading files
    ├── uploads/ # Uploaded files are saved here (auto-created)
    └── README.md

    
---

## 🚀 Setup & Run (Windows Laptop)

### 1️⃣ Install Python

Download and install Python from:  
https://www.python.org

✔ Make sure to check **“Add Python to PATH”** during installation.

Verify installation:
python --version

### 2️⃣ Clone or Download This Repository
git clone https://github.com/your-username/wifi-file-share.git
cd wifi-file-share


Or just download the ZIP and extract it.

### 3️⃣ Start the Server

From the project folder:

python server.py


You should see:

Serving on port 8080

### 4️⃣ Find Your Laptop’s IP Address

Open Command Prompt:

ipconfig


Look for something like:

IPv4 Address . . . : 192.168.1.5