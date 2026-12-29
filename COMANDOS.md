# Órdenes del juego

Lista de las órdenes que `./civ.py cmd` puede enviar a `/api/game/command`, con los campos de cada una.

Está **extraída del código de la web de Civoria**, no de documentación oficial: puede cambiar sin aviso y los valores válidos de cada campo no están comprobados. Las únicas órdenes probadas de verdad son `resolve-decision`, `set-tax` (`level` 0 es el IBI más bajo) `answer-initiative` (`id` como en `council.docket`; `answer` vale `answer` para contestar una pregunta y `reject` para rechazar una moción) y `mayor-audience` (`group`: `young`, `families`, `seniors` o `business`; 1 punto de agenda).

Valores sacados del código y aún sin probar:

- `private-answer` (licencias y concesiones de `state.privateSector.offers`): `id` es el de la oferta y `answer` vale `yes` (dar la licencia o aceptar el canon), `terms` (con condiciones: medidas ambientales, pisos asequibles o precios limitados) o `no`. En una oferta de tipo `company`, `amount` son los puestos de trabajo; `yes` resta 1 de medio ambiente durante un tiempo. Una orden mal formada devuelve «Orden no válida» y no cambia nada; una bien formada **gasta agenda o dinero y casi nunca se puede deshacer**.

```sh
./civ.py cmd '{"type":"resolve-decision","event":"graffiti@1130","option":0}'
```

El identificador de una decisión es `<eventId>@<day>`, con los valores de `state.decision` y `state.queue` en `/api/game`. Los `projectId`, `loanId` e `id` de iniciativas salen también de `/api/game`.

## Valores de los campos

Sacados de los catálogos del código de la web. Salvo los de las órdenes probadas, **sin comprobar**: a qué campo corresponde cada lista es una deducción por el nombre.

| Campo | Valores |
|---|---|
| `group` | `young`, `families`, `seniors`, `business` |
| `policy` | `cleaning`, `police`, `shuttle`, `shop-aid`, `youth` |
| `building` | `park`, `sports-centre`, `commercial-zone`, `housing`, `health-centre`, `industrial`, `solar`, `cherry-coop`, `cultural-centre`, `nursery`, `school`, `high-school`, `library`, `care-home`, `station`, `police-station`, `farm`, `open-court`, `swimming-pool`, `football-pitch`, `fire-station`, `cemetery`, `clinic` |
| `size` (de `rezone-land`) | `small`, `medium`, `large` (en otro catálogo aparece `big`) |
| `topic` | `accounts` (o `deficit`), `services`, `jobs`, `environment` |
| `motion`, `condition` | `health`, `sport`, `park`, `housing`, `commerce`, `lower-tax` |
| `promise`, `items` | `health`, `sport`, `housing`, `lower-tax`, `green`, `jobs`, `park`, `culture` |
| `action` (de `campaign-action`) | `door-to-door`, `rally`, `social-media`, `mailing`, `sector-meeting`, `radio-debate`, `fundraiser` |
| `collective` | `ampa`, `mayores`, `comercio`, `jovenes` |
| `tone` | `data`, `attack`, `close` |
| `way` (de `opposition-clue`) | `papers`, `neighbours`, `insider` |
| `area` (de `pact-offer`) | `hacienda`, `trabajo`, `educacion`, `fomento` |
| `answer` (de `private-answer`) | `yes`, `terms`, `no` |
| `answer` (de `answer-initiative`) | `answer`, `reject`; el de aceptar una moción no se ha visto |
| `event` | `<asunto>@<día>`, como en `state.decision` |

No se han encontrado los valores de `kind` (`street-works`), `approach`, `stance`, `theme`, `tents`, `proposal`, `part`, `zone`, `file` ni `line`. Los `id`, `projectId`, `parcelId`, `loanId`, `to`, `from` y `party` son identificadores que salen del estado de la partida (`./civ.py get /api/game`).

Cada orden que el juego acepta queda apuntada en `verificadas.jsonl`, para ir marcando aquí las que funcionan.

## Decisiones y cuentas

| Orden | Campos |
|---|---|
| `resolve-decision` | `event`, `option` |
| `set-tax` | `level` |
| `toggle-policy` | `policy` |
| `repay-loan` | `loanId`, `part` |
| `refinance-loan` | `loanId` |
| `private-answer` | `answer`, `id` |
| `plan-festival` | `size`, `tents`, `theme` |
| `regional-grant` | `proposal` |

## Obras y suelo

| Orden | Campos |
|---|---|
| `start-construction` | `aid`, `building`, `loan`, `loanShare`, `parcelId`, `province` |
| `cancel-construction` | `projectId` |
| `upgrade-project` | `projectId` |
| `renovate-project` | `projectId` |
| `demolish` | `projectId` |
| `rezone-land` | `size` |
| `ask-work-aid` | `building` |
| `request-health` | `parcelId` |
| `buy-ambulance` | `projectId` |
| `street-works` | `kind` |

## Transporte

| Orden | Campos |
|---|---|
| `bus-line` | `line` |
| `train-line` | `line` |
| `remove-line` | `id` |

## Alcaldía

| Orden | Campos |
|---|---|
| `mayor-audience` | `group` |
| `mayor-appearance` | `topic` |
| `answer-initiative` | `answer`, `id` |
| `answer-accusation` | `id` |
| `petition-answer` | `id`, `yes` |
| `review-proposal` | `approve`, `id` |
| `visit-neighbours` | `approach`, `projectId` |

## Campaña y elecciones

| Orden | Campos |
|---|---|
| `present-programme` | `items` |
| `make-promise` | `promise` |
| `campaign-action` | `action`, `group` |
| `campaign-posters` | — |
| `collective-act` | `collective` |
| `debate-answer` | `option`, `question` |
| `debate-tone` | `question`, `tone` |
| `cast-ballot` | `list` |

## Pactos y coaliciones

| Orden | Campos |
|---|---|
| `pact-offer` | `area`, `condition`, `to` |
| `pact-accept` | `from` |
| `pact-withdraw` | `to` |
| `pact-break` | — |
| `pact-ai` | `motion`, `party` |
| `form-pact` | `party` |
| `alliance-offer` | `to` |
| `alliance-accept` | `from` |
| `alliance-leave` | `with` |
| `leave-government` | `by` |

## Oposición

| Orden | Campos |
|---|---|
| `opposition-motion` | `motion` |
| `opposition-question` | `topic` |
| `second-initiative` | `id` |
| `withdraw-initiative` | `id` |
| `street-work` | `group` |
| `press-conference` | `topic` |
| `demonstration` | `topic` |
| `opposition-theme` | `topic` |
| `petition-start` | `motion` |
| `petition-deliver` | — |
| `opposition-investigate` | `file` |
| `opposition-clue` | `file`, `way` |
| `opposition-reveal` | `file` |
| `opposition-drop` | `file` |
| `opposition-stance` | `stance` |
| `appearance-reply` | — |
| `nucleus-pledge` | `zone` |
| `propose-build` | `building`, `by`, `parcelId` |

## Censura

| Orden | Campos |
|---|---|
| `censure-motion` | — |
| `censure-ai` | `motion`, `party` |
| `censure-shield` | `motion`, `party` |

## Otros

| Orden | Campos |
|---|---|
| `set-name` | `name` |
| `set-player-governs` | `level`, `on` |
