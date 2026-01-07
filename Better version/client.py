# client.py
import time
import requests
import pyperclip
import sys

# ================================
# ⚙️ CONFIG: PASTE YOUR IP HERE
SERVER_URL = "http://192.168.X.X:5000"  # <--- CHANGE THIS
# ================================

def sync():
    print(f"Client watching: {SERVER_URL}")
    last_local = pyperclip.paste()
    last_ts = 0

    while True:
        try:
            # 1. READ LOCAL (PC)
            current_local = pyperclip.paste()
            if current_local != last_local:
                # We copied something on PC -> Send to Phone
                requests.post(f"{SERVER_URL}/update_clip", json={"content": current_local})
                last_local = current_local
                print("📤 Uploaded new text")

            # 2. READ REMOTE (Server/Phone)
            res = requests.get(f"{SERVER_URL}/get_clip", timeout=1)
            if res.ok:
                data = res.json()
                server_content = data['content']
                server_ts = data['timestamp']

                # If server has newer text, update PC clipboard
                if server_ts > last_ts and server_content != current_local:
                    pyperclip.copy(server_content)
                    last_local = server_content 
                    last_ts = server_ts
                    print("📥 Downloaded new text")

        except Exception as e:
            # If server is down, just wait and try again
            pass
        
        time.sleep(1.0)

if __name__ == "__main__":
    sync()