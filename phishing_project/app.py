from flask import Flask, render_template, request, jsonify
from urllib.parse import urlparse
import hashlib
from datetime import datetime
import random
import difflib

app = Flask(__name__)
app.secret_key = "iiuc-cyber-lab-secret"

# --- IN-MEMORY DATABASE ---
LOGS = []

# --- WORDLIST FOR CRACKING ---
WORDLIST = ["123456", "password", "admin", "iloveyou", "demo123", "secret", "chittagong", "bangladesh", "iiuc123", "student"]

# --- REAL SITES FOR TYPOSQUATTING ---
REAL_SITES = ["facebook.com", "youtube.com", "google.com", "bracbank.com", "bkash.com", "iiuc.ac.bd"]

# --- HELPER FUNCTIONS ---
def sha256(p):
    return hashlib.sha256(p.encode()).hexdigest()

def generate_fake_data():
    """Generates fake Chittagong-based user data"""
    areas = ["Chawkbazar, Chittagong", "GEC Circle, Chittagong", "Agrabad, Chittagong", "Bahaddarhat, Chittagong", "IIUC Campus, Kumira"]
    providers = ["017", "018", "019", "016", "015"]
    return {
        "ip": f"192.168.1.{random.randint(2, 254)}",
        "location": random.choice(areas),
        "mobile": f"{random.choice(providers)}-{random.randint(10000000, 99999999)}"
    }

def check_typosquatting(url):
    domain = urlparse(url).netloc or urlparse(url).path
    domain = domain.replace("http://", "").replace("https://", "").split('/')[0].lower()
    
    if domain in REAL_SITES:
        return "SAFE (Verified Real Site)", 0, ["Official Domain"]

    for real in REAL_SITES:
        ratio = difflib.SequenceMatcher(None, domain, real).ratio()
        if ratio > 0.70:
            return "PHISHING DETECTED", 95, [f"Typosquatting! Looks like {real}", "Fake Domain"]
            
    return "UNKNOWN", 10, ["Unverified site"]

# --- ROUTES ---

@app.route("/", methods=["GET", "POST"])
def login():
    captured = None
    if request.method == "POST":
        u = request.form.get("username", "")
        p = request.form.get("password", "")
        
        fake_info = generate_fake_data()
        
        captured = {
            "id": len(LOGS),
            "time": datetime.now().strftime("%H:%M:%S"),
            "user": u,
            "password": p, 
            "hash": sha256(p),
            "ip": fake_info["ip"],
            "location": fake_info["location"],
            "mobile": fake_info["mobile"]
        }
        LOGS.insert(0, captured)
        
    return render_template("index.html", captured=captured)

@app.route("/verify", methods=["GET", "POST"])
def verify():
    result = None
    if request.method == "POST":
        url = request.form.get("url", "")
        sensitivity = request.form.get("sensitivity", "medium")
        verdict, score, reasons = check_typosquatting(url)
        
        if verdict == "UNKNOWN":
            if "http:" in url: 
                score += 30
                reasons.append("Not HTTPS")
                verdict = "CAUTION"
            else:
                verdict = "SAFE"
                
        if sensitivity == "high" and score > 0:
            verdict = "BLOCKED (High Security Mode)"

        result = {"url": url, "verdict": verdict, "score": score, "reasons": reasons, "mode": sensitivity}

    return render_template("verify.html", result=result)

@app.route("/admin-login", methods=["GET", "POST"])
def admin_login():
    msg = ""
    if request.method == "POST":
        u = request.form.get("username", "")
        p = request.form.get("password", "")
        if u == "admin" and p == "admin123":
            return render_template("admin.html", logs=LOGS)
        msg = "Wrong credentials"
    return render_template("admin_login.html", msg=msg)

@app.route("/admin")
def admin():
    return render_template("admin.html", logs=LOGS)

# --- A****K TOOLS ---

@app.route("/crack/<hash_val>")
def crack(hash_val):
    for word in WORDLIST:
        if sha256(word) == hash_val:
            return jsonify({"status": "success", "text": word})
    return jsonify({"status": "fail", "text": "Not in dictionary"})

@app.route("/otp-tool", methods=["GET", "POST"])
def otp_tool():
    results = None
    target_phone = ""
    if request.method == "POST":
        target_phone = request.form.get("phone", "")
        # Simulation: Banks found
        results = [
            {"bank": "Islami Bank (CellFin)", "status": "Vulnerable"},
            {"bank": "Bkash", "status": "Active"},
            {"bank": "Nagad", "status": "Active"}
        ]
    return render_template("otp_sim.html", results=results, target_phone=target_phone)

@app.route("/send-otp-action/<bank>")
def send_otp_action(bank):
    return f"Simulated: Malicious OTP sent to {bank} account! [LOGGED]"

@app.route("/osint/<user>")
def osint(user):
    return render_template("osint_report.html", user=user)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
