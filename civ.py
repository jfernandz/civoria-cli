#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["playwright"]
# ///
"""Lee y maneja tu partida de Civoria a través de un Chromium normal con tu sesión.

  ./civ.py login           abre la ventana, espera a que inicies sesión tú y escribe yo.json
  ./civ.py open            abre la ventana sin esperar
  ./civ.py snap            guarda el estado completo de la partida en snapshots/
  ./civ.py estado          resumen corto: popularidad, agenda, encuesta, investidura, últimos eventos
  ./civ.py get RUTA...     pide rutas de la API con tu sesión, p. ej. /api/game
  ./civ.py ui              lista los botones visibles
  ./civ.py text            todo el texto de la pantalla (esperas, avisos, explicaciones)
  ./civ.py click TEXTO     pulsa el botón cuyo texto es (o empieza por) TEXTO
           [--en FILA]     entre botones repetidos, el de la fila que contiene FILA
  ./civ.py shot [FICHERO]  captura de pantalla
  ./civ.py sniff           graba lo que el juego recibe mientras juegas (Ctrl-C para parar)
  ./civ.py tg [TEXTO]      te manda TEXTO (o lo que llegue por stdin) a Telegram; ver README
"""
import argparse, json, os, subprocess, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright, Error

AQUI = Path(__file__).parent
SNAPS = AQUI / "snapshots"
PUERTO = 9222  # shortcut: puerto fijo, cámbialo si ya tienes otro Chromium en depuración
JUGAR = "https://civoria.es/jugar"
RUTAS_SNAP = ["/api/game", "/api/sync", "/api/nation", "/api/nation/me", "/api/elections",
              "/api/season", "/api/facts?town={town}", "/api/chat?unread=1"]
SEL = "button,[role=button],a"
ETIQUETA = "e => (e.innerText||e.getAttribute('aria-label')||e.title||'').trim().replace(/\\s+/g,' ')"
BOTONES = f"() => [...document.querySelectorAll('{SEL}')].map((e,i) => [i, e.checkVisibility() ? ({ETIQUETA})(e) : '']).filter(x => x[1])"
# Para cada botón repetido, su "fila": el mayor ancestro que no contiene a ninguno de los otros.
FILAS = f"""idxs => {{ const all = [...document.querySelectorAll('{SEL}')];
  return idxs.map(i => {{ let n = all[i]; const otros = idxs.filter(j => j !== i).map(j => all[j]);
    while (n.parentElement && !otros.some(o => n.parentElement.contains(o))) n = n.parentElement;
    return (n.innerText || '').trim().replace(/\\s+/g, ' '); }}); }}"""
FETCH = "async p => { const r = await fetch(p, {credentials: 'same-origin'}); return [r.status, await r.text()] }"


def conecta(p, lanzar):
    url = f"http://127.0.0.1:{PUERTO}"
    try:
        return p.chromium.connect_over_cdp(url)
    except Error:
        if not lanzar:
            sys.exit("No hay ventana abierta: ejecuta ./civ.py login")
    # Navegador normal, no "automatizado": el login y el captcha los pasas tú.
    subprocess.Popen(["chromium", f"--remote-debugging-port={PUERTO}", f"--user-data-dir={AQUI / 'profile'}",
                      "--no-first-run", "about:blank"],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    for _ in range(40):
        try:
            return p.chromium.connect_over_cdp(url)
        except Error:
            time.sleep(0.25)
    sys.exit("No pude conectar con Chromium")


def pagina(ctx):
    for pg in ctx.pages:
        if urlparse(pg.url).hostname == "civoria.es":
            return pg
    sys.exit("No hay ninguna pestaña de civoria.es: ejecuta ./civ.py login")


def api(page, ruta):
    if not ruta.startswith("/") or ruta.startswith("//"):
        sys.exit(f"Ruta no válida (debe ser /api/...): {ruta}")
    status, cuerpo = page.evaluate(FETCH, ruta)
    if status == 401:
        sys.exit("No has iniciado sesión en Civoria: ejecuta ./civ.py login")
    if status != 200:
        sys.exit(f"{ruta} -> HTTP {status}: {cuerpo[:200]}")
    return json.loads(cuerpo)


def guarda_yo(yo):
    # solo el personaje: "user" lleva el correo y no pinta nada en disco
    (AQUI / "yo.json").write_text(json.dumps(yo["character"], ensure_ascii=False, indent=1) + "\n")


def sello():
    SNAPS.mkdir(exist_ok=True)
    return time.strftime("%Y%m%d-%H%M%S")


def cmd_open(ctx, a):
    if not any(urlparse(pg.url).hostname == "civoria.es" for pg in ctx.pages):
        (ctx.pages[0] if ctx.pages else ctx.new_page()).goto(JUGAR)
    print("Ventana abierta.")


def cmd_login(ctx, a):
    cmd_open(ctx, a)
    page = pagina(ctx)
    for _ in range(150):  # 5 min para que el usuario teclee su contraseña y pase el captcha
        yo = api(page, "/api/me")
        if yo["user"]:
            guarda_yo(yo)
            print(f"Sesión iniciada: {(yo['character'] or {}).get('name')} en {(yo['character'] or {}).get('townSlug')}")
            return
        page.wait_for_timeout(2000)
    sys.exit("Sin sesión tras 5 minutos")


def cmd_get(ctx, a):
    page = pagina(ctx)
    for ruta in a.rutas:
        print(json.dumps(api(page, ruta), ensure_ascii=False, indent=1))


def cmd_snap(ctx, a):
    page = pagina(ctx)
    guarda_yo(api(page, "/api/me"))  # el partido o el pueblo pueden cambiar entre logins
    town = api(page, "/api/game")["town"]
    datos = {r: api(page, r) for r in (r.format(town=town) for r in RUTAS_SNAP)}
    salida = SNAPS / f"{sello()}.json"
    salida.write_text(json.dumps(datos, ensure_ascii=False, indent=1))
    print(salida)


def cmd_estado(ctx, a):
    g = api(pagina(ctx), "/api/game")
    s, c = g["state"], g["council"]
    nombre = {l["id"]: l["party"] for l in c["lists"]}  # los partidos de la IA salen con su clave
    pct = lambda d: ", ".join(f"{nombre.get(k, k)} {v * 100:.1f}%" for k, v in sorted(d.items(), key=lambda x: -x[1]))
    print(f"Día {s['day']} · {s['role']} · popularidad {s['popularity']} · agenda {g['world']['agenda']['points']}"
          f" · satisfacción {s['satisfaction']} · caja {s['budget']} €")
    print("Intención de voto:", pct(c["poll"]))
    for grupo, d in c["groups"].items():
        print(f"  {grupo}: {pct(d)}")
    if f := c.get("forecast"):
        print(f"Investidura hoy: {nombre.get(f['mayor'], f['mayor'])}, {f['seats']} de {c['seats']} concejales, con el apoyo de {f['support'] or 'nadie'}")
    for e in s["events"][-5:]:
        print(f"  día {e['day']}: {e['message']}")


def cmd_text(ctx, a):
    texto = pagina(ctx).evaluate("() => document.body.innerText")
    print("\n".join(l for l in texto.splitlines() if l.strip()))


def cmd_ui(ctx, a):
    for _, texto in pagina(ctx).evaluate(BOTONES):
        print(texto)


def cmd_click(ctx, a):
    page, t = pagina(ctx), a.texto.lower()
    botones = page.evaluate(BOTONES)
    hits = [b for b in botones if b[1].lower() == t] or [b for b in botones if b[1].lower().startswith(t)]
    if len(hits) > 1:  # botones repetidos (uno por fila): se elige por el texto de su fila
        filas = page.evaluate(FILAS, [h[0] for h in hits])
        if a.en:
            hits = [h + [f] for h, f in zip(hits, filas) if a.en.lower() in f.lower()]
        if len(hits) != 1:
            lista = "".join(f"\n  - {f[:110]}" for f in filas)
            sys.exit(f"{len(hits)} botones coinciden con «{a.texto}»" + (f" en «{a.en}»" if a.en else "")
                     + f". Elige uno con --en y un texto de su fila:{lista}")
    if len(hits) != 1:
        sys.exit(f"Ningún botón coincide con «{a.texto}»")
    i, texto = hits[0][:2]
    el = page.locator(SEL).nth(i)
    if el.evaluate(ETIQUETA) != texto:  # la pantalla cambió entre listar y pulsar: no pulses otra cosa
        sys.exit("La pantalla ha cambiado, repite la orden")
    el.click()
    print(f"Pulsado: {texto}" + (f" · en: {hits[0][2][:110]}" if len(hits[0]) > 2 else ""))


def cmd_shot(ctx, a):
    salida = a.fichero or SNAPS / f"{sello()}.png"
    pagina(ctx).screenshot(path=salida)
    print(salida)


def cmd_sniff(ctx, a):
    salida = SNAPS / f"{sello()}.jsonl"
    with salida.open("w") as f:
        def guarda(**reg):
            f.write(json.dumps({"t": time.strftime("%H:%M:%S"), **reg}, ensure_ascii=False) + "\n")
            f.flush()

        def on_response(r):
            if urlparse(r.url).hostname != "civoria.es" or "/_next/static/" in r.url:
                return
            if not any(t in r.headers.get("content-type", "") for t in ("json", "x-component")):
                return
            try:
                cuerpo = r.text()
            except Error:  # redirecciones, respuestas sin cuerpo, pestaña cerrada
                return
            guarda(tipo="http", metodo=r.request.method, url=r.url, status=r.status,
                   # el login lleva la contraseña: nunca al disco
                   envio=None if "/auth/" in r.url else r.request.post_data, cuerpo=cuerpo)

        def on_ws(ws):
            ws.on("framereceived", lambda d: isinstance(d, str) and guarda(tipo="ws", url=ws.url, cuerpo=d))

        page = pagina(ctx)
        ctx.on("response", on_response)
        ctx.on("page", lambda pg: pg.on("websocket", on_ws))
        page.on("websocket", on_ws)  # solo ve websockets abiertos a partir de ahora
        print(f"Grabando en {salida}. Ctrl-C para parar.")
        try:
            while True:
                page.wait_for_timeout(1000)
        except (Error, KeyboardInterrupt):
            pass


def telegram(token, metodo, **params):
    datos = urllib.parse.urlencode(params).encode()
    try:
        with urllib.request.urlopen(f"https://api.telegram.org/bot{token}/{metodo}", datos, timeout=20) as r:
            return json.load(r)["result"]
    except urllib.error.HTTPError as e:  # sin la URL: lleva el token
        sys.exit(f"Telegram rechazó {metodo}: HTTP {e.code} {e.read().decode(errors='replace')[:200]}")
    except urllib.error.URLError as e:
        sys.exit(f"No pude hablar con Telegram: {e.reason}")


def cmd_tg(a):
    conf = dict(os.environ)
    env = AQUI / ".env"
    if env.exists():
        conf |= dict(l.strip().split("=", 1) for l in env.read_text().splitlines() if "=" in l and not l.lstrip().startswith("#"))
    token, chat = conf.get("TELEGRAM_BOT_TOKEN"), conf.get("TELEGRAM_CHAT_ID")
    if not token:
        sys.exit(f"Falta TELEGRAM_BOT_TOKEN en {env} (créalo con @BotFather; ver README)")
    if not chat:
        chats = {m["chat"]["id"]: m["chat"].get("username") or m["chat"].get("title") or m["chat"].get("first_name")
                 for u in telegram(token, "getUpdates") if (m := u.get("message"))}
        sys.exit("Falta TELEGRAM_CHAT_ID en .env. " + (f"Chats que han escrito al bot: {chats}" if chats
                 else "Escribe cualquier cosa a tu bot en Telegram y repite la orden para ver tu id."))
    texto = " ".join(a.texto) or sys.stdin.read()
    if not texto.strip():
        sys.exit("Nada que enviar")
    # shortcut: Telegram corta en 4096 caracteres por mensaje; trocear cuando haga falta mandar más
    if len(texto) > 4096:
        sys.exit(f"Mensaje demasiado largo ({len(texto)} caracteres, máximo 4096)")
    telegram(token, "sendMessage", chat_id=chat, text=texto)
    print("Enviado a Telegram")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for nombre in ("login", "open", "snap", "estado", "ui", "text", "sniff"):
        sub.add_parser(nombre)
    sub.add_parser("get").add_argument("rutas", nargs="+")
    pc = sub.add_parser("click")
    pc.add_argument("texto")
    pc.add_argument("--en", help="texto de la fila, para elegir entre botones repetidos")
    sub.add_parser("shot").add_argument("fichero", nargs="?")
    sub.add_parser("tg").add_argument("texto", nargs="*")
    a = ap.parse_args()
    if a.cmd == "tg":  # no necesita la ventana del juego
        return cmd_tg(a)
    with sync_playwright() as p:
        browser = conecta(p, lanzar=a.cmd in ("login", "open"))
        globals()[f"cmd_{a.cmd}"](browser.contexts[0], a)


if __name__ == "__main__":
    main()
