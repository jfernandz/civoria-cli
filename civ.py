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
  ./civ.py panel PESTAÑA [SUBPESTAÑA] [/ OTRA ...]  abre paneles (solo pulsa pestañas) y saca su texto
  ./civ.py explora JSON    como pulsa, pero con los envíos al servidor cortados: para ver adónde lleva un botón
  ./civ.py decision        lee las decisiones pendientes y sus opciones, sin elegir
  ./civ.py pulsa JSON      abre un panel y pulsa botones (gasta de verdad): ver README
  ./civ.py ui              lista los botones visibles
  ./civ.py text            todo el texto de la pantalla (esperas, avisos, explicaciones)
  ./civ.py click TEXTO     pulsa el botón cuyo texto es (o empieza por) TEXTO
           [--en FILA]     entre botones repetidos, el de la fila que contiene FILA
  ./civ.py shot [FICHERO]  captura de pantalla
  ./civ.py cmd JSON        envía una orden al juego (gasta de verdad): ver COMANDOS.md
  ./civ.py sniff           graba lo que el juego recibe mientras juegas (Ctrl-C para parar)
  ./civ.py tg [TEXTO]      te manda TEXTO (o lo que llegue por stdin) a Telegram; ver README
  ./civ.py probadas        marca en COMANDOS.md las órdenes de verificadas.jsonl (y de stdin) como probadas
  ./civ.py vigila          lee la partida una vez y avisa por Telegram de lo nuevo (para un temporizador)
  ./civ.py cookie          imprime CIVORIA_SESSION=... para usar estado/get/snap sin navegador

Con CIVORIA_SESSION en el entorno o en .env, estado, get y snap no usan navegador. cmd, panel y
pulsa usan la ventana del juego si está abierta; si no, un Chromium sin ventana mientras dura la orden.
"""
import argparse, json, os, re, shutil, signal, subprocess, sys, tempfile, time, urllib.error, urllib.parse, urllib.request
try:
    import fcntl
except ImportError:  # Windows
    fcntl = None
from pathlib import Path
from urllib.parse import urlparse
try:
    from playwright.sync_api import sync_playwright, Error
except ImportError:  # en un servidor sin navegador basta el modo cookie (CIVORIA_SESSION)
    sync_playwright = None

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
# Sin tarjeta gráfica, dibujar el mapa 3D lo bloquea todo: se le deja un fotograma cada 3 s y los paneles van fluidos.
FRENO_3D = """(() => { const raf = window.requestAnimationFrame.bind(window); let ultimo = 0;
  window.requestAnimationFrame = cb => raf(ts => { if (ts - ultimo > 3000) { ultimo = ts; cb(ts); } else window.requestAnimationFrame(cb); }); })()"""
FETCH = """async ([p, d]) => { const r = await fetch(p, d ? {method: 'POST', headers: {'content-type': 'application/json'},
  body: JSON.stringify(d), credentials: 'same-origin'} : {credentials: 'same-origin'}); return [r.status, await r.text()] }"""


def navegador():
    """Ruta de un navegador Chromium (Chromium, Chrome o Edge); CIVORIA_BROWSER manda si está definido."""
    nombres = ["chromium", "chromium-browser", "google-chrome-stable", "google-chrome", "chrome", "msedge"]
    fijas = [Path(os.environ.get(v, "")) / r for v in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA")
             for r in (r"Google\Chrome\Application\chrome.exe", r"Microsoft\Edge\Application\msedge.exe")]
    fijas.append(Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"))
    for c in [config().get("CIVORIA_BROWSER")] + [shutil.which(n) for n in nombres] + [str(f) for f in fijas if f.is_file()]:
        if c:
            return c
    sys.exit("No encuentro Chromium, Chrome ni Edge: indica su ruta en CIVORIA_BROWSER (entorno o .env)")


def conecta(p, lanzar):
    url = f"http://127.0.0.1:{PUERTO}"
    try:
        return p.chromium.connect_over_cdp(url)
    except Error:
        if not lanzar:
            return None
    # Navegador normal, no "automatizado": el login y el captcha los pasas tú.
    subprocess.Popen([navegador(), f"--remote-debugging-port={PUERTO}", f"--user-data-dir={AQUI / 'profile'}",
                      "--no-first-run", "about:blank"],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    for _ in range(40):
        try:
            return p.chromium.connect_over_cdp(url)
        except Error:
            time.sleep(0.25)
    sys.exit("No pude conectar con Chromium")


def config():
    conf = dict(os.environ)
    env = AQUI / ".env"
    if env.exists():
        conf |= dict(l.strip().split("=", 1) for l in env.read_text().splitlines() if "=" in l and not l.lstrip().startswith("#"))
    return conf


def pagina(ctx):
    if ctx is None:  # modo cookie: no hay página, api() pide por HTTP
        return None
    for pg in ctx.pages:
        if urlparse(pg.url).hostname == "civoria.es":
            return pg
    sys.exit("No hay ninguna pestaña de civoria.es: ejecuta ./civ.py login")


def api(page, ruta, datos=None):
    if not ruta.startswith("/") or ruta.startswith("//"):
        sys.exit(f"Ruta no válida (debe ser /api/...): {ruta}")
    if os.environ.get("CIVORIA_SIN_CHAT") and ruta.startswith("/api/chat"):
        return {"omitido": "el agente del bot no lee el chat de otros jugadores"}
    if page is None:
        req = urllib.request.Request("https://civoria.es" + ruta, headers={"Cookie": "civoria_session=" + config()["CIVORIA_SESSION"]})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                status, cuerpo = r.status, r.read().decode()
        except urllib.error.HTTPError as e:
            status, cuerpo = e.code, e.read().decode(errors="replace")
        except urllib.error.URLError as e:
            sys.exit(f"No pude hablar con civoria.es: {e.reason}")
        if status == 401:
            sys.exit("La sesión guardada (CIVORIA_SESSION) ha caducado: vuelve a exportarla con ./civ.py cookie")
    else:
        status, cuerpo = page.evaluate(FETCH, [ruta, datos])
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


def cambios(antes, despues):
    """Líneas «indicador: antes → después (diferencia)» de lo que ha movido una orden, entre dos respuestas del juego."""
    def cifras(g):
        s = g["state"]
        return {"Agenda": g["world"]["agenda"]["points"], "Caja (€)": s["budget"], "Popularidad": s["popularity"],
                "Satisfacción": s["satisfaction"], "Economía": s["economy"], "Medio ambiente": s["environment"],
                "Nivel de IBI": s["taxLevel"]}
    a, d = cifras(antes), cifras(despues)
    return [f"{k}: {a[k]:g} → {d[k]:g} ({d[k] - a[k]:+g})" for k in a if round(d[k] - a[k], 2)]


def cmd_cmd(ctx, a):
    try:
        orden = json.loads(a.orden)
        assert isinstance(orden, dict) and isinstance(orden.get("type"), str)
    except (ValueError, AssertionError):
        sys.exit('La orden tiene que ser JSON con "type", p. ej. \'{"type":"set-tax","level":0}\' (ver COMANDOS.md)')
    page = pagina(ctx)
    antes = api(page, "/api/game")
    r = api(page, "/api/game/command", {"cmd": orden})
    print("Hecho.")
    with open(AQUI / "verificadas.jsonl", "a") as f:  # qué órdenes acepta el juego de verdad; ver COMANDOS.md
        f.write(json.dumps(orden, ensure_ascii=False) + "\n")
    for e in r.get("events", []):
        print(e.get("message", e))
    print("\n".join(cambios(antes, r)) or "No ha cambiado ningún indicador principal.")


def cmd_text(ctx, a):
    texto = pagina(ctx).evaluate("() => document.body.innerText")
    texto = "\n".join(l for l in texto.splitlines() if l.strip())
    print(texto)
    return texto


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
    pulsa(el)
    print(f"Pulsado: {texto}" + (f" · en: {hits[0][2][:110]}" if len(hits[0]) > 2 else ""))


def pulsa(el):
    # Desde la página, no con el ratón: sin ventana el clic de ratón espera fotogramas que no llegan (FRENO_3D).
    el.evaluate("e => e.click()")


# Pantallas que no son pestañas: se entra por un botón que solo abre. Lista cerrada, para que `panel` nunca pulse
# un botón que haga algo. El tablón del partido no está: es texto libre de otros jugadores.
PUERTAS = {"diputación": (["Política", "Pleno"], "Entrar en la sala"), "prensa": (["Más"], "Prensa"), "carrera": (["Más"], "Carrera")}
MAS_PUERTAS = AQUI / "puertas.json"  # las que se añaden con `civ.py puerta`, cada una aprobada por el usuario


def puertas():
    try:
        return PUERTAS | {k: tuple(v) for k, v in json.loads(MAS_PUERTAS.read_text()).items()}
    except (OSError, ValueError):
        return PUERTAS


def cmd_puerta(a):
    """Apunta una pantalla nueva para `panel`: a cuál se entra y con qué botón. Ese botón se pulsará sin preguntar."""
    try:
        o = json.loads(a.json)
        nombre, ruta, boton = o["puerta"].lower().strip(), o["panel"], o["boton"].strip()
        assert nombre and not set(nombre) & set(" /") and boton and isinstance(ruta, list) and 1 <= len(ruta) <= 2 and all(isinstance(r, str) for r in ruta)
        assert nombre not in PUERTAS and nombre not in ("hoy", "pueblo", "construir", "política", "más")
    except (ValueError, KeyError, TypeError, AttributeError, AssertionError):
        sys.exit('Formato: {"puerta": "mapa", "panel": ["Más"], "boton": "Mapa"} (nombre de una palabra, que no sea una pestaña)')
    propias = {k: v for k, v in puertas().items() if k not in PUERTAS} | {nombre: (ruta, boton)}
    MAS_PUERTAS.write_text(json.dumps(propias, ensure_ascii=False, indent=1) + "\n")
    print(f"Añadida la pantalla «{nombre}»: se entra por «{boton}» desde {' '.join(ruta)}. Ya se lee con `panel {nombre}`.")


def ir(page, ruta):
    """Abre un panel pulsando solo en la barra de pestañas y en las subpestañas: navegar no puede gastar nada."""
    if page.locator("button.lobby-enter").count():  # pantalla de bienvenida (ventana recién abierta o recargada)
        page.wait_for_selector("button.lobby-enter:text('Entrar')", timeout=240000)
        pulsa(page.locator("button.lobby-enter"))
        page.wait_for_selector("nav.cmdbar", state="attached", timeout=60000)
    atras = page.locator("button", has_text=re.compile(r"^\s*‹"))  # una pantalla interior abierta tapa las pestañas
    for _ in range(3):
        if not atras.count():
            break
        pulsa(atras.first)
        page.wait_for_timeout(600)
    todas = puertas()
    puerta = [k for k in todas if len(ruta) == 1 and k.startswith(ruta[0].lower().replace("diputacion", "diputación"))]
    if puerta:
        ruta, boton = todas[puerta[0]]
        ir(page, ruta)
        entrada = page.locator("button", has_text=re.compile(rf"^\s*{boton}"))
        if entrada.count() != 1:
            sys.exit(f"No encuentro el botón «{boton}» para entrar en {puerta[0]}.")
        pulsa(entrada.first)
        page.wait_for_timeout(1500)
        return
    # shortcut: depende de las clases nav.cmdbar y .sheet__tabs de la web; si cambian, actualízalas aquí.
    for nombre, sel in zip(ruta, ("nav.cmdbar", ".sheet__tabs")):
        try:  # la subpestaña tarda un momento en aparecer tras cambiar de pestaña
            page.wait_for_selector(sel, state="attached", timeout=10000)
        except Error:
            pass
        botones = page.locator(f"{sel} button, {sel} a")
        nombres = [" ".join(t.split()) for t in botones.all_inner_texts()]
        hits = [i for i, t in enumerate(nombres) if t.lower().startswith(nombre.lower())]
        if len(hits) != 1:
            sys.exit(f"No hay una pestaña «{nombre}». Las que hay: {', '.join(nombres)}. Además: {', '.join(puertas())}")
        if "is-on" in (botones.nth(hits[0]).get_attribute("class") or ""):
            continue  # ya abierta: volver a pulsarla la cerraría
        pulsa(botones.nth(hits[0]))
        page.wait_for_timeout(800)


def rutas_de(a):
    # Varios paneles de una vez (separados por /): abrir el juego es lo caro, cambiar de panel no.
    rutas = [r.split() for r in " ".join(a.ruta).split("/") if r.strip()]
    if not rutas or any(len(r) > 2 for r in rutas):
        sys.exit("Pestaña y, como mucho, subpestaña; varios paneles separados por /: ./civ.py panel Hoy / Política Pleno")
    return rutas


def cmd_panel(ctx, a):
    leidos = {}
    for r in rutas_de(a):
        ir(pagina(ctx), r)
        print(f"\n=== {' '.join(r)} ===")
        texto = cmd_text(ctx, a)
        # Para proponer un `pulsa` o una pantalla nueva hace falta saber qué es botón y qué se puede elegir.
        extra = "Botones: " + " | ".join(t[:60] for _, t in pagina(ctx).evaluate(BOTONES))
        elegibles = pagina(ctx).evaluate(ELEGIBLES, "")[1]
        if elegibles:
            extra += "\nSe puede elegir (desplegables y casillas): " + elegibles
        print(extra)
        leidos[" ".join(r).lower()] = texto + "\n" + extra
    return leidos


CACHE = AQUI / ".paneles.json"  # texto de los paneles leídos sin ventana, mientras la partida no cambie
FRESCO = 600  # segundos: las esperas («en 4 h 12 min») envejecen aunque no pase nada


def huella():
    """Lo que cambia cuando en la partida pasa algo: si sigue igual, un panel ya leído sigue valiendo."""
    g = api(None, "/api/game")
    s, c = g["state"], g["council"]
    return json.dumps([s["seq"], s["budget"], g["world"]["agenda"]["points"], s["decision"], len(s["queue"]), s["taxLevel"],
                       s["policies"], len(s["projects"]), [d.get("answer") for d in c["docket"]]], sort_keys=True, default=str)


def de_cache(a, h, ahora, viejos=False):
    """Imprime los paneles pedidos si todos están leídos con esta misma partida; si falta alguno, no imprime nada.
    Con `viejos` (hay una relectura en marcha) valen también los de antes del último cambio, avisándolo."""
    try:
        cache = json.loads(CACHE.read_text())
    except (OSError, ValueError):
        return False
    claves = [" ".join(r).lower() for r in rutas_de(a)]
    if not all(k in cache and (viejos or cache[k]["huella"] == h) and ahora - cache[k]["t"] < FRESCO for k in claves):
        return False
    for k in claves:
        nota = "la partida no ha cambiado" if cache[k]["huella"] == h else \
            "OJO: es de ANTES del último cambio en la partida (p. ej. la última orden); lo que ese cambio tocó no sale aquí, fíate del estado y de la conversación"
        print(f"\n=== {k} (leído hace {int(ahora - cache[k]['t'])} s; {nota}) ===\n{cache[k]['texto']}")
    return True


def a_cache(leidos, h, ahora):
    try:
        cache = json.loads(CACHE.read_text())
    except (OSError, ValueError):
        cache = {}
    cache = cache | {k: {"huella": h, "t": ahora, "texto": t} for k, t in leidos.items()}
    CACHE.write_text(json.dumps(cache, ensure_ascii=False))


def cmd_decision(ctx, a):
    """Lee las decisiones pendientes sin elegir nada: abre el diálogo, lo copia y lo cierra con «Decidir más tarde»."""
    page = pagina(ctx)
    s = api(page, "/api/game")["state"]
    pendientes = [d for d in [s.get("decision")] + (s.get("queue") or []) if d]
    if not pendientes:
        return print("No hay ninguna decisión pendiente.")
    print("Pendientes (para resolve-decision, `event`): " + ", ".join(f"{d['eventId']}@{d['day']}" for d in pendientes))
    ir(page, ["Hoy"])
    abrir = page.locator("button", has_text=re.compile(r"^\s*Decidir\s*$"))
    if not abrir.count():
        sys.exit("No encuentro el botón «Decidir» en Hoy.")
    pulsa(abrir.first)
    for _ in pendientes:
        page.wait_for_selector("section.decision", state="attached", timeout=10000)
        d = page.locator("section.decision")
        print(f"\n{d.locator('.decision__title').inner_text()}\n{d.locator('.decision__body').inner_text()}")
        for i, t in enumerate(d.locator("button.choice").all_inner_texts()):
            print(f"  option {i}: {' '.join(t.split())}")
        otra = d.locator("button.decision__queue")
        if not otra.count():
            break
        pulsa(otra.first)
        page.wait_for_timeout(800)
    pulsa(page.locator("button.decision__later").first)


# Opciones de desplegables y casillas visibles cuyo texto empieza por t: [[tipo, índice, valor, texto]...] y su lista.
ELEGIBLES = """t => { t = t.toLowerCase(); const limpio = s => (s || '').trim().replace(/\\s+/g, ' '), hits = [];
  [...document.querySelectorAll('select')].forEach((s, i) => s.checkVisibility() && [...s.options].forEach(o =>
    limpio(o.text).toLowerCase().startsWith(t) && hits.push(['select', i, o.value, limpio(o.text)])));
  [...document.querySelectorAll('input[type=radio],input[type=checkbox]')].forEach((r, i) => { const l = r.closest('label') || r.parentElement;
    l.checkVisibility() && limpio(l.innerText).toLowerCase().startsWith(t) && hits.push(['casilla', i, '', limpio(l.innerText)]); });
  return [hits, hits.map(h => h[3].slice(0, 60)).join(' | ')]; }"""


def elige(page, texto):
    hits, lista = page.evaluate(ELEGIBLES, texto)
    if len(hits) != 1:
        sys.exit(f"{len(hits)} opciones empiezan por «{texto}»" + (f": {lista}" if hits else ". Las que hay: " + page.evaluate(ELEGIBLES, "")[1]))
    tipo, i, valor, etiqueta = hits[0]
    if tipo == "select":
        page.locator("select").nth(i).select_option(valor)
    else:
        pulsa(page.locator("input[type=radio],input[type=checkbox]").nth(i))
    print(f"Elegido: {etiqueta}")


def pasos_de(texto, vacio=False):
    try:
        o = json.loads(texto)
        ruta, pasos = o["panel"], o.get("pulsa", []) if vacio else o["pulsa"]
        assert isinstance(ruta, list) and 1 <= len(ruta) <= 2 and (pasos or vacio) and all(isinstance(p.get("texto", p.get("elige")), str) for p in pasos)
    except (ValueError, KeyError, TypeError, AttributeError, AssertionError):
        sys.exit('Formato: {"panel": ["Política", "Pleno"], "pulsa": [{"texto": "Aceptar", "en": "Polideportivo"}]}; '
                 'en un formulario, {"elige": "Polideportivo"} elige esa opción de un desplegable o casilla')
    return ruta, pasos


def da_pasos(ctx, page, pasos):
    for p in pasos:
        if "elige" in p:
            elige(page, p["elige"])
        else:
            cmd_click(ctx, argparse.Namespace(texto=p["texto"], en=p.get("en")))
        page.wait_for_timeout(1500)


def corta(peticion):
    """¿Hay que cortar esta petición mientras se explora? Todo lo que no sea leer, y lo que toque la sesión."""
    ruta = urlparse(peticion.url).path.lower()
    return peticion.method not in ("GET", "HEAD", "OPTIONS") or "/auth" in ruta or "logout" in ruta


def solo_lectura(ctx, cortados):
    """Corta en todas las pestañas del navegador lo que `corta` diga y lo apunta. Se quita con ctx.unroute_all()."""
    def filtro(route):
        if corta(route.request):
            cortados.append(f"{route.request.method} {urlparse(route.request.url).path}")
            route.abort()
        else:
            route.continue_()
    ctx.route("**/*", filtro)
    ctx.route_web_socket("**/*", lambda ws: ws.close())  # hoy el juego no los usa; si un día los usa, tampoco pasan


def cmd_explora(ctx, a):
    """Como pulsa, pero sin poder cambiar nada: mientras dura se cortan todos los envíos al servidor, así que se
    puede pulsar cualquier botón para ver adónde lleva, abrir diálogos y leer formularios."""
    ruta, pasos = pasos_de(a.json, vacio=True)
    cortados = []
    solo_lectura(ctx, cortados)
    page = pagina(ctx)
    try:
        ir(page, ruta)
        da_pasos(ctx, page, pasos)
        cmd_text(ctx, a)
        print("Botones: " + " | ".join(t[:60] for _, t in page.evaluate(BOTONES)))
        elegibles = page.evaluate(ELEGIBLES, "")[1]
        if elegibles:
            print("Se puede elegir (desplegables y casillas): " + elegibles)
    finally:
        ctx.unroute_all()
    if cortados:
        print(f"\nOJO: algún botón de estos intentó cambiar la partida y se cortó ({', '.join(sorted(set(cortados)))}). "
              "No ha cambiado nada, y lo que la pantalla diga después de pulsarlo no es real. Ese paso es una acción: para hacerla, proponla como ORDEN.")
        # la pantalla se ha quedado con un cambio que no existe: fuera
        enfria() if CALIENTE.exists() else page.reload()


def cmd_pulsa(ctx, a):
    """Para lo que no tiene orden conocida: abre un panel y pulsa botones o elige en formularios, como harías tú."""
    ruta, pasos = pasos_de(a.json)
    page = pagina(ctx)
    antes = api(page, "/api/game")
    ir(page, ruta)
    da_pasos(ctx, page, pasos)
    print("\n".join(cambios(antes, api(page, "/api/game"))) or "No ha cambiado ningún indicador principal.")
    print("Botones ahora en pantalla: " + " | ".join(t for _, t in page.evaluate(BOTONES))[:600])


def marca(doc, tipos):
    """COMANDOS.md con ✓ en la columna «Probada» de las órdenes de `tipos`; nunca quita una marca."""
    return "\n".join(l[:-2] + "✓ |" if l.endswith("|  |") and l.split("`")[1:2] and l.split("`")[1] in tipos else l
                     for l in doc.split("\n"))


def cmd_probadas(a):
    lineas = [] if sys.stdin.isatty() else sys.stdin.read().splitlines()
    if (AQUI / "verificadas.jsonl").exists():
        lineas += (AQUI / "verificadas.jsonl").read_text().splitlines()
    tipos = {json.loads(l).get("type") for l in lineas if l.strip()}
    doc = (AQUI / "COMANDOS.md").read_text()
    nuevo = marca(doc, tipos)
    (AQUI / "COMANDOS.md").write_text(nuevo)
    print(f"{nuevo.count('✓ |') - doc.count('✓ |')} órdenes nuevas marcadas como probadas")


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
        # "timeout" es la espera larga de getUpdates: el de la conexión tiene que ser mayor
        with urllib.request.urlopen(f"https://api.telegram.org/bot{token}/{metodo}", datos, timeout=params.get("timeout", 0) + 20) as r:
            return json.load(r)["result"]
    except urllib.error.HTTPError as e:  # sin la URL: lleva el token
        sys.exit(f"Telegram rechazó {metodo}: HTTP {e.code} {e.read().decode(errors='replace')[:200]}")
    except urllib.error.URLError as e:
        sys.exit(f"No pude hablar con Telegram: {e.reason}")


URGE = ("decision-opened", "work-aid", "higher-law")  # eventos que piden actuar o van contra ti


PRENSA = {  # titulares de /api/facts; lo que no esté aquí sale con su nombre en crudo
    "encuesta": "Encuesta: {first} {firstShare} %, {second} {secondShare} %",
    "obra-iniciada": "{by} inicia la obra de {building}", "obra-inaugurada": "{by} termina la obra de {building}",
    "impuesto": "El IBI pasa del nivel {from} al {to}", "investidura": "{mayor}, a la alcaldía con {seats} concejales",
    "ley-superior": "Nueva ley de arriba ({law})", "elecciones": "Elecciones: gana {winner} con {seats} de {total} concejales",
    "debate": "Debate: gana {winner}", "apoyos": "Los colectivos anuncian a quién apoyan",
    "expediente-destapado": "Sale a la luz un expediente contra {against}: «{title}» (lo destapa {by})",
    "pleno": "Pleno: {approved} de {motions} mociones aprobadas, {against} contra el gobierno",
    "politica": "Política municipal: {policy}", "pacto": "Pacto: {mayor} con {partner}",
}


def titular(f, nombres):
    datos = {k: nombres.get(v, {}).get("name", v) if isinstance(v, str) else v for k, v in f["data"].items()}
    try:
        return "Prensa: " + PRENSA[f["kind"]].format(**datos)
    except KeyError:
        return f"Prensa: {f['kind']}"


def novedades(g, visto, nivel, prensa=None):
    """Lo nuevo de la partida desde la pasada anterior (`visto`). Devuelve (avisos, lo visto ahora).

    Niveles: 1, lo que pide actuar y la prensa de portada; 2, además prensa secundaria y encuesta; 3, todo."""
    s, c = g["state"], g["council"]
    num = lambda e: int(e["id"][1:])
    ahora = {"evento": max(map(num, s["events"]), default=0), "pleno": [d["id"] for d in c["docket"]],
             "censura": len(c["censure"]), "voto": round(100 * c["poll"].get(c["me"], 0))}
    hechos = (prensa or {}).get("facts", [])
    ahora["prensa"] = max([f["at"] for f in hechos], default=(visto or {}).get("prensa"))
    if not visto or nivel < 1:  # la primera pasada solo toma nota
        return [], ahora
    avisos = [e["message"] for e in s["events"] if num(e) > visto["evento"]
              and (nivel > 2 or e["kind"] in URGE or "espera tu respuesta" in e["message"])]
    avisos += [f"Pleno: nueva iniciativa «{d['title']}»" for d in c["docket"] if d["id"] not in visto["pleno"] and d["by"] != c["me"]]
    if ahora["censura"] > visto["censura"]:
        avisos.append("Hay una moción de censura registrada.")
    if visto.get("prensa"):  # sin marca previa (primera pasada con prensa) solo se toma nota
        avisos += [titular(f, prensa.get("names", {})) for f in sorted(hechos, key=lambda f: f["at"])
                   if f["at"] > visto["prensa"] and f.get("weight", 1) >= 4 - nivel]
    if nivel > 1 and ahora["voto"] != visto["voto"]:
        avisos.append(f"Encuesta: tu intención de voto pasa de {visto['voto']} % a {ahora['voto']} %")
    return avisos, ahora


def cmd_vigila(ctx, a):
    """Una sola lectura de la partida y de su prensa; avisa por Telegram de lo nuevo. La lanza un temporizador, no un bucle."""
    conf, fichero = config(), AQUI / "vigila.json"
    g = api(pagina(ctx), "/api/game")
    prensa = api(pagina(ctx), f"/api/facts?town={g['town']}")
    avisos, visto = novedades(g, json.loads(fichero.read_text()) if fichero.exists() else None, int(conf.get("CIVORIA_AVISOS", 1)), prensa)
    if avisos:
        texto = f"Civoria · día {g['state']['day']}\n" + "\n".join(f"- {l}" for l in avisos)
        print(texto)
        if conf.get("TELEGRAM_BOT_TOKEN") and conf.get("TELEGRAM_CHAT_ID"):
            telegram(conf["TELEGRAM_BOT_TOKEN"], "sendMessage", chat_id=conf["TELEGRAM_CHAT_ID"], text=texto[:4096])
        # shortcut: alertas.jsonl crece sin límite (unas líneas al día); recortarlo si llega a molestar
        with open(AQUI / "alertas.jsonl", "a") as f:  # el bot de juego se las pasa al agente
            f.write(json.dumps({"t": time.time(), "texto": texto}, ensure_ascii=False) + "\n")
    fichero.write_text(json.dumps(visto))  # al final: si Telegram falla, se reintenta en la pasada siguiente


def cmd_cookie(ctx, a):
    valor = [c["value"] for c in ctx.cookies("https://civoria.es") if c["name"] == "civoria_session"]
    if not valor:
        sys.exit("No hay sesión en la ventana: ejecuta ./civ.py login")
    print("CIVORIA_SESSION=" + valor[0])  # es tu sesión: redirígelo a un fichero, no lo pegues en ningún sitio


def cmd_tg(a):
    conf, env = config(), AQUI / ".env"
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


CALIENTE = AQUI / ".caliente"  # pid del Chromium sin ventana que se deja abierto entre lecturas
TIBIO = 300  # segundos sin uso tras los que se cierra
# Proceso suelto que lo cierra cuando lleva TIBIO segundos sin uso (cada lectura toca el fichero).
PORTERO = """import os, shutil, signal, sys, time
m, pid, d, tibio = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
mio = lambda: os.path.exists(m) and open(m).read() == pid
while mio() and time.time() - os.path.getmtime(m) < tibio:
    time.sleep(5)
try:
    os.killpg(int(pid), signal.SIGKILL)
except OSError:
    pass
time.sleep(3)  # que termine de cerrarse antes de borrar su perfil
shutil.rmtree(d, ignore_errors=True)
mio() and os.remove(m)
"""


def senal(s):
    """Manda una señal a todos los procesos del navegador en caliente (lanzado en su propio grupo)."""
    try:
        os.killpg(int(CALIENTE.read_text()), s)
    except (OSError, ValueError):
        pass


def enfria():
    """Cierra el navegador en caliente: tras una orden, lo que tiene en pantalla ya no vale."""
    if CALIENTE.exists():
        senal(signal.SIGKILL)  # SIGTERM no llega a un proceso congelado; el perfil es temporal
        CALIENTE.unlink(missing_ok=True)


def caliente(p, sesion, a):
    """Servidor, para leer paneles: el juego entero tarda cerca de un minuto en abrirse, así que el Chromium
    sin ventana se deja abierto y se reutiliza mientras se siga usando; PORTERO lo cierra a los TIBIO segundos.
    Entre lecturas queda congelado (SIGSTOP): el mapa 3D por software ocupa todos los núcleos aunque nadie lo mire."""
    url = f"http://127.0.0.1:{PUERTO + 1}"
    h = huella() if a.cmd == "panel" else None
    senal(signal.SIGCONT)
    try:
        browser = p.chromium.connect_over_cdp(url)
        os.utime(CALIENTE)
    except (Error, OSError):
        enfria()
        perfil = tempfile.mkdtemp(prefix="civoria-")
        proc = subprocess.Popen([navegador(), "--headless=new", f"--remote-debugging-port={PUERTO + 1}", f"--user-data-dir={perfil}",
                                 "--no-first-run",
                                 "--enable-unsafe-swiftshader", "--use-angle=swiftshader", "about:blank"],  # 3D por software: sin él no carga
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        CALIENTE.write_text(str(proc.pid))
        subprocess.Popen([sys.executable, "-c", PORTERO, str(CALIENTE), str(proc.pid), perfil, str(TIBIO)],
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        for _ in range(80):
            try:
                browser = p.chromium.connect_over_cdp(url)
                break
            except Error:
                time.sleep(0.25)
        else:
            sys.exit("No pude arrancar Chromium sin ventana")
        ctx = browser.contexts[0]
        ctx.add_cookies([{"name": "civoria_session", "value": sesion, "domain": "civoria.es", "path": "/",
                          "secure": True, "httpOnly": True, "sameSite": "Lax"}])
        ctx.add_init_script(FRENO_3D)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.set_viewport_size({"width": 390, "height": 700})  # pequeño: menos mapa que pintar
        page.goto(JUGAR)
        page.wait_for_selector("button.lobby-enter:text('Entrar')", timeout=240000)
        page.locator("button.lobby-enter").evaluate("e => e.click()")
        page.wait_for_selector("nav.cmdbar", state="attached", timeout=60000)
    try:
        r = globals()[f"cmd_{a.cmd}"](browser.contexts[0], a)
    except BaseException:
        enfria()  # si algo falla, que la siguiente empiece limpia
        raise
    if h:
        a_cache(r, h, time.time())
    if a.cmd == "pulsa" or not CALIENTE.exists():
        enfria()
    else:
        os.utime(CALIENTE)
        browser.close()  # solo desconecta
        senal(signal.SIGSTOP)


def sin_ventana(p, sesion, a):
    """Servidor, para cmd: el juego solo acepta órdenes enviadas desde su web, y basta una página ligera suya
    en un Chromium sin ventana que dura lo que la orden."""
    enfria()
    browser = p.chromium.launch(executable_path=navegador())
    try:
        ctx = browser.new_context(viewport={"width": 390, "height": 700})
        ctx.add_cookies([{"name": "civoria_session", "value": sesion, "domain": "civoria.es", "path": "/",
                          "secure": True, "httpOnly": True, "sameSite": "Lax"}])
        ctx.new_page().goto("https://civoria.es/normas")
        globals()[f"cmd_{a.cmd}"](ctx, a)
    finally:
        browser.close()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for nombre in ("login", "open", "snap", "estado", "ui", "text", "sniff", "cookie", "probadas", "decision", "vigila"):
        sub.add_parser(nombre)
    sub.add_parser("get").add_argument("rutas", nargs="+")
    pc = sub.add_parser("click")
    pc.add_argument("texto")
    pc.add_argument("--en", help="texto de la fila, para elegir entre botones repetidos")
    sub.add_parser("shot").add_argument("fichero", nargs="?")
    sub.add_parser("cmd").add_argument("orden", help="orden del juego en JSON")
    sub.add_parser("panel").add_argument("ruta", nargs="+", help="pestaña y, si la hay, subpestaña")
    sub.add_parser("pulsa").add_argument("json", help="panel y botones que pulsar, en JSON")
    sub.add_parser("explora").add_argument("json", help="como pulsa, con los envíos al servidor cortados")
    sub.add_parser("puerta").add_argument("json", help="pantalla nueva para panel, en JSON")
    sub.add_parser("tg").add_argument("texto", nargs="*")
    a = ap.parse_args()
    if a.cmd in ("tg", "probadas", "puerta"):  # no necesitan la ventana del juego
        return globals()[f"cmd_{a.cmd}"](a)
    if a.cmd in ("estado", "get", "snap", "vigila") and config().get("CIVORIA_SESSION"):
        return globals()[f"cmd_{a.cmd}"](None, a)
    if sync_playwright is None:
        sys.exit("Esta orden necesita el navegador (Playwright). Sin él solo funcionan estado, get y snap con CIVORIA_SESSION, y tg.")
    with sync_playwright() as p:
        browser = conecta(p, lanzar=a.cmd in ("login", "open"))
        if browser:  # si ya tienes el juego abierto, se usa esa ventana
            return globals()[f"cmd_{a.cmd}"](browser.contexts[0], a)
        sesion = config().get("CIVORIA_SESSION")
        if not sesion or a.cmd not in ("cmd", "panel", "pulsa", "decision", "explora"):
            sys.exit("No hay ventana abierta: ejecuta ./civ.py login")
        if a.cmd == "cmd":
            return sin_ventana(p, sesion, a)
        # shortcut: fcntl no existe en Windows; si algún día el modo sin ventana corre allí, cambia el cerrojo
        with open(AQUI / ".caliente.lock", "w") as cerrojo:
            try:
                fcntl.flock(cerrojo, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError:  # hay otra lectura en marcha: mejor paneles de hace un momento que esperar un minuto
                if a.cmd == "panel" and de_cache(a, huella(), time.time(), viejos=True):
                    return
                fcntl.flock(cerrojo, fcntl.LOCK_EX)  # el navegador en caliente es uno: las lecturas, de una en una
            if a.cmd == "panel" and de_cache(a, huella(), time.time()):
                return
            caliente(p, sesion, a)


if __name__ == "__main__":
    main()
