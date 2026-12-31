# Reglas del juego ya averiguadas

Lo que no viene en la API y ha costado averiguar. «Visto» es comprobado en la partida; «código» es leído en el código de la web y puede no coincidir con el servidor. Las cifras en euros son las de un pueblo del tamaño de Purchena: en otro cambian.

La guía oficial está en https://civoria.es/guia (páginas `/guia/obras`, `/guia/oposicion`, `/guia/semana`, `/guia/diputacion`…) y las novedades en `/actualizaciones`: son públicas y se leen sin sesión. Ante una regla dudosa, mirar ahí antes de deducirla.

## Tiempo

- Un mandato es una semana real (720 días de juego); unos 4,3 días de juego por hora real.
- Un mes de juego son unas 7 horas reales: en cada cierre se cobran impuestos y se pagan mantenimiento, políticas y cuotas. (Visto.)
- Semana: lunes 21:00 investidura; martes, jueves y sábado encuesta; miércoles 21:00 pleno; sábado 21:00 debate; domingo 21:00 elecciones.

## Agenda

- Máximo 8 puntos; +1 cada 2 horas reales; con 8 no se acumula.
- Cuesta 1: recibir a un grupo, cambiar el IBI, poner o quitar una política, comparecer en el pleno. Cuesta 2: empezar una obra, obras de calles. (Visto.)
- No cuestan agenda: decisiones, licencias y concesiones, contestar iniciativas del pleno. (Visto.)

## Impuestos y cuentas

- El IBI va de −2 (muy bajo) a 2 (muy alto); 0 es «normal». Rectificar un cambio en la hora siguiente es gratis. (Visto.)
- En campaña los vecinos juzgan la media del IBI de todo el mandato, no el nivel del último día. (Visto.)
- Los bancos solo prestan a un alcalde que ha ganado unas elecciones. (Visto.)
- Retirar una política en marcha resta 2 de popularidad. (Visto.)

## Obras

- Empezar una obra nueva exige un solar del tamaño adecuado; polideportivo y polígono necesitan terreno grande, que se consigue recalificando (unas 7 horas).
- **Plan provincial:** la Diputación paga parte de una obra al año de juego (unas 84 horas reales). Se aplica solo al empezar la obra. Visto: 58.500 € en una zona comercial de 133.000 €.
- **Ayuda de la comunidad** (código, salvo donde se indica): cubre hasta el 40 % de obras de servicios flojos. Contestan a los 100 días; si en ese momento la caja no tiene la parte del ayuntamiento, la deniegan (visto). Concedida, vale 500 días para empezar la obra. Denegada, no se puede volver a pedir hasta 720 días después. No se junta con préstamo ni con el plan provincial.
- Ampliar un edificio existente es más barato que hacer uno nuevo (visto: zona comercial, 79.800 € frente a 133.000 €), pero no cuenta como obra nueva para los pactos.
- Precios vistos de obra nueva: parque 58.500 €; almazara 81.900 €; zona comercial 133.000 €; polideportivo 203.000 €; polígono 234.000 €.

## Pactos y promesas

- **Pacto de investidura** («lo que has prometido por sus votos»): se cumple con una obra nueva de ese tipo empezada después del acuerdo y antes del debate del sábado. Visto: una zona comercial nueva lo marcó como hecho. Código: cumplido +3, incumplido −4; ampliar no cuenta.
- Promesa electoral (código): cumplida +6 de popularidad, incumplida −12.
- Pacto de coalición (código): cumplido +4, incumplido −8.

## Pleno

- Moción de la oposición: si la aceptas y hay dinero en caja en el pleno, se hace y se cobra allí mismo, sin castigo. Si la aceptas sin dinero, −2 de popularidad y 2 de desgaste (promesa vacía) y no se cobra. Si la rechazas (o no contestas), se vota. (Visto.)
- **Rechazar una moción que vas a perder no ahorra el dinero.** Si sale contra ti: −4, 4 de desgaste y, si hay caja, la obra se hace y se cobra en el mismo pleno. Visto el 30-12: centro de salud rechazado, perdido 5 a 4, y 105.600 € cobrados a las 21:06. Lo único que evita el pago es no tener ese dinero en caja al llegar el pleno (p. ej. haberlo invertido antes en algo que sí quieres); qué pasa entonces con la obligación no se ha visto.
- El desgaste del pleno resta intención de voto, baja solo (cerca de un 27 % al día) y se pone a cero en las elecciones. (Leído en el panel.)
- Si la obra ya está hecha o en marcha al llegar el pleno, la moción cuenta como cumplida. (Código.)
- Pregunta de la oposición: contestar cuesta menos que no contestar cuando las cifras le dan la razón. (Visto: −1 frente a −3.)
- Comparecer sobre un tema, una vez por semana: +2 si las cifras te acompañan, −1 si no. (Visto.)

## Debate del sábado

- En `panel Política Elecciones` se elige postura y tono para tres preguntas, y se pueden cambiar hasta que empiece. Dar datos gana a quien ataca, atacar gana a quien es cercano y ser cercano gana a quien da datos. Usar el mismo tono en las tres resta puntos. (Guía.)
- El panel dice qué tono «se espera» de cada partido de la IA en cada pregunta; el de los jugadores no. Cambiar el tono no cuesta agenda ni dinero y queda en `state.debate.tones`. (Visto.)

## Vecinos, empresas y decisiones

- Recibir a un grupo: +1 o +2 de popularidad al momento. Si su servicio no llega al 100 %, piden mejorarlo en 28 horas: +3 si cumples, −3 si no. Cada grupo, una vez cada 7 horas. (Visto.)
- Licencia a una empresa: dinero y empleos; −1 de medio ambiente durante un tiempo. Concesión de un servicio: canon; −1 de satisfacción durante un tiempo. (Código; el panel no lo avisa.)
- Decisiones: las opciones y sus efectos solo salen en el diálogo. Léelas con `civ.py decision` y resuélvelas con `resolve-decision`; pulsar el botón de la opción no las cierra. (Visto.)
- Lo que se hace desde otro dispositivo no se refleja en una ventana ya abierta hasta recargarla. (Visto.)

## Prensa

- La prensa del pueblo sale de `python3 civ.py get '/api/facts?town=PUEBLO'` (el pueblo en minúsculas, como en `/api/game` → `town`): encuestas, obras, plenos, expedientes, debates, pactos. Cada noticia lleva `weight` de 1 (menor) a 3 (portada). No hace falta abrir el juego. (Visto.)

## Diputación

- Se lee con `civ.py panel Diputación` (la sala) y `civ.py get /api/diputacion` (solicitudes y ayudas concedidas). (Visto.)
- Calendario semanal: lunes 21:00 presidencia; martes 21:00 se abren las solicitudes; jueves 21:00 pleno; viernes 21:00 resultado. Cada pueblo puede presentar una solicitud por semana. (Visto.)
- Qué se puede pedir: una obra del plan provincial (la cámara paga el 75 % con un máximo según el tamaño del pueblo; en Purchena, 87.800 €, que es lo que pondría para polideportivo, polígono, zona comercial o planta solar; 43.900 € para un parque), arreglar la carretera de acceso (economía y algo de satisfacción un mandato), bomberos compartidos o recogida de residuos compartida (medio ambiente un mandato). (Visto en el formulario, sin enviarlo.)
- Pedir una obra **gasta el plan provincial de este año y el del siguiente**. No es seguro que la concedan: deciden los diputados y hay muchas solicitudes. (Visto en el texto de la sala.)
- La solicitud se presenta con `pulsa`: `{"panel": ["Diputación"], "pulsa": [{"elige": "Obra del plan provincial"}, {"elige": "Polideportivo"}, {"texto": "Presentar la solicitud"}]}` (para las otras ayudas, solo su casilla y el botón). Elegir está probado; presentar, no. La orden de la API no se conoce aún.
- Si la presidencia no elige el orden del día, entran primero los pueblos que menos han recibido; van 3 solicitudes al pleno. La obra aprobada da 5 días para empezarla. (Guía.)

## Mapa

- Cada pueblo tiene una plaza enlosada con el ayuntamiento al lado (actualizaciones). No hay botón que centre el mapa en él, no está en `/api/game` y nada se hace pulsándolo: «recibir en el ayuntamiento» es `Pueblo Vecinos`. (Visto.)
