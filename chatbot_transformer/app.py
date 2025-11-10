from flask import Flask, render_template, request, jsonify
import json, random, re
from transformers import pipeline, AutoModelForCausalLM, AutoTokenizer
import torch

app = Flask(__name__)

# Optional: enable CORS if you call from a web page (Prestashop)
from flask_cors import CORS
CORS(app)

# Load intents
with open('intents.json', encoding='utf-8') as f:
    INTENTS = json.load(f)

# -----------------------------
# Helper functions
# -----------------------------

def clean_text(s):
    s = s.lower().strip()
    s = re.sub(r'[^a-záäčďéíľňóôöřšťúýž0-9\s]', ' ', s)
    return s

def jaccard_score(a, b):
    sa = set(clean_text(a).split())
    sb = set(clean_text(b).split())
    if not sa and not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)

def find_intent(msg, threshold=0.25):
    best = None
    best_score = 0.0
    for intent in INTENTS['intents']:
        for pattern in intent.get('patterns', []):
            score = jaccard_score(msg, pattern)
            if score > best_score:
                best_score = score
                best = intent
    if best_score >= threshold:
        return best
    # fallback intent
    for intent in INTENTS['intents']:
        if intent.get('tag') == 'fallback':
            return intent
    return None

# -----------------------------
# Lazy init of text generator
# -----------------------------

GENERATOR = None
def get_generator():
    global GENERATOR
    if GENERATOR is None:
        try:
            tokenizer = AutoTokenizer.from_pretrained('distilgpt2')
            model = AutoModelForCausalLM.from_pretrained('distilgpt2')
            GENERATOR = pipeline(
                'text-generation',
                model=model,
                tokenizer=tokenizer,
                device=0 if torch.cuda.is_available() else -1
            )
        except Exception as e:
            print("Model download/initialization failed:", e)
            GENERATOR = None
    return GENERATOR

# -----------------------------
# Routes
# -----------------------------

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/formular', methods=['POST'])
def formular():
    typ = request.form.get('typ_budovy', 'typ neznámy')
    miestnosti = request.form.get('pocet_miestnosti', 'neznámy počet')
    rozloha = request.form.get('rozloha_m2', 'neznáma')
    napajanie = request.form.get('napajanie', 'neuvedené')
    poz = request.form.get('specificke_poz', '')

    msg = (f"Navrhni orientačný návrh elektroinštalácie pre typ budovy: {typ}, "
           f"počet miestností: {miestnosti}, rozloha: {rozloha} m², "
           f"napájanie: {napajanie}, špecifické požiadavky: {poz}.")
