# Plan

Ideas acordadas y aún sin hacer. Lo hecho se borra de aquí.

## Vigilancia: lo que falta

Hecho: `civ.py vigila` cada 30 min por el bot de avisos, y el bot de juego ve los últimos avisos. Falta:

- Prensa de la provincia y de España (hoy solo la del pueblo) y titulares de tipos de noticia aún no vistos.
- Avisar de plazos que vencen pronto (decisión, pleno, respuestas en Vecinos).

## Avisos con propuesta

Unir los dos extremos: cuando `vigila` ve algo que pide una decisión, el bot de juego manda después qué haría, con los botones «Enviar» y «Cancelar». Nunca ejecuta solo.

- **Qué lo dispara:** decisión abierta, oferta de empresa, promotora o concesión, iniciativa nueva de la oposición para el pleno, firmas que contestar y alertas. No: prensa, encuestas ni leyes de arriba (esas siguen siendo solo aviso).
- **Cómo:** `vigila` deja el encargo en un fichero; el bot de juego, que ya despierta cada 50 s, lo recoge, pregunta al agente «ha pasado esto, ¿qué propones?» y manda la respuesta como cualquier otra propuesta.
- **Por qué bot llega cada cosa:** el aviso corto, al momento, por el bot de avisos, como hoy; la propuesta, uno a tres minutos después, por el bot de juego, que es el único que atiende los botones.
- **Límites:** un encargo por pasada de `vigila` (30 min) aunque haya varias novedades; si hay una pregunta tuya en curso, espera; no pisa una propuesta pendiente sin avisar de que la sustituye.
- **Coste:** una consulta al agente por encargo. En un día normal, de 3 a 6.
- **Por decidir:** si de noche se guarda el encargo hasta la mañana, y si se prefiere que la propuesta solo se pida al pulsar un botón «¿Qué hago?» bajo el aviso (gasta solo cuando interesa, pero entonces el aviso tendría que mandarlo el bot de juego).

## Bot más ágil

- **Medir dónde se va el tiempo.** Una pregunta en frío tardó 275 s y explorar el Pase con `explora`, 587 s (Pi 4). Falta saber cuánto es el modelo, cuánto el navegador y si el agente explora de más.
- **Botones para elegir.** Las opciones de una decisión como botones bajo el mensaje (confirmar ya va con botones).
- **Respuesta por partes.** Mandar primero lo que ya sabe por la API y completar después con lo que lea en los paneles.

## Seguridad

Cómo está hoy: en el README (Bot de Telegram y Privacidad). Mejoras posibles:

- Comprobar también quién envía (`from.id`), no solo el chat, por si el bot acaba en un grupo.
- Impedir en @BotFather que añadan el bot a grupos (`/setjoingroups`) y poner «no oficial» en su descripción.
- Avisar por el bot de avisos cuando alguien no autorizado le escriba, como mucho una vez al día.
- Exigir confirmación reforzada (repetir una palabra, o un PIN) para órdenes que gasten por encima de un importe.
- Límite de preguntas por hora, para que un fallo o un abuso no agote la suscripción.
- Guardar el registro de preguntas y respuestas solo unos días.

## Otras cosas apuntadas

- Probar un `pulsa` real que envíe un formulario (la solicitud de la Diputación) y `explora` contra un botón de acción real.
- Averiguar por qué pulsar una opción de decisión no la cierra.
- Extraer del código de la web el catálogo de decisiones (opciones y efectos) para no tener que abrir el juego.
- Marcar automáticamente en `COMANDOS.md` las órdenes del servidor (`verificadas.jsonl` de la Pi) al desplegar.
- Codex en el servidor: instalarlo y probarlo.
- Windows y macOS: sin probar.
