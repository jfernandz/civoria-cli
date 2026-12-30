"""Navegador sin ventana para el servidor, donde no hay ninguna abierta, y la caché de lo que se lee con él.

Leer un panel exige el juego entero, que tarda cerca de un minuto en abrirse. Por eso el Chromium se deja abierto
entre lecturas («en caliente»), congelado para que no gaste, y un proceso aparte lo cierra cuando deja de usarse.
No depende de civ.py: quien lo usa le pasa qué navegador lanzar y cómo cargar el juego."""
import json, os, signal, subprocess, sys, tempfile, time
from pathlib import Path

try:
    from playwright.sync_api import Error
except ImportError:
    Error = Exception

AQUI = Path(__file__).parent
# El mapa 3D por software bloquea la página: se le deja pintar un fotograma cada 3 s.
FRENO_3D = """(() => { const raf = window.requestAnimationFrame.bind(window); let ultimo = 0;
  window.requestAnimationFrame = cb => raf(ts => { if (ts - ultimo > 3000) { ultimo = ts; cb(ts); } else window.requestAnimationFrame(cb); }); })()"""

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


def con_sesion(ctx, sesion):
    ctx.add_cookies([{"name": "civoria_session", "value": sesion, "domain": "civoria.es", "path": "/",
                      "secure": True, "httpOnly": True, "sameSite": "Lax"}])


def abre(p, ejecutable, puerto, sesion, carga):
    """Devuelve el navegador en caliente: el que ya hay o, si no, uno nuevo con la sesión puesta y el juego cargado
    (`carga(page)`). PORTERO lo cierra a los TIBIO segundos sin uso. Entre lecturas queda congelado (SIGSTOP):
    el mapa 3D por software ocupa todos los núcleos aunque nadie lo mire."""
    url = f"http://127.0.0.1:{puerto}"
    senal(signal.SIGCONT)
    try:
        browser = p.chromium.connect_over_cdp(url)
        os.utime(CALIENTE)
    except (Error, OSError):
        enfria()
        perfil = tempfile.mkdtemp(prefix="civoria-")
        proc = subprocess.Popen([ejecutable, "--headless=new", f"--remote-debugging-port={puerto}", f"--user-data-dir={perfil}",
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
        con_sesion(ctx, sesion)
        ctx.add_init_script(FRENO_3D)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.set_viewport_size({"width": 390, "height": 700})  # pequeño: menos mapa que pintar
        carga(page)
    return browser


def reposa(browser):
    """Tras una lectura: lo deja congelado para la siguiente."""
    if not CALIENTE.exists():
        return enfria()
    os.utime(CALIENTE)
    browser.close()  # solo desconecta
    senal(signal.SIGSTOP)


CACHE = AQUI / ".paneles.json"  # texto de los paneles leídos sin ventana, mientras la partida no cambie
FRESCO = 600  # segundos: las esperas («en 4 h 12 min») envejecen aunque no pase nada


def de_cache(claves, h, ahora, viejos=False):
    """Imprime los paneles pedidos si todos están leídos con esta misma partida; si falta alguno, no imprime nada.
    Con `viejos` (hay una relectura en marcha) valen también los de antes del último cambio, avisándolo."""
    try:
        cache = json.loads(CACHE.read_text())
    except (OSError, ValueError):
        return False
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
