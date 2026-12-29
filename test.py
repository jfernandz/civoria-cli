"""Comprobaciones de bot.py y civ.py que no necesitan red: python3 test.py"""
import bot
from civ import cambios, marca
from bot import atiende, pregunta_de, separa

assert pregunta_de("/cv ¿cuánta agenda tengo?") == "¿cuánta agenda tengo?"
assert pregunta_de("/civoria  hola ") == "hola"
assert pregunta_de("/cv@mi_bot hola") == "hola"
assert pregunta_de("/cv") == "¿Cómo va mi partida?"
assert pregunta_de("/cvx hola") is None          # otro comando que empieza igual
assert pregunta_de("hola /cv") is None           # no es una orden
assert pregunta_de("/start") is None

# La orden propuesta es la última línea «ORDEN: {...}»; mal formada se descarta.
assert separa("Bajo el IBI.\nORDEN: {\"type\": \"set-tax\", \"level\": 0}") == ("Bajo el IBI.", '{"type": "set-tax", "level": 0}')
assert separa("Solo una respuesta") == ("Solo una respuesta", None)
assert separa("x\nORDEN: no es json")[1] is None
assert separa("x\nORDEN: [1, 2]")[1] is None
assert separa("ORDEN: {\"type\": \"a\"}\ny luego más texto")[1] is None   # solo vale al final

# Confirmación: nada se envía sin un «sí» posterior a la propuesta y antes de que caduque.
enviadas = []
ejecuta_real = bot.ejecuta
bot.ejecuta = lambda orden: enviadas.append(orden) or "Hecho."
bot.responde = lambda p: 'Propongo bajarlo.\nORDEN: {"type": "set-tax", "level": 0}' if "baja" in p else "Tienes 8 puntos."
r, pend = atiende("baja el IBI", None, 1000)
assert "Propuesta:" in r and pend and not enviadas
assert atiende("sí", pend, 1000 + bot.CADUCA + 1) == ("No hay ninguna propuesta pendiente (caducan a los 10 minutos).", None) and not enviadas
assert atiende("si", None, 1000)[1] is None and not enviadas          # «sí» sin propuesta
r, pend2 = atiende("¿cuánta agenda tengo?", pend, 1001)                 # otra pregunta la descarta
assert pend2 is None and not enviadas
assert atiende("Sí.", pend, 1005) == ("Hecho.", None) and enviadas == ['{"type": "set-tax", "level": 0}']

# Consecuencias de una orden: solo lo que cambia, con su diferencia.
def partida(agenda, caja, pop, tax):
    return {"world": {"agenda": {"points": agenda}}, "state": {"budget": caja, "popularity": pop, "satisfaction": 70.4,
            "economy": 87.9, "environment": 80.2, "taxLevel": tax}}
assert cambios(partida(8, 173286, 53.4, 1), partida(7, 173286, 54.9, 0)) == [
    "Agenda: 8 → 7 (-1)", "Popularidad: 53.4 → 54.9 (+1.5)", "Nivel de IBI: 1 → 0 (-1)"]
assert cambios(partida(8, 187386, 43.1, 1), partida(8, 182686, 46.1, 1)) == ["Caja (€): 187386 → 182686 (-4700)", "Popularidad: 43.1 → 46.1 (+3)"]
assert cambios(partida(8, 1, 50, 1), partida(8, 1, 50, 1)) == []

# Un fallo de red con Telegram se reintenta en vez de tumbar el bot.
fallos = [SystemExit("corte"), SystemExit("corte")]
def telegram_falso(token, metodo, **p):
    if fallos:
        raise fallos.pop()
    return ["ok", metodo]
bot.telegram, bot.time.sleep = telegram_falso, lambda s: None
assert bot.tg("t", "getUpdates") == ["ok", "getUpdates"] and not fallos

# La alternativa de pulsar botones también pasa por la confirmación, y va a `pulsa`, no a `cmd`.
PULSA = '{"panel": ["Política", "Pleno"], "pulsa": [{"texto": "Aceptar", "en": "Polideportivo"}]}'
assert bot.separa("Lo pulso.\nORDEN: " + PULSA) == ("Lo pulso.", PULSA)
llamadas = []
real = bot.subprocess.run
bot.subprocess.run = lambda args, **k: llamadas.append(args[2]) or type("R", (), {"stdout": "ok", "stderr": "", "returncode": 0})
ejecuta_real(PULSA); ejecuta_real('{"type": "set-tax", "level": 0}')
bot.subprocess.run = real
assert llamadas == ["pulsa", "cmd"], llamadas

# probadas: marca solo las órdenes aceptadas y no toca el resto ni las ya marcadas.
doc = "| `set-tax` | `level` | ✓ |\n| `toggle-policy` | `policy` |  |\n| `repay-loan` | `loanId`, `part` |  |\n| Orden | Campos | Probada |"
assert marca(doc, {"toggle-policy"}) == doc.replace("`policy` |  |", "`policy` | ✓ |")
assert marca(doc, set()) == doc
print("ok")
