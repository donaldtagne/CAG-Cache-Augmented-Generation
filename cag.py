# Simple Cache Augmented Generation (CAG) Example
# Dieses Skript zeigt, wie man einen Frage-Antwort-Cache mit OpenAI-Modell kombiniert.
# Antworten werden im Cache gespeichert und beim nächsten Mal sofort zurückgegeben.
# Der Cache bleibt durch Speicherung in einer Datei auch nach Programmende erhalten.

import os
import openai
import json
import time
from dotenv import load_dotenv

# Lade Umgebungsvariablen aus .env Datei
load_dotenv()

# OpenAI API-Key wird aus der .env Datei geladen
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Initialisiere OpenAI-Client (ab openai>=1.0.0)
client = openai.OpenAI(api_key=OPENAI_API_KEY)

# Name der Datei, in der der Cache gespeichert wird
CACHE_FILE = 'cache.json'

def normalize(question):
    """
    Normalisiert die Frage: entfernt führende/folgende Leerzeichen und wandelt alles in Kleinbuchstaben um.
    Dadurch werden ähnliche Fragen gleich behandelt.
    """
    return question.strip().lower()

def load_cache():
    """
    Lädt den Cache aus der Datei CACHE_FILE, falls vorhanden.
    Falls nicht, wird ein Standard-Cache mit Beispiel-Fragen angelegt.
    """
    try:
        with open(CACHE_FILE, 'r', encoding='utf-8') as f:
            cache = json.load(f)
            print(f"[INFO] Cache aus {CACHE_FILE} geladen. {len(cache)} Einträge.")
            return cache
    except FileNotFoundError:
        print(f"[INFO] Kein Cache gefunden. Neuer Cache wird angelegt.")
        return {
            normalize("was ist die hauptstadt von deutschland?"): "Die Hauptstadt von Deutschland ist Berlin.",
            normalize("was ist die hauptstadt von frankreich?"): "Die Hauptstadt von Frankreich ist Paris.",
            normalize("wer ist bundeskanzler von deutschland?"): "Der Bundeskanzler von Deutschland ist Olaf Scholz (Stand 2024).",
            normalize("wer schrieb harry potter?"): "J.K. Rowling schrieb Harry Potter.",
            normalize("was ist 2+2?"): "2+2 ist 4."
        }

def save_cache(cache):
    """
    Speichert den aktuellen Cache in die Datei CACHE_FILE als JSON.
    Wird beim Programmende automatisch aufgerufen.
    """
    with open(CACHE_FILE, 'w', encoding='utf-8') as f:
        json.dump(cache, f, ensure_ascii=False, indent=2)
        print(f"[INFO] Cache in {CACHE_FILE} gespeichert.")

def ask_openai(question):
    """
    Fragt das OpenAI-Modell (gpt-3.5-turbo) nach einer Antwort auf die Frage.
    Gibt die Antwort als String zurück. Fehler werden abgefangen.
    """
    if not OPENAI_API_KEY:
        return "[FEHLER] Kein OpenAI API-Key gefunden! Bitte trage deinen API-Key in die .env Datei ein (OPENAI_API_KEY=dein_api_key)."
    print("[OPENAI MODELL WIRD AUFGERUFEN]")
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": question}]
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"[FEHLER] Modell konnte nicht antworten: {e}"

def cag_qa(question, cache):
    """
    Hauptfunktion für die Frage-Antwort-Logik:
    - Prüft, ob die Frage (normalisiert) im Cache ist.
    - Wenn ja: Antwort sofort aus dem Cache (mit Zeitmessung).
    - Wenn nein: Antwort vom Modell holen, im Cache speichern (mit Zeitmessung).
    Gibt die Antwort zurück.
    """
    norm_q = normalize(question)
    if norm_q in cache:
        start = time.time()
        answer = cache[norm_q]
        duration = time.time() - start
        print(f"[CACHE HIT] Antwort kommt aus dem Cache! Dauer: {duration:.6f} Sekunden")
        return answer
    else:
        start = time.time()
        print("[CACHE MISS]")
        answer = ask_openai(question)
        duration = time.time() - start
        cache[norm_q] = answer
        print(f"[MODEL] Antwort vom Modell generiert! Dauer: {duration:.6f} Sekunden")
        return answer

if __name__ == "__main__":
    # Lade Cache beim Start
    cache = load_cache()
    try:
        while True:
            # Frage vom Nutzer einlesen
            q = input("Ask a question (or type 'exit' to quit): ")
            if q.lower() == 'exit':
                break
            # Antwort holen (Cache oder Modell)
            a = cag_qa(q, cache)
            print("Answer:", a)
    finally:
        # Cache beim Beenden speichern
        save_cache(cache) 