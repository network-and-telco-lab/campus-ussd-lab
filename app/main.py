from fastapi import FastAPI, Form, Request
from fastapi.responses import PlainTextResponse, HTMLResponse
from .db import init_db
from .menus import menu

app = FastAPI(title="Campus USSD Lab")
init_db()

@app.get("/health")
def health(): return {"status": "ok", "service": "campus-ussd-lab"}

@app.get("/demo", response_class=HTMLResponse)
def demo():
    return """<!doctype html><meta charset='utf-8'><title>Campus USSD Lab — démo locale</title>
    <style>body{font:20px system-ui;max-width:700px;margin:3rem auto;padding:1rem}button{font-size:1.1rem;margin:.2rem;padding:.5rem}pre{white-space:pre-wrap;background:#f3f4f6;padding:1rem;border-radius:8px}</style>
    <h1>Démo locale — endpoint USSD réel</h1><p>Simulateur local, distinct du sandbox officiel.</p><pre id='out'>Chargement…</pre>
    <div id='buttons'></div><script>
    const sid='browser-demo-'+Date.now(), phone='+237690000099'; let text='';
    async function call(){const b=new URLSearchParams({sessionId:sid,serviceCode:'*000#',phoneNumber:phone,text}); const r=await fetch('/ussd',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:b}); const s=await r.text(); out.textContent=s; buttons.innerHTML=s.startsWith('END')?'':[...s.matchAll(/(^|\\n)(\\d)\\. /g)].map(m=>`<button onclick="go('${m[2]}')">${m[2]}</button>`).join('')}
    function go(v){text=text?text+'*'+v:v;call()} call();
    </script>"""

@app.post("/ussd", response_class=PlainTextResponse)
async def ussd(request: Request, sessionId: str = Form(...), serviceCode: str = Form(...), phoneNumber: str = Form(...), text: str = Form("")):
    if not sessionId.strip() or not serviceCode.strip() or not phoneNumber.strip(): return PlainTextResponse("END Requête invalide", status_code=400)
    try: return PlainTextResponse(menu(text, sessionId, serviceCode, phoneNumber), media_type="text/plain; charset=utf-8")
    except Exception: return PlainTextResponse("END Service momentanément indisponible", status_code=200)

