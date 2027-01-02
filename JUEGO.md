# Reglas del juego ya averiguadas

Lo que no viene en la API y ha costado averiguar. «Visto» es comprobado en la partida; «guía» sale de la guía oficial; «código» es leído en el código de la web y puede no coincidir con el servidor: si choca con la guía, manda la guía. Las cifras en euros son las de un pueblo del tamaño de Purchena: en otro cambian.

La guía oficial del juego está copiada en `guia/` (un fichero por tema: `obras`, `oposicion`, `semana`, `vecinos`, `dinero`, `agenda`, `decisiones`, `diputacion`, `carrera`, `partidos`, `transporte`, `pase`…, y `actualizaciones` con las novedades). Aquí solo va lo que la guía no dice o lo que se ha visto en la partida: ante una regla que no esté aquí, buscar con grep en `guia/` antes de deducirla.

## Tiempo

- Un mandato es una semana real (720 días de juego); unos 4,3 días de juego por hora real.
- Un día de juego son unos 14 minutos reales; los plazos que da el juego van en tiempo real. (Guía.)
- Un mes de juego son unas 7 horas reales: en cada cierre se cobran impuestos y se pagan mantenimiento, políticas y cuotas. (Visto.)
- Semana: lunes 21:00 investidura; martes, jueves y sábado encuesta; miércoles 21:00 pleno; sábado 21:00 debate; domingo 21:00 elecciones.

## Agenda

- Máximo 8 puntos; +1 cada 2 horas reales; con 8 no se acumula. Puntos extra hasta 12 («8+2», se gastan primero y no caducan): +3 al ganar unas elecciones, +1 la primera entrada de cada día, y las recargas del pase (como mucho 3 al día, no en las 6 horas antes de votar). (Guía.)
- Cuesta 1: recibir a un grupo, cambiar el IBI, poner o quitar una política, comparecer en el pleno. Cuesta 2: empezar una obra, obras de calles. (Visto.)
- No cuestan agenda: decisiones, licencias y concesiones, contestar iniciativas del pleno. (Visto.)

## Impuestos y cuentas

- El IBI va de −2 (muy bajo) a 2 (muy alto); 0 es «normal». Rectificar un cambio en la hora siguiente es gratis. (Visto.)
- En campaña los vecinos juzgan la media del IBI de todo el mandato, no el nivel del último día. (Visto.)
- Los bancos solo prestan a un alcalde que ha ganado unas elecciones (visto), nunca en las últimas 21 horas antes de votar ni con la caja en rojo; el préstamo es para una obra concreta y tiene límite de deuda y de cuota (guía, `obras`).
- Retirar una política en marcha resta 2 de popularidad. (Visto.)

## Obras

- Empezar una obra nueva exige un solar del tamaño adecuado; polideportivo y polígono necesitan terreno grande, que se consigue recalificando (unas 7 horas).
- **Plan provincial:** la Diputación paga el 50 % de una obra, con un tope según el tamaño del pueblo (en Purchena, 58.500 €: visto en una zona comercial de 133.000 €), y vuelve a los 360 días de juego (unas 84 horas reales) de haberlo usado; `state.provincePlanDay` es el día en que se usó. Sale ya marcado al colocar la obra y se puede desmarcar para guardarlo. No se junta con préstamo. Si cancelas la obra, la Diputación se queda su parte. (Guía.)
- Cancelar una obra en marcha devuelve el 50 %; derribar cuesta el 10 % y popularidad; ampliar tarda la mitad que la obra y sube el mantenimiento (×1,5 y ×2). Una obra solo cuenta (servicios, empleo, ingresos, programa) al inaugurarse; polideportivo, 14 horas. (Guía.)
- Deporte más barato que un polideportivo: pista (solar pequeño, cubre el 30 %), piscina (40 %) o campo de fútbol (55 %); pero solo el polideportivo cuenta para el compromiso «Polideportivo» del programa. (Guía.)
- **Ayuda de la comunidad** (pueblos de menos de 5.000 habitantes): paga el 40 % de una obra de un servicio flojo. Contestan en unas 23 horas; si en ese momento la caja no tiene la parte del ayuntamiento, la deniegan (visto). Concedida, hay 5 días reales para empezar la obra. Se puede pedir una cada 14 días reales, o a los 7 si la deniegan. No se junta con préstamo ni con el plan provincial. (Guía.)
- Ampliar un edificio existente es más barato que hacer uno nuevo (visto: zona comercial, 79.800 € frente a 133.000 €), pero no cuenta como obra nueva para los pactos.
- Precios vistos de obra nueva: parque 58.500 €; almazara 81.900 €; zona comercial 133.000 €; polideportivo 203.000 €; polígono 234.000 €.

## Pactos y promesas

- **Pacto de investidura con un partido de la IA** («lo que has prometido por sus votos»): se cumple con una obra de ese tipo empezada después del acuerdo y antes del debate del sábado. Visto: una zona comercial nueva lo marcó como hecho. Guía: cumplido **+2**, incumplido **−3**, y ese partido no vuelve a negociar contigo en 14 días. (Con un socio que es jugador sí son +3 y −4.) Código: ampliar no cuenta.
- Compromisos del programa: se juzgan al acabar el mandato; cuentan las obras que se **inauguran o se amplían** después de prometerlas, aunque ya estuvieran empezadas. (Guía.)
- Promesa electoral: cumplida +8 de reputación, rota −10 de reputación y −12 de popularidad (guía y actualizaciones); +6 de popularidad al cumplir (código). Solo se le juzga a quien acaba gobernando.
- Pacto de coalición (código): cumplido +4, incumplido −8.

## Pleno

- Moción de la oposición: si la aceptas y hay dinero en caja en el pleno, se hace y se cobra allí mismo, sin castigo. Si la aceptas sin dinero, −2 de popularidad y 2 de desgaste (promesa vacía) y no se cobra. Si la rechazas (o no contestas), se vota. (Visto.)
- Lo confirma la web (actualizaciones, 23-dic): cuando el pleno saca adelante una moción con obra o ampliación, el ayuntamiento la paga, y sale en los movimientos de la caja.
- **Rechazar una moción que vas a perder no ahorra el dinero.** Si sale contra ti: −4, 4 de desgaste y, si hay caja, la obra se hace y se cobra en el mismo pleno. Visto el 30-12: centro de salud rechazado, perdido 5 a 4, y 105.600 € cobrados a las 21:06. Lo único que evita el pago es no tener ese dinero en caja al llegar el pleno (p. ej. haberlo invertido antes en algo que sí quieres); qué pasa entonces con la obligación no se ha visto.
- El desgaste (0 a 20) resta intención de voto en todos los grupos, baja solo (cerca de un 27 % al día) y se pone a cero en las elecciones. La tabla de lo que cuesta cada cosa en el pleno está en `guia/semana.md`. (Guía.)
- La moción «Centro de salud» (pedir uno nuevo) no se paga con la caja: se pide a la comunidad cediendo un solar. La de **ampliar** uno que ya hizo el ayuntamiento sí se paga (visto: 105.600 €). Si varias candidaturas piden lo mismo, se contesta, se vota y se paga una vez. (Guía.)
- Si la obra ya está hecha o en marcha al llegar el pleno, la moción cuenta como cumplida. (Código.)
- Pregunta de la oposición: contestar cuesta menos que no contestar cuando las cifras le dan la razón. (Visto: −1 frente a −3.)
- Comparecer sobre un tema, una vez por semana: +2 si las cifras te acompañan, −1 si no. (Visto.)

## Debate del sábado

- En `panel Política Elecciones` se elige postura y tono para tres preguntas, y se pueden cambiar hasta que empiece. Gana quien elige las posturas que más gustan a los vecinos del pueblo, y el ganador suma popularidad. Dar datos gana a quien ataca, atacar gana a quien es cercano y ser cercano gana a quien da datos. Usar el mismo tono en las tres resta puntos. (Guía.)
- El panel dice qué tono «se espera» de cada partido de la IA en cada pregunta; el de los jugadores no. Cambiar el tono no cuesta agenda ni dinero y queda en `state.debate.tones`. (Visto.)
- Por qué sube o baja el voto de cada grupo (humor, hacia dónde va, lo que más le gusta y le molesta): `civ.py explora '{"panel": ["Política", "Elecciones"], "pulsa": [{"texto": "Por qué sube o baja"}]}'`. (Visto.)

## Víspera de elecciones (desde el viernes)

Repásalo entero cada vez que aconsejes de viernes a domingo, aunque la pregunta sea sobre otra cosa; míralo en `panel Política Elecciones`.

- La nota de voto de cada grupo: 0,3 × popularidad + 0,5 × humor del grupo + campaña − desgaste. Se vota el domingo de 9:00 a 20:00. (Guía.)
- Los efectos «unas 14 h» de una decisión (satisfacción, economía) caducan: decidida el sábado a las 22:30, se acaban el domingo a las 12:30. Lo que suma, decídelo lo más tarde que deje su plazo y, si se puede, el domingo hacia las 07:00, para que cubra toda la votación; lo que resta, cuanto antes. Propónlo como orden para más tarde (`CUANDO:`) si cae de madrugada. (Duraciones: vistas en las cartas. Que el voto se cuente con el estado del domingo: deducido, no confirmado.)
- Hasta el sábado a las 21:00: actos con los colectivos y carteles (1 punto de agenda cada uno, hasta 5 carteles) y cambiar las posturas y tonos del debate. Con la agenda llena, gástala ahí. Después del debate cada colectivo apoya a quien fue a verle y lleva en su programa lo que pide. (Guía. Cuánto suma repetir un acto con un colectivo ya visitado: sin comprobar.)
- El último día hay misiones de campaña: actos con dos colectivos y la promesa electoral, +1 de popularidad cada una. (Guía.)
- Las últimas 21 horas antes de votar no se firman préstamos, y no hay alertas de temporal entre el viernes y la noche electoral. (Guía.)

## Vecinos, empresas y decisiones

- Recibir a un grupo: +1 o +2 de popularidad al momento. Si su servicio no llega al 100 %, piden mejorarlo en 28 horas: +3 si mejora, −3 si no. Cada grupo, una vez cada 7 horas. (Visto.) Para la sanidad basta con pedir el centro a la comunidad o tenerlo en obras (guía); para los demás servicios no consta que una obra en marcha valga, y una obra no da servicio hasta inaugurarse.
- Misiones del día (en Hoy): recibir a un grupo concreto y dos entre empezar una obra, tocar las cuentas, comparecer o mejorar calles y transporte. Cada una +1 de popularidad; las tres, +2 de reputación. (Guía.)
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
- La ayuda aprobada no es dinero aparte: usa tu plan provincial pagando el 75 % en vez del 50 %, y al colocar la obra viene ya marcada. Cada pueblo recibe como mucho 2 ayudas en 4 plenos. (Guía.)
- Si la presidencia no elige el orden del día, entran primero los pueblos que menos han recibido; van 3 solicitudes al pleno. La obra aprobada da 5 días para empezarla. (Guía.)

## Carrera

- Alcalde «en funciones» es quien cogió un pueblo libre y aún no ha ganado unas elecciones: gobierna, pero sin préstamos. Ganar da +22 de reputación (+14 más con mayoría absoluta; en Purchena el panel dice 25 y 41) y +3 de agenda. La tabla entera, en `guia/carrera.md`.
- Objetivos del mandato (en `panel Carrera`): se cobran al cumplirlos, una vez, en dinero para la caja o popularidad. (Guía.)
- Autonómicas con 90 de reputación y Congreso con 130: te llama tu partido cuando abren las listas. (Guía y panel.)

## Mapa

- `Construir` → «Edificios del pueblo» lista los edificios; al tocar uno, la cámara va hasta él. (Guía.) Solo salen las obras del ayuntamiento: el edificio del ayuntamiento no está en la lista (visto).
- Cada pueblo tiene una plaza enlosada con el ayuntamiento al lado (actualizaciones). No hay botón que centre el mapa en él, no está en `/api/game` y nada se hace pulsándolo: «recibir en el ayuntamiento» es `Pueblo Vecinos`. (Visto.)
