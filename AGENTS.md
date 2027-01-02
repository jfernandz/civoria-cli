# civoria-cli

Herramienta para consultar la partida de Civoria del usuario. Detalles en `README.md`.

- Para una duda rápida, `./civ.py estado`. Para un análisis: `./civ.py snap` y lee el JSON que imprime. No respondas con un snapshot viejo sin decirlo.
- `JUEGO.md` recoge las reglas del juego ya averiguadas (agenda, obras, ayudas, pactos, pleno): míralo antes de ir a buscarlas, y añade ahí lo nuevo que se confirme. Si no está ahí, busca con grep en `guia/` (copia de la guía oficial; `./civ.py guia` la baja, `vigila` la renueva una vez al día) antes de deducirlo; no consultes la web del juego para eso.
- Si existe `reglas.md`, léelo también: son reglas que el bot ha descubierto jugando, sin revisar. Las que se confirmen, pásalas a `JUEGO.md` y quítalas de ahí (en el servidor, que es donde manda).
- Decisiones pendientes: `./civ.py decision` enseña las opciones sin elegir; se resuelven con `cmd` y `resolve-decision`.
- Si existe `notas.md`, léelo antes de aconsejar: es la memoria compartida con el bot de Telegram (orientación, prioridades y planes del usuario). Lo nuevo que diga y sea duradero, añádelo ahí como una línea `- ...`.
- Quién es el usuario en el juego (personaje, partido, pueblo) está en `yo.json`; lo refrescan `login` y `snap`.
- Si dice que no hay ventana abierta: `./civ.py login` (en segundo plano: espera hasta 5 min) y pide al usuario que inicie sesión en la ventana. Las credenciales nunca las tecleas ni las guardas tú.
- Los snapshots son grandes (~100 KB): extrae con `python3`/`jq` lo que necesites en vez de leer el fichero entero.
- Las opciones, costes, esperas («en 4 h 12 min») y si «los datos te dan la razón» no están en la API: léelos con `./civ.py panel PESTAÑA [SUBPESTAÑA]`, p. ej. `panel Política Pleno`; varios de una vez separados por `/`. `panel Diputación`, `panel Prensa` y `panel Carrera` entran en esas pantallas.
- Para ver adónde lleva un botón o leer un diálogo o formulario sin riesgo: `./civ.py explora '{"panel": [...], "pulsa": [...]}'` (mismos pasos que `pulsa`, con los envíos al servidor cortados).
- `get`, `snap`, `estado`, `panel`, `decision`, `explora`, `ui`, `text` y `shot` solo leen. Para actuar, `cmd` si la orden está en `COMANDOS.md`; si no, `pulsa`. Antes de un `click`, un `pulsa` o un `cmd` que gaste algo o no se pueda deshacer, di qué vas a pulsar y espera el visto bueno.
- `./civ.py tg` manda texto plano (sin Markdown) al Telegram del usuario. Úsalo solo cuando lo pida; no leas ni imprimas `.env`. Excepción: si cambias a mano lo que el bot tiene en el servidor (notas, reglas, lo programado), avísalo allí con `python3 civ.py tg '🛠 Cambio manual: …'` (como el usuario `civoria`): le llega al usuario y el agente del bot lo ve entre los avisos recientes.
- Sin ventana pero con `CIVORIA_SESSION` (servidor), `estado`, `get` y `snap` funcionan como `python3 civ.py ...` sin navegador; `cmd` y `pulsa` abren uno sin ventana mientras duran; `panel` y `decision` lo dejan abierto 5 minutos para las lecturas siguientes.
- Nada de bucles que jueguen solos ni de sondear la API. La única excepción es el modo `auto` del bot (`/modo auto`; por defecto está en `propone`): una lista blanca corta que comprueba `segura` en `bot.py`; no la amplíes sin que el usuario lo pida. La única lectura periódica es `vigila` (partida y prensa, cada 30 min, desde el temporizador del servidor); no añadas otras ni subas la frecuencia sin que el usuario lo pida.
- `profile/` y `snapshots/` son datos privados del usuario: no los copies fuera del proyecto ni los envíes a ningún servicio.
