# Plan

Ideas acordadas y aún sin hacer. Lo hecho se borra de aquí.

## Vigilancia: lo que falta

Hecho: `civ.py vigila` cada 30 min por el bot de avisos, y el bot de juego ve los últimos avisos. Falta:

- Prensa de la provincia y de España (hoy solo la del pueblo) y titulares de tipos de noticia aún no vistos.
- Avisar de plazos que vencen pronto (decisión, pleno, respuestas en Vecinos).

## Modo automático parcial

Hecho: cuando `vigila` ve algo que pide una decisión, el bot de juego manda una propuesta con botones (README). Falta el modo automático, acordado así:

- Un comando (`/cv auto`) lo enciende y lo apaga; apagado por defecto.
- Encendido, el bot ejecuta solo, sin botón, una lista blanca de acciones que no gastan dinero y tienen poco que perder: aceptar licencias y concesiones, recibir a mayores y comercio cuando no piden nada, y contestar preguntas del pleno cuando los datos dan la razón.
- Todo lo demás sigue llegando como propuesta: obras, mociones, decisiones con coste, IBI, políticas, pactos y lo que no se pueda deshacer.
- Cada acción automática se notifica al momento con su resultado, y el modo se apaga solo si una orden falla.
- La lista blanca la comprueba el programa sobre la orden, no el agente.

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
