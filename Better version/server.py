# server.py (Auto-Sync Version)
from flask import Flask, request, jsonify, render_template_string
import time
import socket

app = Flask(__name__)

# --- AUTO-CONFIGURATION ---
try:
    hostname = socket.gethostname()
    LOCAL_IP = socket.gethostbyname(hostname)
except:
    LOCAL_IP = "127.0.0.1"
# --------------------------

# Database
clipboard_store = {
    "content": "",
    "timestamp": 0
}

# ⚡ THE "LIVE SYNC" INTERFACE
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>Live Clip</title>
    <style>
        :root { --bg: #121212; --text: #e0e0e0; --accent: #BB86FC; --surface: #1e1e1e; }
        body { margin: 0; background: var(--bg); color: var(--text); font-family: sans-serif; display: flex; flex-direction: column; height: 100vh; }
        
        /* status bar */
        .status-bar { padding: 10px 20px; font-size: 12px; color: #888; display: flex; justify-content: space-between; background: #000; }
        .dot { height: 8px; width: 8px; background-color: #555; border-radius: 50%; display: inline-block; margin-right: 5px; }
        .dot.active { background-color: #00ff00; box-shadow: 0 0 5px #00ff00; }
        
        /* editor */
        .editor { flex: 1; display: flex; flex-direction: column; padding: 10px; }
        textarea { 
            flex: 1; background: var(--surface); color: var(--text); border: none; 
            padding: 15px; font-size: 18px; border-radius: 8px; resize: none; outline: none; 
        }

        /* copy button (mobile helper) */
        .copy-btn {
            background: var(--accent); color: #000; font-weight: bold; border: none;
            padding: 15px; margin: 10px; border-radius: 8px; font-size: 16px; cursor: pointer;
        }
        .copy-btn:active { opacity: 0.8; }
    </style>
</head>
<body>
    <div class="status-bar">
        <div><span id="dot" class="dot"></span> <span id="status">Connecting...</span></div>
        <div>LIVE SYNC</div>
    </div>

    <div class="editor">
        <textarea id="box" placeholder="Paste here to send to PC..."></textarea>
    </div>
    
    <button class="copy-btn" onclick="copyToSystem()">Tap to Copy</button>

    <script>
        const box = document.getElementById('box');
        const status = document.getElementById('status');
        const dot = document.getElementById('dot');
        
        let lastServerContent = "";
        let isTyping = false;

        // 1. AUTO-PUSH: Listen for typing/pasting
        box.addEventListener('input', () => {
            isTyping = true;
            status.innerText = "Typing...";
            
            // Wait 500ms after user stops typing to send (Debounce)
            clearTimeout(window.pushTimer);
            window.pushTimer = setTimeout(pushClip, 500);
        });

        async function pushClip() {
            dot.className = "dot active";
            status.innerText = "Syncing to PC...";
            try {
                await fetch('/update_clip', {
                    method: 'POST', 
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({content: box.value})
                });
                status.innerText = "Synced";
                lastServerContent = box.value; // Remember what we sent
            } catch(e) { status.innerText = "Connection Error"; }
            
            setTimeout(() => { dot.className = "dot"; isTyping = false; }, 500);
        }

        // 2. AUTO-PULL: Check server every 1 second
        setInterval(async () => {
            if (isTyping) return; // Don't interrupt if user is typing

            try {
                let res = await fetch('/get_clip');
                let data = await res.json();
                
                // Only update if the server has something NEW
                if (data.content !== lastServerContent && data.content !== box.value) {
                    box.value = data.content;
                    lastServerContent = data.content;
                    status.innerText = "Received from PC";
                    dot.className = "dot active";
                    setTimeout(() => dot.className = "dot", 500);
                }
            } catch(e) { console.log(e); }
        }, 1000);

        // Helper to copy to system clipboard
        function copyToSystem() {
            box.select();
            document.execCommand('copy');
            status.innerText = "Copied to Clipboard!";
        }
    </script>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(HTML_TEMPLATE)

@app.route('/get_clip')
def get_clip():
    return jsonify(clipboard_store)

@app.route('/update_clip', methods=['POST'])
def update_clip():
    data = request.json
    clipboard_store['content'] = data.get('content', '')
    clipboard_store['timestamp'] = time.time()
    return jsonify({"status": "success"})

if __name__ == '__main__':
    print("="*40)
    print(f"⚡ LIVE SERVER: http://{LOCAL_IP}:5000")
    print("="*40)
    app.run(host='0.0.0.0', port=5000)