# civoria-cli

Lee (y, si se lo pides, maneja) tu partida de [Civoria](https://civoria.es) desde la terminal o desde Telegram. Está pensado para que lo use un agente de IA (Claude Code o similar): el agente saca los datos con `civ.py`, los analiza y te responde dudas sobre tu situación en el juego. También funciona a mano.

Civoria no tiene API pública documentada, pero el juego habla con su servidor en JSON. `civ.py` usa una sesión que **tú** has iniciado en una ventana normal del navegador.

## Modos de uso

De menos a más montaje; cada uno añade algo al anterior:

| Modo | Qué tienes | Qué necesita |
|---|---|---|
| **Local** | Un agente en tu terminal que lee la partida y actúa en la ventana del juego | `uv` y un navegador |
| **Local con avisos** | Lo anterior, y el agente te manda planes o resúmenes a Telegram con `tg` | Además, un bot de Telegram en `.env` |
| **Servidor** | Preguntar y actuar desde Telegram con `/cv`, sin tu equipo encendido | Además, un servidor con `deploy.sh` y una suscripción de Claude |
| **Mixto** | Local y servidor a la vez sobre la misma sesión | Lo de los dos |

El servidor nunca es del todo independiente: iniciar sesión solo se puede hacer en local, y hay que repetirlo cada 30 días para renovarle la sesión.

## Requisitos

En tu equipo (Linux; en Windows y macOS debería funcionar, pero no está probado):

- [`uv`](https://docs.astral.sh/uv/), que instala Python 3.11+ y Playwright solos la primera vez (van declarados en la cabecera de `civ.py`). En Windows las órdenes se escriben `uv run civ.py <orden>` en lugar de `./civ.py <orden>`.
- Chromium, Chrome o Edge. Se busca en el `PATH` y en las rutas habituales; si está en otro sitio, indícalo con `CIVORIA_BROWSER=<ruta>` en el entorno o en `.env`.
- Para desplegar el bot: `bash`, `ssh` y `git` (en Windows, WSL o Git Bash).

En el servidor del bot: Debian o derivada con systemd, `sudo`, `git`, `curl`, Python 3.11+ con `python3-venv` y `chromium` (`sudo apt install git curl python3-venv chromium`). `deploy.sh` lo comprueba y se para si falta algo; Claude Code y Playwright los instala él.

## Uso

```sh
./civ.py login     # abre la ventana y espera a que inicies sesión ahí
./civ.py estado    # resumen de la partida
```

Después, pregunta lo que quieras a tu agente. La ventana tiene que seguir abierta. Las instrucciones para el agente están en `AGENTS.md` (lo leen Codex y otros; `CLAUDE.md` lo incluye para Claude Code).

| Orden | Qué hace |
|---|---|
| **Sesión** | |
| `login` | Abre la ventana y espera (hasta 5 min) a que inicies sesión; escribe `yo.json` |
| `open` | Abre la ventana en `/jugar`, o reutiliza la que haya, sin esperar |
| `cookie` | Imprime `CIVORIA_SESSION=...`, tu sesión, para usarla en otra máquina |
| **Leer** | |
| `vigila` | Lee la partida una vez y avisa por Telegram (bot de avisos) de lo nuevo: decisiones, iniciativas del pleno, respuestas pendientes y prensa del pueblo. En el servidor la lanza un temporizador cada 30 min; `CIVORIA_AVISOS` regula el detalle: 0 nada; 1 lo que pide actuar y la prensa de portada; 2 además prensa secundaria y encuesta; 3 todo |
| `estado` | Resumen de una pantalla: popularidad, agenda, intención de voto, previsión de investidura y últimos eventos |
| `snap` | Guarda las rutas principales de la API en `snapshots/<fecha>.json`; refresca `yo.json` |
| `get RUTA...` | Pide rutas concretas y las imprime, p. ej. `./civ.py get /api/game` |
| `panel PESTAÑA [SUBPESTAÑA]` | Abre un panel (`panel Política Pleno`) y saca su texto: opciones, costes y esperas que no vienen en la API. Solo pulsa pestañas, así que no puede gastar nada. Varios de una vez: `panel Hoy / Pueblo Cuentas`. También entra en tres pantallas interiores: `Diputación`, `Prensa` y `Carrera` |
| `decision` | Enseña las decisiones pendientes con sus opciones numeradas, sin elegir ninguna |
| **Actuar** (gasta de verdad y casi nunca se puede deshacer) | |
| `cmd JSON` | Envía una orden al juego: decidir, cambiar el IBI, empezar una obra… Lista en [COMANDOS.md](COMANDOS.md). Dice qué ha cambiado |
| `explora JSON` | Como `pulsa`, pero con todos los envíos al servidor cortados mientras dura: pulsa lo que sea para ver adónde lleva, abre diálogos y lee formularios sin poder cambiar nada. Avisa si un botón intentó actuar |
| `puerta JSON` | Apunta una pantalla interior nueva para `panel`: `{"puerta": "mapa", "panel": ["Más"], "boton": "Mapa"}`. Ese botón se pulsará sin preguntar al leerla, así que solo vale para botones que abren |
| `pulsa JSON` | Para lo que no tiene orden conocida: abre un panel y pulsa botones. `{"panel": ["Política", "Pleno"], "pulsa": [{"texto": "Aceptar", "en": "Polideportivo"}]}`; `en` elige entre botones repetidos por un texto de su fila; en formularios, `{"elige": "Polideportivo"}` marca esa opción de un desplegable o casilla |
| **Explorar** (sobre la pantalla que haya en la ventana) | |
| `ui`, `text`, `shot [FICHERO]` | Botones visibles, todo el texto, o una captura |
| `click TEXTO [--en FILA]` | Pulsa un botón de la pantalla actual |
| `sniff` | Graba en `snapshots/<fecha>.jsonl` lo que el juego envía y recibe mientras juegas; Ctrl-C para parar. Sirve para descubrir rutas y órdenes nuevas |
| **Avisos** | |
| `probadas` | Marca en `COMANDOS.md` las órdenes que el juego ha aceptado (`verificadas.jsonl`, y lo que llegue por stdin, p. ej. el del servidor) |
| `tg [TEXTO]` | Te manda a Telegram `TEXTO`, o lo que le llegue por stdin. No necesita la ventana |

`login` y `snap` escriben en `yo.json` quién eres en el juego (personaje, partido, pueblo), para que un agente lo sepa sin preguntártelo. No lleva tu correo ni credenciales.

## Telegram

`tg` envía texto plano (máximo 4096 caracteres) a un chat tuyo a través de un bot propio. Configuración, una sola vez:

1. En Telegram, habla con [@BotFather](https://t.me/BotFather), envía `/newbot` y copia el token que te da.
2. Crea `.env` en esta carpeta con `TELEGRAM_BOT_TOKEN=<token>`. [`.env.example`](.env.example) lista todas las variables que existen.
3. Escribe cualquier cosa a tu bot y ejecuta `./civ.py tg hola`: te dirá el id de tu chat.
4. Añade `TELEGRAM_CHAT_ID=<id>` al `.env`.

```sh
./civ.py tg "Rueda de prensa sobre los servicios a las 02:30"
./civ.py tg < plan.txt
```

## Bot de Telegram: `/civoria` y `/cv`

`bot.py` escucha los mensajes de tu bot y, cuando escribes `/cv <pregunta>` (o `/civoria <pregunta>`), se la pasa a [Claude Code](https://code.claude.com) en modo no interactivo y te devuelve la respuesta.

- **Dos bots, si quieres.** Con `CIVORIA_BOT_TOKEN` (un segundo bot de @BotFather; ábrelo y pulsa Iniciar) el juego va por ese y `TELEGRAM_BOT_TOKEN` queda solo para avisos (`tg`). En el chat del bot de juego no hace falta escribir `/cv` delante. Sin esa variable, todo va por el mismo bot.
- Solo atiende al chat de `TELEGRAM_CHAT_ID`, de una pregunta en una. Al arrancar descarta los mensajes pendientes.
- Puede proponer varias órdenes seguidas (hasta 6) para confirmarlas de una vez; se envían en orden y se para en la primera que falle.
- La propuesta pendiente y la conversación reciente sobreviven a un reinicio del bot.
- Puedes mandarle una captura de pantalla, con o sin texto: el agente la mira y se borra al contestar.
- Los mensajes llevan un formato mínimo (negrita, código y la propuesta en bloque copiable); si Telegram lo rechaza, salen en texto plano.
- El chat del juego (texto libre de otros jugadores) no se le pasa al agente.
- El agente solo puede leer: `estado`, `snap`, `get`, `panel`, `decision` y `explora` (pulsar con los envíos cortados), y los ficheros del proyecto salvo `.env` y `profile/`. No puede enviar órdenes al juego ni a Telegram, ni editar, ni usar la red.
- El modelo es el que Claude Code use por defecto. Para elegir otro, pon `CIVORIA_CLAUDE_MODEL=opus` (o `sonnet`, `haiku`, o un identificador completo) en tu `.env` y despliega con `--env`.
- Solo un proceso puede leer los mensajes de un bot: no lo ejecutes en dos sitios con el mismo token.

**Lo que sabe del juego.** El bot le da al agente en cada pregunta [JUEGO.md](JUEGO.md), las reglas ya averiguadas, para que no tenga que abrir el juego a buscarlas. Una respuesta que necesite leer paneles puede tardar varios minutos (el límite son 15); mientras, verás «escribiendo…».

**Memoria.** El agente arranca de cero en cada pregunta, así que el bot le da dos cosas: los intercambios de la última hora (hasta cinco) y las notas de `notas.md`, que no caducan. Las notas se añaden con `/cv recuerda <texto>` o las propone el propio agente cuando le cuentas algo duradero (tu orientación, tus planes); en ambos casos las escribe el programa y te lo dice. `/cv notas` las lista y `/cv olvida N` borra una. `notas.md` es privado (no va a git) y `deploy.sh` trae al equipo la copia del servidor, para que un agente local trabaje con lo mismo.

Para **actuar**, pídeselo con palabras. El agente no lo hace: propone la orden, el bot te la enseña tal cual y la envía él mismo solo si pulsas el botón «Enviar» que acompaña a la propuesta, en los 30 minutos siguientes. Lo que escribas, aunque sea «sí», es conversación y nunca envía nada. Cualquier otro mensaje descarta la propuesta.

```
tú:   /cv baja el IBI un nivel
bot:  Lo bajaría del nivel 1 al 0: cuesta 1 punto de agenda y entra menos dinero cada mes.
      Propuesta: {"type": "set-tax", "level": 0}
      Pulsa «Enviar» para mandarla. Gasta de verdad y no se puede deshacer.
      [✅ Enviar] [✖ Cancelar]
tú:   (pulsas Enviar)
bot:  Hecho.
      Baja el impuesto municipal
      Agenda: 8 → 7 (-1)
      Popularidad: 53.4 → 54.9 (+1.5)
      Nivel de IBI: 1 → 0 (-1)
```

Si lo que pides no tiene orden conocida en [COMANDOS.md](COMANDOS.md), el agente lee el panel y propone pulsar sus botones, con la misma confirmación:

```
bot:  Propuesta: {"panel": ["Política", "Pleno"], "pulsa": [{"texto": "Aceptar", "en": "Polideportivo"}]}
```

Revisa siempre la propuesta antes de decir que sí: la mayoría de las órdenes están sin probar.

### Despliegue

1. Haz un fork del repositorio (o clónalo y súbelo al tuyo): `deploy.sh` despliega lo que haya en el remoto `origin`, que tiene que ser legible desde el servidor.
2. Crea tu bot de Telegram y tu `.env` como en [Telegram](#telegram).
3. Abre el juego e inicia sesión: `./civ.py login`.
4. Despliega: `./deploy.sh servidor --env`.
5. Dale a Claude Code su credencial (una vez al año). En tu equipo, `claude setup-token` genera un token; guárdalo en el servidor sin que se vea al pegarlo y vuelve a desplegar:

   ```sh
   ssh -t servidor 'read -rsp "Token: " T && echo && echo "CLAUDE_CODE_OAUTH_TOKEN=$T" | sudo install -m 600 /dev/stdin /etc/default/civoria-bot.env'
   ./deploy.sh servidor
   ```
6. Escribe `/cv` a tu bot.

Después:

```sh
./deploy.sh servidor         # tras subir cambios: trae el código y reinicia el bot
./deploy.sh servidor --env   # cuando caduque la sesión (con la ventana del juego abierta) o cambies el .env
```

`deploy.sh` crea el usuario `civoria` (sin `sudo`), clona el repositorio en `/opt/civoria/civoria-cli`, instala Claude Code y un entorno virtual con Playwright, y deja el servicio `civoria-bot` en marcha. Se puede ejecutar las veces que haga falta. El registro, con cada pregunta y respuesta: `ssh servidor journalctl -u civoria-bot -n 30`.

### Con Codex en vez de Claude

Pon `CIVORIA_AGENT=codex` en tu `.env` (y, si quieres, `CIVORIA_CODEX_MODEL`). En el servidor tienes que instalar Codex e iniciar sesión tú como usuario `civoria` (`codex login --device-auth`); `deploy.sh` solo avisa si falta. Probado en local, no en un servidor.

Con Codex **el agente tiene más libertad**. A Claude Code se le puede limitar a una lista de órdenes de solo lectura; a Codex no: sus reglas (`.rules`) solo prohíben órdenes concretas, se esquivan llamando a `civ.py` de otra forma y, en la prueba hecha con Codex 0.180, ni siquiera bloquearon la orden prohibida. Puede leer `.env` y ejecutar `civ.py cmd`, `pulsa` o `tg` por su cuenta, así que el `/cv si` deja de ser una garantía y pasa a depender de que obedezca sus instrucciones.

## Rutas conocidas de la API

Todas son `GET` y devuelven JSON. Las marcadas con ✓ entran en `snap`.

| Ruta | Contenido |
|---|---|
| ✓ `/api/game` | Estado del pueblo: caja, préstamos, proyectos, cola de obra, electorado, pleno y encuesta, decisión pendiente |
| ✓ `/api/sync` | Partida guardada (estado completo) |
| ✓ `/api/nation`, `/api/nation/me` | Gobierno nacional, crisis, leyes; tu papel en él |
| ✓ `/api/elections` | Próximas elecciones, resultados y carrera |
| ✓ `/api/season` | Pase de temporada: XP, retos, racha |
| ✓ `/api/facts?town=<slug>` | Hechos recientes del pueblo y nombres de las listas |
| ✓ `/api/chat?unread=1` | Mensajes sin leer |
| `/api/world/neighbours?slugs=a,b,c` | Pueblos vecinos con jugador |
| `/api/parties/board?latest=1` | Último aviso del tablón del partido |
| `/api/loteria/mio` | Tu décimo del sorteo |
| `/api/me`, `/api/version` | Sesión y versión del juego |

No es una API oficial: puede cambiar sin aviso.

## Cómo funciona

- **Con ventana:** `login` y `open` lanzan el navegador como navegador normal, con perfil propio en `profile/` y el puerto de depuración 9222 abierto; el usuario, la contraseña y el captcha los tecleas tú. El resto de órdenes se conectan a esa ventana (Playwright `connect_over_cdp`) y piden los datos desde dentro de la página, sin sacar tu sesión del navegador.
- **Sin ventana:** con `CIVORIA_SESSION` en el entorno o en `.env`, `estado`, `get` y `snap` leen por HTTP solo con la biblioteca estándar de Python. El juego no acepta órdenes que no salgan de su web, así que `cmd`, `panel`, `decision` y `pulsa` abren un Chromium sin ventana: unos segundos para `cmd` (una página ligera) y cerca de un minuto para los demás (el juego entero). Para no repetir esa espera, tras `panel` o `decision` se queda abierto y se reutiliza hasta pasar 5 minutos sin uso; una orden (`cmd`, `pulsa`) lo cierra, porque lo que tenía en pantalla deja de valer. El texto de cada panel leído se guarda (`.paneles.json`) y se devuelve sin abrir nada mientras la partida no cambie y no pasen 10 minutos; tras cada orden, el bot relee en segundo plano los paneles habituales para que la pregunta siguiente los encuentre hechos; si preguntas antes de que acabe, recibe los anteriores con el aviso de que son de antes de esa orden.
- **Pulsar:** tiene que coincidir exactamente un botón, y se vuelve a comprobar su texto justo antes de pulsar. Si hay varios iguales no se pulsa ninguno: hay que elegir por su fila.

## Privacidad

- `profile/` contiene tu sesión iniciada, `snapshots/` los datos de tu cuenta y `yo.json` tu personaje. Están en `.gitignore`: no los subas ni los compartas.
- `.env` lleva el token de tu bot (con él cualquiera puede enviar mensajes como tu bot) y, en el servidor, `CIVORIA_SESSION`: quien la tenga puede actuar como tú en el juego. `deploy.sh` lo deja legible solo por el usuario `civoria`.
- `sniff` no guarda lo que se envía a rutas `/auth/` (ahí va la contraseña).
- Mientras la ventana está abierta, cualquier programa de tu equipo puede manejarla por el puerto 9222. Ciérrala cuando no la uses.
- Con el bot, tus preguntas, tus notas y los datos de tu partida pasan por Telegram y por Claude (o Codex).

## Límites

- **Pestañas:** `panel` y `pulsa` las localizan por las clases `nav.cmdbar` y `.sheet__tabs` de la web; si el juego las cambia, hay que actualizarlas en `civ.py`.
- **Mapa 3D:** colocar edificios pinchando en el terreno no está soportado.
- **Puerto fijo:** 9222. Si ya tienes otro Chromium en depuración, cambia `PUERTO` en `civ.py`.
- **Windows y macOS:** sin probar. El servidor del bot solo está pensado para Debian con systemd.

## Si algo falla

- **«No hay ventana abierta»:** `./civ.py login`.
- **«La sesión guardada ha caducado»** (cada 30 días): inicia sesión con `./civ.py login` y repite `./deploy.sh servidor --env`.
- **El bot no contesta:** `ssh servidor journalctl -u civoria-bot -n 30`. Un reinicio (un redespliegue) conserva la propuesta pendiente y atiende después los mensajes que llegaron mientras tanto; solo se pierde la respuesta que estuviera preparando en ese momento.
- **El bot tarda un minuto o más:** ha tenido que leer un panel, y la primera lectura abre el juego entero en el servidor. El navegador se queda abierto 5 minutos sin uso, así que las siguientes tardan segundos. Si lo que buscaba es una regla del juego, anótala en `JUEGO.md` y no volverá a buscarla.
- **«Orden no válida»:** el juego no ha cambiado nada; la orden o sus valores no son los de [COMANDOS.md](COMANDOS.md). Pídele que lo haga pulsando el botón.
- **Codex no arranca:** comprueba que `CIVORIA_CODEX_MODEL` sea un modelo suyo y que el usuario `civoria` tenga sesión iniciada.
- **`snap` da un 404:** el juego ha cambiado una ruta; mira cuál usa ahora con `sniff`.

## Uso responsable

Las normas de Civoria no mencionan la automatización, pero su `robots.txt` excluye `/jugar` para rastreadores y es un juego contra otras personas. Esto está pensado para consultar tu propia cuenta de forma puntual y para acciones sueltas que tú decides, no para un bot que juegue solo ni para sondear el servidor en bucle. La única lectura periódica es `vigila`: la partida y su prensa, cada 30 minutos. La cuenta que se arriesga es la tuya.

## Licencia

[MIT](LICENSE). Proyecto no oficial, sin relación con Civoria ni con sus autores.
