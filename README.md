# civoria-cli

Lee (y, si se lo pides, maneja) tu partida de [Civoria](https://civoria.es) desde la terminal. Está pensado para que lo use un agente de IA (Claude Code o similar): el agente saca los datos con `civ.py`, los analiza y te responde dudas sobre tu situación en el juego. También funciona a mano.

Civoria no tiene API pública documentada, pero el juego habla con su servidor en JSON. `civ.py` se engancha a una ventana normal de Chromium en la que **tú** has iniciado sesión y usa esa sesión para leer esos datos.

## Requisitos

- [`uv`](https://docs.astral.sh/uv/) (instala Playwright solo, la primera vez)
- `chromium` en el `PATH`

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
| `ui` | Lista el texto de los botones visibles |
| `text` | Todo el texto de la pantalla actual: cuentas atrás, avisos y explicaciones que no vienen en la API |
| `click TEXTO [--en FILA]` | Pulsa el botón cuyo texto es, o empieza por, `TEXTO`. Si hay varios iguales, `--en` elige el de la fila que contiene `FILA`: `./civ.py click Reunirme --en Mayores` |
| `shot [FICHERO]` | Captura de pantalla (por defecto en `snapshots/`) |
| `sniff` | Graba en `snapshots/<fecha>.jsonl` lo que el juego recibe mientras juegas; Ctrl-C para parar |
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

- `login` y `open` lanzan Chromium como navegador normal, con perfil propio en `profile/` y el puerto de depuración 9222 abierto. El usuario, la contraseña y el captcha los tecleas tú en la ventana (`login` solo espera a que termines); la sesión queda guardada en ese perfil.
- El resto de órdenes se conectan a esa ventana por CDP (Playwright `connect_over_cdp`) y hacen `fetch` desde dentro de la página, así que usan tus cookies sin que el script las vea ni las guarde.
- `click` lista los botones, exige que coincida exactamente uno y vuelve a comprobar su texto justo antes de pulsar. Si hay varios iguales no pulsa ninguno: enseña la fila de cada uno para que elijas con `--en`.

## Privacidad

- `profile/` contiene tu sesión iniciada, `snapshots/` los datos de tu cuenta y `yo.json` tu personaje. Los tres están en `.gitignore`: no los subas ni los compartas.
- `sniff` no guarda lo que se envía a rutas `/auth/` (ahí va la contraseña).
- Mientras la ventana está abierta, cualquier programa de tu equipo puede manejarla por el puerto 9222. Ciérrala cuando no la uses.

## Límites

- **Mapa 3D:** es un `canvas`; colocar edificios pinchando en el terreno no está soportado.
- **Puerto fijo:** 9222. Si ya tienes otro Chromium en depuración, cambia `PUERTO` en `civ.py`.
- **Sin refresco automático:** cada consulta con datos nuevos pide un `snap` nuevo.

## Uso responsable

Las normas de Civoria no mencionan la automatización, pero su `robots.txt` excluye `/jugar` para rastreadores y es un juego contra otras personas. Esto está pensado para consultar tu propia cuenta de forma puntual y para acciones sueltas que tú decides, no para un bot que juegue solo ni para sondear el servidor en bucle. La cuenta que se arriesga es la tuya.

## Licencia

[MIT](LICENSE). Proyecto no oficial, sin relación con Civoria ni con sus autores.
