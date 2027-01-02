# civoria-cli

Lee (y, si se lo pides, maneja) tu partida de [Civoria](https://civoria.es) desde la terminal o desde Telegram. Está pensado para que lo use un agente de IA (Claude Code o similar): el agente saca los datos con `civ.py`, los analiza y te responde dudas sobre tu situación en el juego. También funciona a mano.

Civoria no tiene API pública documentada, pero el juego habla con su servidor en JSON. `civ.py` usa una sesión que **tú** has iniciado en una ventana normal del navegador.

## Modos de uso

De menos a más montaje; cada uno añade algo al anterior:

| Modo | Qué tienes | Qué necesita |
|---|---|---|
| **Local** | Un agente en tu terminal que lee la partida y actúa en la ventana del juego | `uv` y un navegador |
| **Local con avisos** | Lo anterior, y el agente te manda planes o resúmenes a Telegram con `tg` | Además, un bot de Telegram en `.env` |
| **Servidor** | Preguntar y actuar desde Telegram, sin tu equipo encendido | Además, un servidor con `deploy.sh` y una suscripción de Claude |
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
| `estado` | Resumen de una pantalla: popularidad, agenda, intención de voto, previsión de investidura y últimos eventos |
| `snap` | Guarda las rutas principales de la API en `snapshots/<fecha>.json`; refresca `yo.json` |
| `get RUTA...` | Pide rutas concretas y las imprime, p. ej. `./civ.py get /api/game` |
| `panel PESTAÑA [SUBPESTAÑA]` | Abre un panel (`panel Política Pleno`) y saca su texto: opciones, costes y esperas que no vienen en la API. Acaba con los botones y las opciones elegibles de la pantalla. Solo navega, así que no puede gastar nada. Varios de una vez: `panel Hoy / Pueblo Cuentas`. Además de las pestañas, entra en `Diputación`, `Prensa` y `Carrera` |
| `decision` | Enseña las decisiones pendientes con sus opciones numeradas, sin elegir ninguna |
| `explora JSON` | Para lo que no se conoce: los mismos pasos que `pulsa`, pero con todos los envíos al servidor cortados mientras dura. Pulsa lo que sea para ver adónde lleva, abre diálogos y lee formularios sin poder cambiar nada, y avisa si un botón intentó actuar |
| **Actuar** (gasta de verdad y casi nunca se puede deshacer) | |
| `cmd JSON` | Envía una orden al juego: decidir, cambiar el IBI, empezar una obra… Lista en [COMANDOS.md](COMANDOS.md). Dice qué ha cambiado |
| `pulsa JSON` | Para lo que no tiene orden conocida: abre un panel y pulsa botones. `{"panel": ["Política", "Pleno"], "pulsa": [{"texto": "Aceptar", "en": "Polideportivo"}]}`. Cada paso pulsa un botón (`texto`; con `en`, un texto de su fila, si se repite) o elige una opción de un desplegable o casilla (`elige`) |
| **Explorar** (sobre la pantalla que haya en la ventana) | |
| `ui`, `text`, `shot [FICHERO]` | Botones visibles, todo el texto, o una captura |
| `click TEXTO [--en FILA]` | Pulsa un botón de la pantalla actual |
| `sniff` | Graba en `snapshots/<fecha>.jsonl` lo que el juego envía y recibe mientras juegas; Ctrl-C para parar. Sirve para descubrir rutas y órdenes nuevas |
| **Avisos** | |
| `vigila` | Lee la partida y su prensa una vez y manda a Telegram lo nuevo. Ver [Avisos de la partida](#avisos-de-la-partida) |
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

### Avisos de la partida

`./civ.py vigila` lee la partida y la prensa del pueblo, compara con la pasada anterior y te manda lo nuevo. En el servidor lo lanza un temporizador cada 30 minutos; es la única lectura periódica que hace el proyecto.

**Sin comandos.** El agente conoce los comandos y el estado del bot (modo, silencio, lista, revisiones programadas): si le pides con tus palabras que apunte algo, que borre una nota o que te avise a una hora, lo hace él y te lo confirma. Solo el modo, la lista y el silencio se cambian por comando, porque son tus límites; si se lo pides, te dice cuál.

**Órdenes para más tarde.** Si algo no puede enviarse ahora pero sí a una hora sabida (falta caja hasta el próximo cobro), el agente lo propone «para más tarde»: la apruebas ahora con el botón (que entonces dice «⏰ Programar») y el programa la envía a esa hora y te cuenta el resultado. Si falla no se reintenta. Sale en `/revisa lista` y se anula pidiéndoselo.

**Revisiones a una hora.** `/revisa 21:05 empezar el polideportivo` hace que el bot mire la partida a esa hora; con el día delante (`/revisa sáb 22:30 …`) llega hasta una semana vista, y `/revisa lista` enseña las programadas y te proponga; el agente también se las pone solo cuando algo depende de una hora, y te lo dice («Volveré a mirarlo · …»). No esperan a las 8 ni se descartan en modo manual.

**Avisos con propuesta.** Si lo nuevo pide una decisión tuya (una decisión abierta, una oferta en Vecinos, una ayuda concedida, una iniciativa de la oposición para el pleno, una moción de censura o la agenda llena) y hay bot de juego (`CIVORIA_BOT_TOKEN`), `vigila` se lo deja apuntado en `encargo.txt`. El bot lo recoge en menos de un minuto, pregunta al agente qué haría y te manda la propuesta con «Enviar» y «Cancelar», como cualquier otra: nunca ejecuta solo. Esa propuesta espera 4 horas en vez de 30 minutos, y entre las 00:00 y las 08:00 el encargo se guarda hasta la mañana. `/silencio` dice si esa espera nocturna está puesta y `/silencio sí` o `/silencio no` la cambia; `/revisa` hace el recorrido entero al momento (encargo, agente y propuesta con botones) con la partida tal como está.

**Tres modos**, con `/modo manual`, `/modo propone` o `/modo auto` (`/modo` a secas dice cuál está puesto; se conserva al reiniciar):

- **manual:** el bot solo contesta cuando le escribes o usas `/revisa`. Nada llega solo; lo que vea la vigilancia te llega como aviso por el otro bot, sin propuesta.
- **propone** (el de partida): tras cada aviso que pide una decisión te manda qué haría, y tú lo aceptas con el botón.
- **auto:** como «propone», pero envía sin esperar al botón solo dos cosas: dar una licencia o una concesión (`private-answer` con `yes`) y recibir a un grupo cuando el panel de Vecinos dice que no pide nada. Esa lista la comprueba el programa sobre cada orden (`segura` en `bot.py`), no el agente. `/lista` la enseña y `/lista licencias no` o `/lista recibir sí` apagan o encienden cada cosa; desde Telegram no se puede añadir nada que no esté en el programa. Todo lo demás (obras, mociones, decisiones, impuestos, pactos, cualquier `pulsa`) sigue esperando tu «Enviar». Si el agente ve una disyuntiva que querrías decidir tú (licencia completa o con condiciones cuando la satisfacción va justa, algo que choque con tus notas), lo dice y esa propuesta entera espera a tu botón. Te cuenta cada orden que manda con su resultado y, si una falla, vuelve solo a «propone». A lo que preguntas tú directamente no se aplica.

| Nivel | Qué avisa |
|---|---|
| `0` | Nada |
| `1` (por defecto) | Lo que pide actuar (decisión nueva, iniciativa en el pleno, respuesta pendiente, ayuda, ley de arriba, moción de censura) y la prensa de portada |
| `2` | Además, prensa secundaria y cambios en tu intención de voto |
| `3` | Todo evento y toda noticia |

## Bot de Telegram

`bot.py` escucha los mensajes de su bot y, cuando le escribes una pregunta, se la pasa a [Claude Code](https://code.claude.com) en modo no interactivo y te devuelve la respuesta.

- **Uno o dos bots.** El de juego (`CIVORIA_BOT_TOKEN`: un bot de @BotFather solo para esto; ábrelo y pulsa Iniciar) es al que escribes. Los avisos (`tg` y `vigila`) salen por el de avisos (`TELEGRAM_BOT_TOKEN`) si está definido y, si no, por el de juego; en el servidor `deploy.sh --env` solo copia el de juego, así que allí va todo junto. Al de juego se le pregunta escribiendo sin más, y sus órdenes son `/revisa`, `/modo`, `/lista`, `/silencio`, `/notas`, `/recuerda` y `/olvida`; a un comando que no conoce contesta que no lo conoce. El agente recibe los avisos de las últimas 24 horas, así que puedes preguntarle por ellos.
- **A quién atiende.** Solo al chat de `TELEGRAM_CHAT_ID`, de una pregunta en una. Solo un proceso puede leer los mensajes de un bot: no lo ejecutes en dos sitios con el mismo token.
- **Qué puede hacer el agente.** Leer: `estado`, `snap`, `get`, `panel`, `decision` y `explora`, y los ficheros del proyecto salvo `.env` y `profile/`. No puede enviar órdenes al juego ni a Telegram, ni editar, ni usar la red. El chat del juego (texto libre de otros jugadores) no se le pasa.
- **Capturas.** Puedes mandarle una captura de pantalla, con o sin texto: el agente la mira y se borra al contestar.
- **Formato.** Los mensajes llevan negrita, código y la propuesta en un bloque copiable; si Telegram lo rechaza, salen en texto plano.
- **Reinicios.** La propuesta pendiente y la conversación reciente sobreviven a un reinicio, y los mensajes que llegaron mientras tanto se atienden después.
- **Reglas que descubre.** Cuando el agente averigua una regla del juego que no está en `JUEGO.md` (un coste, un plazo, cómo se calcula algo), el programa la apunta en `reglas.md` y te lo dice («Regla apuntada: …»); desde entonces la lee en cada pregunta. Si una resulta falsa o el juego la cambia, la retira («Regla retirada: …»). En el repaso diario lee además las novedades del juego (`guia/actualizaciones.md`) y te avisa de los cambios de reglas. Es privado, como las notas, y `deploy.sh` trae la copia del servidor.
- **Repaso diario.** Una vez al día, a partir de las 10:00 y salvo en modo manual, el bot lanza un repaso a fondo con un modelo mejor (`CIVORIA_REPASO_MODEL`, por defecto `claude-fable-5-2`): revisa lo que se ha hecho y propuesto, lo que tiene plazo y el plan, corrige las notas y te lo cuenta. Puede tardar hasta media hora.
- **Modelo.** El que Claude Code use por defecto. Para elegir otro, pon `CIVORIA_CLAUDE_MODEL=opus` (o `sonnet`, `haiku`, o un identificador completo) en tu `.env` y despliega con `--env`.

**Lo que sabe del juego.** El bot le da al agente en cada pregunta [JUEGO.md](JUEGO.md), las reglas ya averiguadas, para que no tenga que abrir el juego a buscarlas. Lo que no esté ahí lo busca en `guia/`, una copia en texto de la [guía oficial](https://civoria.es/guia) que baja `./civ.py guia` y que `vigila` renueva una vez al día (16 páginas públicas, sin sesión); así no se consulta la web del juego en cada duda. La copia no se sube al repositorio. Una respuesta que necesite leer paneles puede tardar varios minutos (el límite son 15); mientras, verás «escribiendo…».

**Memoria.** El agente arranca de cero en cada pregunta, así que el bot le da dos cosas: los intercambios de las últimas 12 horas (hasta ocho) y las notas de `notas.md`, que no caducan. Las notas se añaden con `/recuerda <texto>` o las propone el propio agente cuando le cuentas algo duradero (tu orientación, tus planes); en ambos casos las escribe el programa y te lo dice. `/notas` las lista y `/olvida N` borra una; el agente también borra las que ya no valen (un plan cumplido o con la fecha pasada) y te dice cuál. `notas.md` es privado (no va a git) y `deploy.sh` trae al equipo la copia del servidor, para que un agente local trabaje con lo mismo.

Para **actuar**, pídeselo con palabras. El agente no lo hace: propone la orden (o varias seguidas, hasta 6), el bot te la enseña tal cual y la envía él mismo solo si pulsas el botón «Enviar» que acompaña a la propuesta, en los 30 minutos siguientes. Si son varias, se envían en orden y se para en la primera que falle. Lo que escribas, aunque sea «sí», es conversación y nunca envía nada. Cualquier otro mensaje descarta la propuesta.

```
tú:   baja el IBI un nivel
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

Si lo que pides no tiene orden conocida en [COMANDOS.md](COMANDOS.md), el agente lee el panel y propone pulsar sus botones o elegir en sus formularios, con la misma confirmación:

```
bot:  Propuesta: {"panel": ["Política", "Pleno"], "pulsa": [{"texto": "Aceptar", "en": "Polideportivo"}]}
```

Revisa siempre la propuesta antes de pulsar «Enviar»: la mayoría de las órdenes están sin probar.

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
6. Escríbele a tu bot de juego.

Después:

```sh
./deploy.sh servidor         # tras subir cambios: trae el código y reinicia el bot
./deploy.sh servidor --env   # cuando caduque la sesión (con la ventana del juego abierta) o cambies el .env
```

`deploy.sh` crea el usuario `civoria` (sin `sudo`), clona el repositorio en `/opt/civoria/civoria-cli`, instala Claude Code y un entorno virtual con Playwright, y deja el servicio `civoria-bot` en marcha. Se puede ejecutar las veces que haga falta. El registro, con cada pregunta y respuesta: `ssh servidor journalctl -u civoria-bot -n 30`.

### Con Codex en vez de Claude

Pon `CIVORIA_AGENT=codex` en tu `.env` (y, si quieres, `CIVORIA_CODEX_MODEL`). En el servidor tienes que instalar Codex e iniciar sesión tú como usuario `civoria` (`codex login --device-auth`); `deploy.sh` solo avisa si falta. Probado en local, no en un servidor.

Con Codex **el agente tiene más libertad**. A Claude Code se le puede limitar a una lista de órdenes de solo lectura; a Codex no: sus reglas (`.rules`) solo prohíben órdenes concretas, se esquivan llamando a `civ.py` de otra forma y, en la prueba hecha con Codex 0.180, ni siquiera bloquearon la orden prohibida. Puede leer `.env` y ejecutar `civ.py cmd`, `pulsa` o `tg` por su cuenta, así que el botón «Enviar» deja de ser una garantía y pasa a depender de que obedezca sus instrucciones.

## Rutas conocidas de la API

Todas son `GET` y devuelven JSON. Las marcadas con ✓ entran en `snap`.

| Ruta | Contenido |
|---|---|
| ✓ `/api/game` | Estado del pueblo: caja, préstamos, proyectos, cola de obra, electorado, pleno y encuesta, decisión pendiente |
| ✓ `/api/sync` | Partida guardada (estado completo) |
| ✓ `/api/nation`, `/api/nation/me` | Gobierno nacional, crisis, leyes; tu papel en él |
| ✓ `/api/elections` | Próximas elecciones, resultados y carrera |
| ✓ `/api/season` | Pase de temporada: XP, retos, racha |
| ✓ `/api/facts?town=<slug>` | La prensa del pueblo: hechos recientes, con su importancia, y nombres de las listas |
| ✓ `/api/chat?unread=1` | Mensajes sin leer |
| `/api/diputacion` | La Diputación: grupos, solicitudes de la semana y ayudas concedidas |
| `/api/world/neighbours?slugs=a,b,c` | Pueblos vecinos con jugador |
| `/api/parties/board?latest=1` | Último aviso del tablón del partido |
| `/api/loteria/mio` | Tu décimo del sorteo |
| `/api/me`, `/api/version` | Sesión y versión del juego |

No es una API oficial: puede cambiar sin aviso.

## Cómo funciona

- **Con ventana:** `login` y `open` lanzan el navegador como navegador normal, con perfil propio en `profile/` y el puerto de depuración 9222 abierto; el usuario, la contraseña y el captcha los tecleas tú. El resto de órdenes se conectan a esa ventana (Playwright `connect_over_cdp`) y piden los datos desde dentro de la página, sin sacar tu sesión del navegador.
- **Sin ventana** (servidor, [`sinventana.py`](sinventana.py)): con `CIVORIA_SESSION` en el entorno o en `.env`, `estado`, `get`, `snap` y `vigila` leen por HTTP solo con la biblioteca estándar de Python. El juego no acepta órdenes que no salgan de su web, así que lo demás abre un Chromium sin ventana: unos segundos para `cmd` (una página ligera) y cerca de un minuto para `panel`, `decision`, `explora` y `pulsa` (el juego entero).
- **Navegador en caliente:** para no repetir esa espera, tras leer se queda abierto, congelado para que no gaste, y se reutiliza hasta pasar 5 minutos sin uso. Una orden (`cmd`, `pulsa`) lo cierra, porque lo que tenía en pantalla deja de valer.
- **Caché de paneles:** el texto de cada panel leído se guarda y se devuelve sin abrir nada mientras la partida no cambie y no pasen 10 minutos. Tras cada orden, el bot relee en segundo plano los paneles habituales; si preguntas antes de que acabe, el agente recibe los anteriores con el aviso de que son de antes de esa orden.
- **Explorar:** `explora` intercepta las peticiones del navegador y corta todo lo que no sea leer (y cualquier cosa que toque la sesión), así que un clic no puede llegar a cambiar la partida.
- **Pulsar:** tiene que coincidir exactamente un botón, y se vuelve a comprobar su texto justo antes de pulsar. Si hay varios iguales no se pulsa ninguno: hay que elegir por su fila.

## Privacidad

- `profile/` contiene tu sesión iniciada, `snapshots/` los datos de tu cuenta y `yo.json` tu personaje. También son tuyos `notas.md`, `alertas.jsonl` y los ficheros de trabajo que empiezan por punto (conversación reciente del bot, paneles leídos). Todo está en `.gitignore`: no lo subas ni lo compartas.
- `.env` lleva el token de tu bot (con él cualquiera puede enviar mensajes como tu bot) y, en el servidor, `CIVORIA_SESSION`: quien la tenga puede actuar como tú en el juego. `deploy.sh` lo deja legible solo por el usuario `civoria`.
- `sniff` no guarda lo que se envía a rutas `/auth/` (ahí va la contraseña).
- Mientras la ventana está abierta, cualquier programa de tu equipo puede manejarla por el puerto 9222. Ciérrala cuando no la uses.
- Con el bot, tus preguntas, tus notas y los datos de tu partida pasan por Telegram y por Claude (o Codex).
- Con el bot, quien entre en tu cuenta de Telegram puede confirmar órdenes y jugar por ti: es el punto más débil, protégela con verificación en dos pasos. Quien tenga el token del bot puede leer lo que le escribes, aunque no hacer que actúe; se revoca en @BotFather.

## Límites

- **Pestañas:** `panel` y `pulsa` las localizan por las clases `nav.cmdbar` y `.sheet__tabs` de la web; si el juego las cambia, hay que actualizarlas en `civ.py`.
- **Mapa 3D:** colocar edificios pinchando en el terreno no está soportado.
- **Decisiones:** pulsar el botón de una opción no la cierra; se resuelven con la orden `resolve-decision`.
- **Lentitud en el servidor:** en una Raspberry Pi 4, la primera lectura de paneles ronda el minuto y una exploración a ciegas con `explora` puede llevar varios.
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

Las normas de Civoria no mencionan la automatización, pero su `robots.txt` excluye `/jugar` para rastreadores y es un juego contra otras personas. Esto está pensado para consultar tu propia cuenta de forma puntual y para acciones sueltas que tú decides, no para un bot que juegue solo ni para sondear el servidor en bucle. Lo único que puede ir sin tu visto bueno es la lista corta del modo automático parcial, y solo si lo enciendes. La única lectura periódica es `vigila`: la partida y su prensa, cada 30 minutos. La cuenta que se arriesga es la tuya.

## Licencia

[MIT](LICENSE). Proyecto no oficial, sin relación con Civoria ni con sus autores.
