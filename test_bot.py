"""Comprobaciones de bot.py que no necesitan red: python3 test_bot.py"""
import bot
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
bot.ejecuta = lambda orden: enviadas.append(orden) or "Hecho."
bot.responde = lambda p: 'Propongo bajarlo.\nORDEN: {"type": "set-tax", "level": 0}' if "baja" in p else "Tienes 8 puntos."
r, pend = atiende("baja el IBI", None, 1000)
assert "Propuesta:" in r and pend and not enviadas
assert atiende("sí", pend, 1000 + bot.CADUCA + 1) == ("No hay ninguna propuesta pendiente (caducan a los 10 minutos).", None) and not enviadas
assert atiende("si", None, 1000)[1] is None and not enviadas          # «sí» sin propuesta
r, pend2 = atiende("¿cuánta agenda tengo?", pend, 1001)                 # otra pregunta la descarta
assert pend2 is None and not enviadas
assert atiende("Sí.", pend, 1005) == ("Hecho.", None) and enviadas == ['{"type": "set-tax", "level": 0}']
print("ok")
