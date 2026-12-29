"""Comprobaciones de bot.py que no necesitan red: python3 test_bot.py"""
from bot import pregunta_de

assert pregunta_de("/cv ¿cuánta agenda tengo?") == "¿cuánta agenda tengo?"
assert pregunta_de("/civoria  hola ") == "hola"
assert pregunta_de("/cv@mi_bot hola") == "hola"
assert pregunta_de("/cv") == "¿Cómo va mi partida?"
assert pregunta_de("/cvx hola") is None          # otro comando que empieza igual
assert pregunta_de("hola /cv") is None           # no es una orden
assert pregunta_de("/start") is None
print("ok")
