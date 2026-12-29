# civoria-cli

Lee (y, si se lo pides, maneja) tu partida de [Civoria](https://civoria.es) desde la terminal. Está pensado para que lo use un agente de IA (Claude Code o similar): el agente saca los datos con `civ.py`, los analiza y te responde dudas sobre tu situación en el juego. También funciona a mano.

Civoria no tiene API pública documentada, pero el juego habla con su servidor en JSON. `civ.py` se engancha a una ventana normal de Chromium en la que **tú** has iniciado sesión y usa esa sesión para leer esos datos.

## Modos de uso

Se puede usar de cuatro formas, de menos a más montaje; cada una añade algo a la anterior:

| Modo | Qué tienes | Qué necesita |
|---|---|---|
| **Local** | Un agente en tu terminal que lee la partida y actúa en la ventana del juego | `uv` y un navegador |
| **Local con avisos** | Lo anterior, y el agente te manda planes o resúmenes a Telegram con `tg` | Además, un bot de Telegram en `.env` |
| **Servidor** | Preguntar y actuar desde Telegram con `/cv`, sin tu equipo encendido | Además, un servidor con `deploy.sh` y una suscripción de Claude |
| **Mixto** | Local y servidor a la vez sobre la misma sesión | Lo de los dos |

El servidor nunca es del todo independiente: iniciar sesión en el juego solo se puede hacer en el modo local, y hay que repetirlo cada 30 días para renovarle la sesión.

## Requisitos

En tu equipo (Linux; en Windows y macOS debería funcionar, pero no está probado):

- [`uv`](https://docs.astral.sh/uv/), que instala Python 3.11+ y Playwright solos la primera vez (las dependencias van declaradas en la cabecera de `civ.py`). `bot.py` solo usa la biblioteca estándar.
- Para desplegar: `bash`, `ssh` y `git`.
- Chromium, Chrome o Edge. Se busca en el `PATH` y en las rutas habituales; si está en otro sitio, indícalo con `CIVORIA_BROWSER=<ruta>` en el entorno o en `.env`.
- En Windows las órdenes se escriben `uv run civ.py <orden>` en lugar de `./civ.py <orden>`.

Para el bot de Telegram, además: un servidor Debian con `sudo` y Chromium, tu propio bot de Telegram y una suscripción de Claude. Ver [Bot de Telegram](#bot-de-telegram-civoria-y-cv).

## Uso

```sh
./civ.py login     # abre la ventana y espera a que inicies sesión ahí
./civ.py snap      # guarda el estado de la partida en snapshots/<fecha>.json
```

Con el snapshot hecho, pregunta lo que quieras: Claude lo lee de ahí. La ventana tiene que seguir abierta mientras uses el resto de órdenes.

| Orden | Qué hace |
|---|---|
| `login` | Abre la ventana y espera (hasta 5 min) a que inicies sesión; si ya la tienes, vuelve al momento |
| `open` | Abre Chromium en `/jugar`, o reutiliza la ventana si ya está abierta, sin esperar |
| `snap` | Pide las rutas principales de la API y las guarda en un único JSON; refresca `yo.json` |
| `estado` | Resumen de una pantalla: popularidad, agenda, intención de voto por grupo, previsión de investidura y últimos eventos |
| `get RUTA...` | Pide rutas concretas y las imprime, p. ej. `./civ.py get /api/game` |
| `panel PESTAÑA [SUBPESTAÑA]` | Abre un panel (`panel Política Pleno`) y saca su texto. Solo pulsa pestañas, así que no puede gastar nada |
| `pulsa JSON` | Abre un panel y pulsa los botones indicados, para lo que no tiene orden conocida: `{"panel": ["Política", "Pleno"], "pulsa": [{"texto": "Aceptar", "en": "Polideportivo"}]}` |
| `ui` | Lista el texto de los botones visibles |
| `text` | Todo el texto de la pantalla actual: cuentas atrás, avisos y explicaciones que no vienen en la API |
| `click TEXTO [--en FILA]` | Pulsa el botón cuyo texto es, o empieza por, `TEXTO`. Si hay varios iguales, `--en` elige el de la fila que contiene `FILA`: `./civ.py click Reunirme --en Mayores` |
| `cmd JSON` | Envía una orden al juego (decidir, cambiar el IBI, empezar una obra…). **Gasta de verdad** y casi nunca se puede deshacer. Lista en [COMANDOS.md](COMANDOS.md). Solo funciona con la ventana abierta: el juego rechaza órdenes que no salgan de su propia web |
| `shot [FICHERO]` | Captura de pantalla (por defecto en `snapshots/`) |
| `sniff` | Graba en `snapshots/<fecha>.jsonl` lo que el juego recibe mientras juegas; Ctrl-C para parar |
| `cookie` | Imprime `CIVORIA_SESSION=...`, tu sesión, para usar `estado`, `get` y `snap` en otra máquina sin navegador |
| `tg [TEXTO]` | Te manda a Telegram `TEXTO`, o lo que le llegue por stdin. No necesita la ventana abierta |

`sniff` sirve para descubrir rutas nuevas: abre un panel o haz una acción a mano y mira qué ha pedido el juego.

## `yo.json`

`login` y `snap` escriben en `yo.json` quién eres en el juego: nombre del personaje, partido, siglas, color, ideología y pueblo. Así un agente lo sabe sin preguntártelo. No incluye tu correo ni ninguna credencial, y se reescribe en cada `snap`, de modo que no se queda viejo si cambias de partido o de pueblo.

Es JSON y no `.env` porque no son secretos ni configuración que edites tú, y porque muchos agentes tienen vetado leer ficheros `.env`.

## Telegram

`tg` envía texto plano a un chat tuyo a través de un bot propio. Configuración, una sola vez:

1. En Telegram, habla con [@BotFather](https://t.me/BotFather), envía `/newbot` y copia el token que te da.
2. Crea `.env` en esta carpeta con `TELEGRAM_BOT_TOKEN=<token>`.
3. Escribe cualquier cosa a tu bot y ejecuta `./civ.py tg hola`: te dirá el id de tu chat.
4. Añade `TELEGRAM_CHAT_ID=<id>` al `.env`.

```sh
./civ.py tg "Rueda de prensa sobre los servicios a las 02:30"
./civ.py tg < plan.txt
```

El token es una credencial: con él cualquiera puede enviar mensajes como tu bot. Por eso va en `.env`, que está en `.gitignore`. Lo que envías pasa por los servidores de Telegram. Máximo 4096 caracteres por mensaje.

## Sin navegador (servidor)

`estado`, `get` y `snap` no necesitan la ventana si `CIVORIA_SESSION` está en el entorno o en `.env`: piden los datos por HTTP con la cookie de sesión, usando solo la biblioteca estándar de Python (ni `uv` ni Playwright). El resto de órdenes siguen necesitando el navegador.

```sh
# en tu equipo, con la ventana abierta y la sesión iniciada: lleva la sesión al servidor sin mostrarla
./civ.py cookie | ssh servidor 'umask 077; cat >> ~/civoria-cli/.env'
# en el servidor
python3 civ.py estado
```

La cookie caduca a los 30 días de iniciar sesión; cuando `estado` diga que ha caducado, repite el paso. Es tu sesión completa: quien la tenga puede actuar como tú en el juego.

## Bot de Telegram: `/civoria` y `/cv`

`bot.py` escucha los mensajes de tu bot y, cuando escribes `/civoria <pregunta>` (o su alias corto, `/cv <pregunta>`), se la pasa a [Claude Code](https://code.claude.com) en modo no interactivo y te devuelve la respuesta. Solo biblioteca estándar.

- Solo atiende al chat de `TELEGRAM_CHAT_ID`; cualquier otro se ignora.
- El agente solo puede leer: ejecuta `python3 civ.py estado`, `snap` y `get`, y lee ficheros del proyecto salvo `.env` y `profile/`. No puede enviar órdenes al juego, ni a Telegram, ni editar, ni usar la red.
- Al arrancar descarta los mensajes pendientes, y atiende las preguntas de una en una.
- Solo un proceso puede leer los mensajes de un bot: no lo ejecutes en dos sitios con el mismo token.

El modelo es el que Claude Code use por defecto. Para elegir otro, pon `CIVORIA_MODEL=opus` (o `sonnet`, `haiku`, o un identificador completo) en tu `.env` y despliega con `--env`.

Para **actuar**, pídeselo con palabras («/cv baja el IBI»). El agente no lo hace: propone la orden, el bot te la enseña tal cual y la envía él mismo solo si contestas `/cv si` en los 10 minutos siguientes. Cualquier otro mensaje descarta la propuesta.

```
tú:   /cv planta cara con los alcaldes
bot:  Elegiría «Plantarte con los alcaldes»: +4 de popularidad, gratis.
      Propuesta: {"type": "resolve-decision", "event": "mayors-front@1125", "option": 0}
      Responde /cv si para enviarla. Gasta de verdad y no se puede deshacer.
tú:   /cv si
bot:  Frente de alcaldes: Plantarte con los alcaldes
      Hecho. Día 1143 · popularidad 47.1 · agenda 8 · caja 187386 €
```

El juego solo acepta órdenes enviadas desde su propia web, así que, si no hay una ventana del juego abierta en esa máquina, para cada una se abre un Chromium sin ventana durante unos segundos y se cierra. Las consultas normales no abren navegador.

El agente compone las órdenes a partir de [COMANDOS.md](COMANDOS.md), que no está verificado del todo: revisa la propuesta antes de decir que sí.

Lo que no viene en los datos de la partida (qué dice cada opción, cuánto cuesta, cuánto falta) lo lee el agente con `panel`, que abre el juego entero en ese Chromium sin ventana; tarda bastante más. Y si lo que pides no tiene orden conocida, propone pulsar los botones del panel (`pulsa`), con la misma confirmación:

```
bot:  Propuesta: {"panel": ["Política", "Pleno"], "pulsa": [{"texto": "Aceptar", "en": "Polideportivo"}]}
      Responde /cv si para enviarla. Gasta de verdad y no se puede deshacer.
```

### Despliegue

Desde cero, para otra persona:

1. Haz un fork del repositorio (o clónalo y súbelo al tuyo): `deploy.sh` despliega lo que haya en el remoto `origin`, que tiene que ser público o legible desde el servidor.
2. Crea tu bot de Telegram y tu `.env` como en [Telegram](#telegram).
3. Abre el juego e inicia sesión: `./civ.py login`.
4. Despliega: `./deploy.sh servidor --env`.
5. Dale a Claude Code su credencial en el servidor (más abajo) y vuelve a ejecutar `./deploy.sh servidor`.
6. Escribe `/cv` a tu bot.

`deploy.sh` es un script de Bash que usa `ssh`: en Windows ejecútalo desde WSL o Git Bash. El servidor tiene que ser Debian (o derivada) con systemd, `sudo`, `git`, `curl`, Python 3.11 o posterior con `python3-venv`, y `chromium` (`sudo apt install git curl python3-venv chromium`). `deploy.sh` lo comprueba y se para si falta algo; lo demás (Claude Code y Playwright) lo instala él; se despliega igual la primera vez que tras un cambio:

```sh
./deploy.sh servidor --env   # primera vez, y cuando caduque la cookie (con la ventana del juego abierta)
./deploy.sh servidor         # tras subir cambios: trae el código de GitHub y reinicia el bot
```

Crea el usuario `civoria` (sin `sudo`), clona el repositorio en `/opt/civoria/civoria-cli`, instala Claude Code y un entorno virtual con Playwright para ese usuario, instala el servicio `civoria-bot.service` y lo reinicia. Con `--env` escribe además el `.env` del servidor con tu Telegram y tu sesión del juego. Se puede ejecutar las veces que haga falta.

Lo único que hay que hacer a mano, una vez al año, es darle a Claude Code su credencial. En tu equipo, `claude setup-token` genera un token; guárdalo en el servidor sin que se vea al pegarlo:

```sh
ssh -t servidor 'read -rsp "Token: " T && echo && echo "CLAUDE_CODE_OAUTH_TOKEN=$T" | sudo install -m 600 /dev/stdin /etc/default/civoria-bot.env'
./deploy.sh servidor
```

Para ver qué hace: `ssh servidor journalctl -u civoria-bot -n 30`. El registro guarda cada pregunta y cada respuesta.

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

No es una API oficial: puede cambiar sin aviso. Si `snap` falla con un HTTP 404, vuelve a mirar con `sniff`.

## Cómo funciona

- `login` y `open` lanzan el navegador como navegador normal, con perfil propio en `profile/` y el puerto de depuración 9222 abierto. El usuario, la contraseña y el captcha los tecleas tú en la ventana (`login` solo espera a que termines); la sesión queda guardada en ese perfil.
- El resto de órdenes se conectan a esa ventana por CDP (Playwright `connect_over_cdp`) y hacen `fetch` desde dentro de la página, así que usan tu sesión sin sacarla del navegador.
- `click` lista los botones, exige que coincida exactamente uno y vuelve a comprobar su texto justo antes de pulsar. Si hay varios iguales no pulsa ninguno: enseña la fila de cada uno para que elijas con `--en`.
- En un servidor no hay ventana: `cookie` exporta la sesión, y con ella `estado`, `get` y `snap` leen por HTTP sin navegador. El juego no acepta órdenes que no salgan de su web, así que `cmd` abre allí un Chromium sin ventana, carga una página ligera del sitio, envía la orden desde ella y lo cierra.
- El bot separa leer de actuar: el agente solo tiene permiso para leer y, si hay que hacer algo, escribe la orden; es `bot.py` quien la envía, y solo después de tu `/cv si`.

## Privacidad

- `profile/` contiene tu sesión iniciada, `snapshots/` los datos de tu cuenta y `yo.json` tu personaje. Están en `.gitignore`: no los subas ni los compartas.
- `.env` lleva el token de tu bot de Telegram y, en el servidor, también `CIVORIA_SESSION`, que es tu sesión completa del juego: quien la tenga puede actuar como tú. `deploy.sh` lo deja legible solo por el usuario `civoria`.
- `sniff` no guarda lo que se envía a rutas `/auth/` (ahí va la contraseña).
- Mientras la ventana está abierta, cualquier programa de tu equipo puede manejarla por el puerto 9222. Ciérrala cuando no la uses.
- Con el bot, tus preguntas y los datos de tu partida pasan por Telegram y por Claude.

## Límites

- **Pestañas:** `panel` y `pulsa` localizan las pestañas por las clases `nav.cmdbar` y `.sheet__tabs` de la web; si el juego las cambia, hay que actualizarlas en `civ.py`.
- **Mapa 3D:** es un `canvas`; colocar edificios pinchando en el terreno no está soportado.
- **Puerto fijo:** 9222. Si ya tienes otro Chromium en depuración, cambia `PUERTO` en `civ.py`.
- **Sin refresco automático:** cada consulta con datos nuevos pide un `snap` nuevo.
- **Windows y macOS:** sin probar. El servidor del bot solo está pensado para Debian con systemd.
- **Órdenes sin verificar:** de [COMANDOS.md](COMANDOS.md) solo se han probado `resolve-decision` y `set-tax`.
- **La sesión caduca** a los 30 días: hay que volver a entrar y repetir `./deploy.sh servidor --env`.

## Uso responsable

Las normas de Civoria no mencionan la automatización, pero su `robots.txt` excluye `/jugar` para rastreadores y es un juego contra otras personas. Esto está pensado para consultar tu propia cuenta de forma puntual y para acciones sueltas que tú decides, no para un bot que juegue solo ni para sondear el servidor en bucle. La cuenta que se arriesga es la tuya.

## Licencia

[MIT](LICENSE). Proyecto no oficial, sin relación con Civoria ni con sus autores.
