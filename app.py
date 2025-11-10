from flask import Flask, request, jsonify
from flask_cors import CORS
from transformers import pipeline, AutoTokenizer, AutoModelForCausalLM
from oauth2client.service_account import ServiceAccountCredentials
import gspread, smtplib, ssl, re, torch
from datetime import datetime

# --- Flask setup ---
app = Flask(__name__)
CORS(app)

# --- Google Sheets setup ---
SCOPE = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
CREDS = ServiceAccountCredentials.from_json_keyfile_name("credentials.json", SCOPE)
gc = gspread.authorize(CREDS)
sheet = gc.open("Chatbot-odpovede").sheet1  # názov tvojej tabuľky

# --- Email setup ---
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 465
SENDER_EMAIL = "tvojemail@gmail.com"
SENDER_PASS = "tvoje_heslo_aplikacie"  # heslo pre aplikácie v Google účte

# --- AI model setup ---
GENERATOR = None
def get_generator():
    global GENERATOR
    if GENERATOR is None:
        tokenizer = AutoTokenizer.from_pretrained("distilgpt2")
        model = AutoModelForCausalLM.from_pretrained("distilgpt2")
        GENERATOR = pipeline("text-generation", model=model, tokenizer=tokenizer,
                             device=0 if torch.cuda.is_available() else -1)
    return GENERATOR

# --- Pomocná funkcia ---
def clean_text(s):
    s = s.lower().strip()
    s = re.sub(r'[^a-záäčďéíľňóôöřšťúýž0-9\s]', ' ', s)
    return s

# --- Odoslanie emailu ---
def send_email(recipient, subject, message):
    context = ssl.create_default_context()
    with smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT, context=context) as server:
        server.login(SENDER_EMAIL, SENDER_PASS)
        msg = f"Subject: {subject}\n\n{message}"
        server.sendmail(SENDER_EMAIL, recipient, msg)

# --- API endpoint ---
@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json()
    message = data.get("message", "")
    email = data.get("email", "")
    zdroj = data.get("zdroj", "Web")

    if not message:
        return jsonify({"response": "Prosím, zadajte otázku."})

    gen = get_generator()
    prompt = f"Používateľ: {message}\nAI návrh elektroinštalácie:"
    out = gen(prompt, max_length=150, do_sample=True, top_k=50, temperature=0.8)
    answer = out[0]["generated_text"][len(prompt):].strip().split("\n")[0]

    # 🔹 Záznam do Google Sheets
    datum = datetime.now().strftime("%d.%m.%Y %H:%M")
    sheet.append_row([datum, zdroj, email, message, answer])

    # 🔹 Odoslanie emailu
    if email:
        subject = "Váš AI návrh elektroinštalácie"
        body = f"""Dobrý deň,

na základe vašej otázky:
{message}

náš AI návrh:
{answer}

S pozdravom,
Tím BETRIMAX
"""
        send_email(email, subject, body)

    # 🔹 Odpoveď pre frontend
    return jsonify({"response": answer})

@app.route("/", methods=["GET"])
def home():
    return "Chatbot je pripravený. Použi endpoint /chat na komunikáciu."

if __name__ == "__main__":
    app.run(debug=True)
