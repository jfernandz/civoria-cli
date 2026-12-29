# Plan

Ideas acordadas y aún sin hacer. Lo hecho se borra de aquí.

## Dos bots de Telegram: avisos y juego

**Para qué.** Vigilar la partida y a la oposición genera avisos; jugar genera conversación. Mezclados en un solo chat, los avisos se pierden entre preguntas y respuestas.

- **Bot de avisos** (el actual, `TELEGRAM_BOT_TOKEN`): solo envía. Movimientos de la partida y de la oposición.
- **Bot de juego** (nuevo, p. ej. `CIVORIA_BOT_TOKEN`): `/cv` para preguntar y actuar.
- **Con uno solo sigue funcionando:** si el token del bot de juego no está definido, `bot.py` usa el de avisos, como ahora.

**El bot de juego ve los avisos.** Quien vigila apunta cada aviso enviado en un fichero de ejecución (`alertas.jsonl`, privado, fuera de git) y `bot.py` le pasa los últimos al agente junto con las notas y la conversación reciente. Así «¿qué hago con lo que acaba de hacer Aroa?» tiene contexto. Mejor un fichero propio que leer los registros de systemd.

**Nivel de detalle configurable** (p. ej. `CIVORIA_AVISOS`):

- `0`: nada.
- `1`: lo que pide actuar o va contra ti: decisión nueva, iniciativa o moción registrada, réplica o expediente de la oposición, respuesta de una ayuda, plazo que vence pronto.
- `2`: además, cualquier evento nuevo de la partida y cambios de encuesta.

**Cómo vigilar.** Una orden `civ.py vigila` que lee `/api/game` una vez, compara con lo último visto (fichero de estado) y avisa de lo nuevo; la lanza un temporizador de systemd, no un bucle propio.

**Estado (29-12-2026).** Hecho: `bot.py` usa `CIVORIA_BOT_TOKEN` si existe y, si no, el de avisos. Falta todo lo demás: `civ.py vigila`, `alertas.jsonl`, el nivel de detalle y pasar los avisos al agente. Antes de escribirlo, confirmar con el usuario el cambio de la norma de no sondear y la frecuencia (propuesta: una consulta cada 30 minutos).

**Pendiente de decidir antes de hacerlo:**

- Vigilar es sondear la API periódicamente, y hoy `AGENTS.md` y el README dicen que no se hace. Hay que cambiar esa norma a propósito y fijar una frecuencia prudente (p. ej. cada 15-30 minutos, una sola petición).
- Qué se ve de la oposición: solo lo que la API enseña a tu cuenta (eventos, iniciativas del pleno, desgaste, encuestas), no sus planes.
- El bot de avisos comparte token con el monitor de temperatura de la Pi: separar el de juego evita además que los dos compitan por leer mensajes si algún día el otro también escucha.
