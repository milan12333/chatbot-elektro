
# Lokálny Chatbot s Formulárom (Transformer fallback)

Tento projekt poskytuje jednoduchý **lokálny chatbot** s webovým formulárom. 
- Bot sa snaží najprv nájsť zodpovedajúci `intent` v `intents.json` (pravidlové porovnanie).
- Ak intent nie je nájdený, použije sa **transformer model** (distilgpt2) na vygenerovanie krátkej odpovede.

## Súbory
- `intents.json` - predpripravené intenti a odpovede (slovenčina)
- `app.py` - Flask aplikácia s endpointmi `/formular` a `/get`
- `templates/index.html` - jednoduché UI s formulárom
- `requirements.txt` - potrebné Python knižnice

## Inštalácia a spustenie
1. Vytvor virtuálne prostredie (odporúčané):
   ```bash
   python -m venv venv
   source venv/bin/activate   # Linux/macOS
   venv\\Scripts\\activate    # Windows (PowerShell)
   ```
2. Nainštaluj závislosti:
   ```bash
   pip install -r requirements.txt
   ```
   Poznámka: pri prvom spustení sa stiahne model `distilgpt2` (vyžaduje internet a nejaké voľné miesto na disku).
3. Spusti aplikáciu:
   ```bash
   python app.py
   ```
4. Otvor v prehliadači: `http://127.0.0.1:5000`

## Poznámky a tipy
- Ak chceš úplne offline prevádzku bez sťahovania veľkých modelov, zmeň fallback tak, aby vždy vracal jednoduché predpripravené odpovede alebo použil lokálnu pravidlovú logiku.
- Model `distilgpt2` je použitý ako malé riešenie fallback; pri prvom spustení sa stiahne do cache (~100-300 MB).
