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

## Bot más ágil al explorar

**Problema.** Cada lectura de panel abre el juego entero en el servidor (casi un minuto), así que explorar posibilidades tarda minutos y el bot va de una orden en una.

Ideas, de más a menos efecto:

- **Navegador en caliente.** Tras la primera lectura, dejar el Chromium sin ventana abierto unos minutos (p. ej. 5 sin uso) en vez de cerrarlo: las lecturas siguientes pasarían de ~45 s a 1-2 s. Coste: memoria y calor en la Pi mientras dura; choca con «usar el navegador lo mínimo», por eso el tiempo límite.
- **Foto de todos los paneles.** Una orden que vuelque Hoy, Cuentas, Vecinos, Construir, Pleno, Pactos y Elecciones de una vez a un fichero, que el agente consulta sin volver a abrir nada mientras no cambie la partida.
- **Varias órdenes por propuesta.** Que el agente pueda proponer una lista («licencia + agua + recibir a mayores») y se confirme una vez; se envían en orden y se para en la primera que falle.
- **Botones de Telegram.** Opciones y «Sí / No» como botones bajo el mensaje, en vez de escribir.
- **Respuesta por partes.** Mandar primero lo que ya sabe por la API y completar después con lo que lea en los paneles.

## Imágenes (capturas de pantalla)

Que se pueda mandar una captura al bot de juego y preguntar por ella.

- `bot.py` descarga la foto de Telegram (`getFile`) a una carpeta privada del proyecto y le da la ruta al agente, que ya sabe leer imágenes; el texto de la foto es la pregunta.
- Se borran al contestar o al cabo de un tiempo. Solo del chat autorizado.
- Con Codex habría que pasarla con su opción de imagen.

## Seguridad

**Cómo está hoy.**

- **Quién puede hablarle.** Cualquiera puede encontrar el bot en Telegram y escribirle, pero `bot.py` solo atiende los mensajes cuyo chat es `TELEGRAM_CHAT_ID` y descarta el resto sin responder. Ese identificador lo pone Telegram, no el remitente: no se puede falsear escribiendo al bot.
- **Qué puede hacer el agente.** Con Claude, solo leer (`estado`, `snap`, `get`, `panel`, `decision` y ficheros que no sean `.env` ni `profile/`). Actuar lo hace el programa y solo tras confirmación. Con Codex esa garantía no existe (ver README).
- **Texto de otros jugadores.** Nombres, lemas y mensajes del juego llegan al agente. Podrían intentar manipular sus consejos o colar una nota; no pueden hacer que se envíe una orden, y toda nota se te enseña al guardarla.
- **Secretos.** En la Pi: la sesión del juego y los tokens de Telegram en `.env` (solo legible por el usuario `civoria`) y la credencial de Claude en `/etc/default/civoria-bot.env` (solo root). Nada de eso está ni ha estado en git.

**Riesgos reales.**

- **Tu cuenta de Telegram.** Quien entre en ella puede preguntar, confirmar órdenes y jugar por ti. Es el punto más débil: protégela con verificación en dos pasos.
- **El token del bot de juego.** Quien lo tenga puede leer lo que escribes al bot y contestarte haciéndose pasar por él, aunque no puede hacer que `bot.py` actúe.
- **Acceso a la Pi.** Quien sea root allí, o el usuario `civoria`, tiene tu sesión del juego y tu credencial de Claude.
- **Datos fuera.** Preguntas, notas y datos de la partida pasan por Telegram y por Anthropic (u OpenAI con Codex).

**Mejoras posibles.**

- Comprobar también quién envía (`from.id`), no solo el chat, por si el bot acaba en un grupo.
- Impedir en @BotFather que añadan el bot a grupos (`/setjoingroups`) y poner «no oficial» en su descripción.
- Avisar por el bot de avisos cuando alguien no autorizado le escriba, como mucho una vez al día.
- Exigir confirmación reforzada (repetir una palabra, o un PIN) para órdenes que gasten por encima de un importe.
- Límite de preguntas por hora, para que un fallo o un abuso no agote la suscripción.
- Guardar el registro de preguntas y respuestas solo unos días.

## Otras cosas apuntadas

- Probar el clic real de `pulsa` tras confirmar, y averiguar por qué pulsar una opción de decisión no la cierra.
- Extraer del código de la web el catálogo de decisiones (opciones y efectos) para no tener que abrir el juego.
- Marcar automáticamente en `COMANDOS.md` las órdenes del servidor (`verificadas.jsonl` de la Pi) al desplegar.
- Codex en el servidor: instalarlo y probarlo.
- Windows y macOS: sin probar.
