# civoria-cli

Herramienta para consultar la partida de Civoria del usuario. Detalles en `README.md`.

- Para una duda rápida, `./civ.py estado`. Para un análisis: `./civ.py snap` y lee el JSON que imprime. No respondas con un snapshot viejo sin decirlo.
- Quién es el usuario en el juego (personaje, partido, pueblo) está en `yo.json`; lo refrescan `login` y `snap`.
- Si dice que no hay ventana abierta: `./civ.py login` (en segundo plano: espera hasta 5 min) y pide al usuario que inicie sesión en la ventana. Las credenciales nunca las tecleas ni las guardas tú.
- Los snapshots son grandes (~100 KB): extrae con `python3`/`jq` lo que necesites en vez de leer el fichero entero.
- Las esperas («en 4 h 12 min») y si «los datos te dan la razón» no están en la API: abre el panel con `click` y léelo con `./civ.py text`.
- `get`, `snap`, `estado`, `panel`, `ui`, `text` y `shot` solo leen (`./civ.py panel Política Pleno` abre el panel y saca su texto). Antes de un `click`, un `pulsa` o un `cmd` que gaste algo o no se pueda deshacer, di qué vas a pulsar y espera el visto bueno.
- `./civ.py tg` manda texto plano (sin Markdown) al Telegram del usuario. Úsalo solo cuando lo pida; no leas ni imprimas `.env`.
- Sin ventana pero con `CIVORIA_SESSION` (servidor), `estado`, `get` y `snap` funcionan como `python3 civ.py ...`; el resto de órdenes no.
- Nada de bucles que jueguen solos ni de sondear la API periódicamente.
- `profile/` y `snapshots/` son datos privados del usuario: no los copies fuera del proyecto ni los envíes a ningún servicio.
