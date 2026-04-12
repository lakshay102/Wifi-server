# WiFi File Share

Share files between your **laptop** and **phone** on the **same Wi‑Fi** network—no cables, no cloud, no extra apps. Everything runs in the browser, backed by a small **Python 3** server.

---

## What you can do

| You want… | Where | What happens |
|------------|--------|----------------|
| Phone → laptop | **Phone:** `upload.html` | Files go into the **`uploads/`** folder on the laptop. |
| Laptop → phone | **Laptop:** `laptop.html` → **Phone:** shared list | You stage files on the laptop; the phone downloads them from **`downloads/`**. |

Uploads show **per-file and overall** progress. The terminal prints **URLs** and, when possible, a **compact QR code** so your phone can open the upload page quickly.

---

## Quick start (3 steps)

### 1. Install Python 3

Install from [python.org](https://www.python.org/downloads/) and enable **“Add Python to PATH”** on Windows.

Check:

```bash
python --version
```

Clone or download this repository, then `cd` into the project folder (the directory that contains `server.py`).

### 2. Install the QR helper (recommended)

The server prints a **QR code** in the terminal for the phone upload link. That needs **segno**:

```bash
pip install -r requirements.txt
```

If `pip` reports permission errors on Windows, use:

```bash
pip install --user -r requirements.txt
```

The server still runs without segno; you will only see a short note instead of a QR.

### 3. Start the server

From this project folder:

```bash
python server.py
```

You will see:

- A **laptop** URL (open in Chrome or Edge **on the laptop**).
- A **phone** URL on your LAN (and a **QR code** when your Wi‑Fi IP is detected).
- `Serving on port 8080` when the server is ready.

**Stop the server:** `Ctrl+C` in the terminal.

---

## How to use it (step by step)

### A. On the laptop

1. Run `python server.py`.
2. **Stage files for your phone**  
   Open **`http://127.0.0.1:8080/laptop.html`** in a browser on the laptop.  
   Choose files and upload. They are stored in **`downloads/`** (created automatically; ignored by git).
3. **Receive files from your phone**  
   Files the phone sends appear in **`uploads/`**.

### B. On the phone (same Wi‑Fi)

1. **Send files to the laptop**  
   - Scan the **QR code** from the laptop terminal, **or**  
   - Open the **phone URL** printed there (looks like `http://192.168.x.x:8080/upload.html`).  
   Use **upload.html** to pick files and start the upload.
2. **Download what you staged on the laptop**  
   On **upload.html**, use **“Download from laptop”**, or open **`http://<same-ip>:8080/share.html`**.  
   Refresh the list if needed, then tap **Download** for each file.

If the terminal could not detect your LAN IP, run **`ipconfig`** on the laptop, find your Wi‑Fi **IPv4 Address**, and replace `<same-ip>` with that value.

---

## Flow at a glance

```mermaid
flowchart LR
  subgraph phone [Phone browser]
    U[upload.html]
    S[share.html]
  end
  subgraph laptop [Laptop browser]
    L[laptop.html]
  end
  subgraph dirs [On disk]
    UP[uploads/]
    DL[downloads/]
  end
  U -->|POST| UP
  L -->|POST| DL
  S -->|GET list + files| DL
```

---

## Project layout

```text
Wifi-server/
├── server.py                 # Entry point: starts TCP server
├── wifi_share_handler.py     # HTTP routes and file streaming
├── wifi_share_support.py     # Config, paths, LAN IP, startup banner + QR
├── requirements.txt          # segno (QR in terminal)
├── upload.html               # Phone: send files to laptop
├── laptop.html               # Laptop: stage files for phone
├── share.html                # Phone: list + download staged files
├── uploads/                  # Phone → laptop (auto-created, gitignored)
├── downloads/                # Laptop → phone staging (auto-created, gitignored)
└── README.md
```

---

## Tech stack

- **Python 3** — `http.server` / `socketserver` (stdlib)
- **HTML + JavaScript** — upload progress and simple UI
- **segno** — optional dependency for terminal QR codes
- **Same LAN** — laptop and phone must be on the same Wi‑Fi (typical home/office setup)

---

## Tips

- **“Stuck” server or Ctrl+C does nothing:** Older setups used a **single-thread** socket server, so one **slow or half-finished** upload/download could block **every other** connection until it finished—and on Windows, **Ctrl+C** might not interrupt a long **blocking read** on that connection. The server now uses a **threaded** socket server so other links still work; if one tab hangs, try another or close the bad tab. If the window still ignores Ctrl+C, close the console window to stop Python.
- **Firewall:** Windows may ask to allow Python on **private** networks the first time—allow it so the phone can connect.
- **QR / Google Lens:** If the scanner shows the URL as text, **tap it** to open. Many phones open **`http://`** links in one step from the **Camera** app more smoothly than from some scanner apps.
- **Port:** Default is **8080** (`wifi_share_support.py`). Change `PORT` there if something else already uses that port.
