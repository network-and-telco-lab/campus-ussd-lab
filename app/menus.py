from datetime import datetime, timezone, timedelta
import sqlite3
from .db import connect, now, phone_hash
from .config import settings

HOME = "Campus USSD Lab\n1. Horaires\n2. Annonces\n3. Atelier\n4. Demande scolarité\n5. Suivre une demande\n0. Quitter"
ANNOUNCES = ["Bibliothèque: horaires étendus vendredi.", "Atelier réseau: salle B12, places limitées.", "Maintenance Wi-Fi samedi matin."]
CATEGORIES = {"1": "Certificat", "2": "Emploi du temps", "3": "Autre demande"}

def menu(text: str, session_id: str, service_code: str, phone: str):
    clean = (text or "").strip(); ph = phone_hash(phone)
    with connect() as con:
        con.execute("BEGIN IMMEDIATE")
        row = con.execute("SELECT * FROM sessions WHERE session_id=?", (session_id,)).fetchone()
        if row and datetime.fromisoformat(row["updated_at"]) < datetime.now(timezone.utc) - timedelta(seconds=settings.session_ttl_seconds):
            con.execute("DELETE FROM sessions WHERE session_id=?", (session_id,)); row = None
        if row and row["last_text"] == clean and row["last_response"]:
            con.execute("COMMIT"); return row["last_response"]
        if not row: con.execute("INSERT INTO sessions VALUES (?,?,?,?,?,?)", (session_id, ph, service_code, None, None, now()))
        else: con.execute("UPDATE sessions SET phone_hash=?, service_code=?, updated_at=? WHERE session_id=?", (ph, service_code, now(), session_id))
        parts = [] if not clean else clean.split("*")
        response = _render(parts, con, ph)
        con.execute("UPDATE sessions SET last_text=?, last_response=?, updated_at=? WHERE session_id=?", (clean, response, now(), session_id))
        con.execute("COMMIT"); return response

def _render(p, con, ph):
    if not p: return "CON " + HOME
    if p[-1] == "00": return "CON " + HOME
    if p == ["0"]: return "END Merci. À bientôt."
    if p[-1] == "0":
        p = p[:-2]
        if not p: return "CON " + HOME
    if p == ["1"]: return "CON Filière\n1. Réseaux\n2. Systèmes\n0. Retour"
    if p[:1] == ["1"] and len(p) == 2 and p[1] in ("1", "2"): return "CON Niveau\n1. L1\n2. L2\n0. Retour"
    if len(p) >= 2 and p[0] == "1" and p[1] in ("1", "2") and len(p) == 3 and p[2] in ("1", "2"): return "CON Journée\n1. Lundi\n2. Mardi\n0. Retour"
    if len(p) >= 2 and p[0] == "1" and p[1] in ("1", "2") and len(p) == 4 and p[3] in ("1", "2"):
        label = "Réseaux" if p[1] == "1" else "Systèmes"
        return "END Horaire fictif\n" + label + " | Lun 08h: IP\nMar 10h: Linux"
    if p == ["2"]: return "CON Annonces 1/2\n1. " + ANNOUNCES[0] + "\n2. Suivant\n0. Retour"
    if p == ["2", "2"]: return "CON Annonces 2/2\n1. " + ANNOUNCES[1] + "\n2. Suivant\n0. Retour"
    if p == ["2", "2", "2"]: return "END Annonce\n" + ANNOUNCES[2]
    if p == ["3"]: return "CON Ateliers\n1. Réseaux sans stress\n2. Linux en pratique\n0. Retour"
    if p[:1] == ["3"] and len(p) == 2 and p[1] in ("1", "2"):
        w = con.execute("SELECT * FROM workshops WHERE id=?", (p[1],)).fetchone(); count = con.execute("SELECT COUNT(*) FROM registrations WHERE workshop_id=?", (p[1],)).fetchone()[0]
        return "CON " + w["name"] + "\n" + w["starts_at"] + f"\nPlaces: {max(w['capacity']-count,0)}\n1. Confirmer\n0. Retour"
    if p[:1] == ["3"] and len(p) == 3 and p[2] == "1" and p[1] in ("1", "2"):
        w = con.execute("SELECT * FROM workshops WHERE id=?", (p[1],)).fetchone(); count = con.execute("SELECT COUNT(*) FROM registrations WHERE workshop_id=?", (p[1],)).fetchone()[0]
        if count >= w["capacity"]: return "CON Atelier complet\n0. Retour"
        existing = con.execute("SELECT reference FROM registrations WHERE workshop_id=? AND phone_hash=?", (p[1], ph)).fetchone()
        if existing: return "END Déjà inscrit\nRéf: " + existing[0]
        ref = f"AT-{w['id']}-{abs(hash(ph)) % 10000:04d}"; con.execute("INSERT INTO registrations(workshop_id, phone_hash, reference) VALUES (?,?,?)", (w["id"], ph, ref))
        return "END Inscription confirmée\nRéf: " + ref
    if p == ["4"]: return "CON Catégorie\n1. Certificat\n2. Emploi du temps\n3. Autre\n0. Retour"
    if p[:1] == ["4"] and len(p) == 2 and p[1] in CATEGORIES: return "CON Créer une demande: " + CATEGORIES[p[1]] + "\n1. Confirmer\n0. Retour"
    if p[:1] == ["4"] and len(p) == 3 and p[2] == "1" and p[1] in CATEGORIES:
        ref = f"SC-{datetime.now(timezone.utc).strftime('%m%d%H%M%S')}-{abs(hash(ph)) % 100:02d}"
        try: con.execute("INSERT INTO requests(category, phone_hash, reference, created_at) VALUES (?,?,?,?)", (CATEGORIES[p[1]], ph, ref, now()))
        except sqlite3.IntegrityError: pass
        return "END Demande créée\nRéf: " + ref
    if p == ["5"]: return "CON Saisissez la référence\nEx: SC-...\n0. Retour"
    if p[:1] == ["5"] and len(p) == 2:
        r = con.execute("SELECT status FROM requests WHERE reference=? AND phone_hash=?", (p[1], ph)).fetchone(); return "END Statut: " + r[0] if r else "END Référence introuvable"
    # Africa's Talking cumule les saisies. Après un choix invalide à la racine,
    # permettre à un choix principal suivant de reprendre le parcours sans
    # imposer une nouvelle session (ex. 99 puis 1 -> horaires).
    if len(p) > 1 and p[0] not in ("1", "2", "3", "4", "5", "0", "00") and p[-1] in ("1", "2", "3", "4", "5", "0", "00"):
        return _render([p[-1]], con, ph)
    return "CON Choix invalide.\n" + HOME

