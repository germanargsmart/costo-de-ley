# Plan: monitor que califica el análisis de costo de los proyectos de ley (Perú, todo en GitHub)

## Contexto y decisiones del autor (2/12/2026)

- **Pregunta del proyecto:** "¿Cuál es el impacto de tu proyecto y cuánto le cuesta al contribuyente?". Las inspiraciones son la columna de Milagros Campos (Perú21) y el caso de la Ley de Alquileres argentina.
- **Decisiones:**
  - sitio nuevo sobre la base técnica de Datina;
  - Perú primero, Argentina después;
  - todos los proyectos presentados;
  - IA con revisión humana;
  - todo en GitHub, nada en la PC.
- **Decisión nueva, tomada con el benchmark** (`docs/benchmark.md`): **el centro del producto es calificar el análisis de costo de cada proyecto.** El costo se muestra cuando existe una cifra defendible: oficial con fuente, o propia con método. Si no, dice "no estimado" y por qué.
- **El autor no programa.** Claude construye en sesiones en la nube. El autor decide y aprueba desde el navegador o el celular.
- **Público (es una propuesta, no está confirmada):** periodistas y asesores parlamentarios en primer lugar, porque amplifican. Los ciudadanos llegan a través de ellos.

## La vara: lo que pide el propio Congreso

Para que el monitor sea neutral, mide cada proyecto con las reglas del Congreso y del Tribunal Constitucional, no con una opinión propia. **Se aplica la misma vara a todos los proponentes,** el Poder Ejecutivo incluido.

- **Art. 106 del Reglamento de la Cámara de Diputados (2026), verificado en el texto.** Cada proposición debe ponderar su impacto con un análisis costo-beneficio. Ese análisis tiene que incluir actores y grupos afectados, efectos monetarios y no monetarios, impacto económico y, cuando corresponda, impacto presupuestal y ambiental. Los dictámenes deben incluir lo mismo.
- **Art. 107 a) del mismo reglamento:** las proposiciones de los diputados no pueden crear ni aumentar gasto público.
- **Sentencia del TC 00018-2023-PI/TC (16/06/2026):** si un proyecto de congresista aumenta el gasto, debe identificar la fuente de financiamiento en su análisis costo-beneficio. Además, la comisión debe pedir un informe de sostenibilidad fiscal al Ejecutivo antes de dictaminar.
- **Reglamento del Senado (Resolución Legislativa 006-2025-2026-CR), verificado en el texto el 2/12/2026:**
  - el art. 109 pide para las proposiciones solo sumilla, problema y exposición de motivos, y texto normativo. **No exige análisis costo-beneficio en la proposición**;
  - el art. 140 f) sí lo exige **en los dictámenes**, con el mismo contenido que el art. 106 de Diputados.

  En consecuencia, la pauta se aplica a las proposiciones de Diputados y a los dictámenes de las dos cámaras. Para una proposición del Senado, el análisis de la proposición queda "no exigido".
- **Guía para la aplicación del análisis costo-beneficio** (Oficina de Calidad Legislativa, noviembre de 2024, leída). URL: `https://www3.congreso.gob.pe/Docs/calidadlegislativa/files/instrumentos_metodologicos/guia_para_aplicación__analisis_costo_beneficio.pdf`.
  - Pide dos matrices: una de problema, actores, objetivos, alternativas e indicadores, y otra de costos y beneficios, monetarios y no monetarios, por actor.
  - Su Anexo II trae una lista de verificación de 8 ítems por sí o no.
  - Ningún ítem pide costo fiscal ni fuente de financiamiento. Esos dos criterios los agrega la pauta, desde el art. 106 y el TC.
  - Fue escrita para el reglamento de cámara única. No se encontró una versión bicameral.

**Pauta de calificación (borrador; se acuerda con vos en la Etapa 2):**

| Criterio | De dónde sale | Cómo se determina |
|---|---|---|
| ¿Trae sección de costo-beneficio? | Art. 106 | Automático |
| ¿Usa la fórmula "no irroga gasto" u otra equivalente? (es un hecho del texto, no una calificación) | Práctica documentada | Automático |
| ¿Menciona cifras en soles? | Art. 106 (efectos monetarios) | Automático |
| ¿Identifica actores y grupos afectados? | Art. 106 | IA y revisión |
| ¿Cuantifica los efectos monetarios? ¿Describe los no monetarios? | Art. 106 | IA y revisión |
| ¿Analiza el impacto presupuestal cuando corresponde? | Art. 106 y TC | IA y revisión |
| Si aumenta el gasto, ¿identifica la fuente de financiamiento? | TC (solo proyectos de congresistas) | IA y revisión |
| ¿Considera costos para privados (precios, obligaciones)? | Art. 106 (impacto económico) | IA y revisión |
| ¿El dictamen cita un informe de sostenibilidad fiscal? | TC (solo proyectos de congresistas) | Se muestra solo si la revisión determinó que el proyecto aumenta el gasto, y solo si los dictámenes se pueden leer |

**Reglas de la pauta:**
- Cada criterio se responde "cumple", "cumple en parte", "no cumple" o "no aplica", siempre con la cita textual que lo respalda.
- Los criterios del TC son "no aplica" para los proyectos del Poder Ejecutivo: 173 de los 1.023 de Diputados.
- Nunca se usan las palabras "inconstitucional" ni "ilegal".
- La prohibición de gasto del art. 107 a) se explica en la metodología. No va en la ficha junto a un "aumenta el gasto: sí", porque juntos se leerían como la acusación que el plan evita.
- Hay tres estados distintos de "no trae análisis": "texto no legible" (escaneo sin leer), "sección no detectada" y "sin análisis". Las cifras de portada cuentan solo los proyectos legibles.

## Qué ve el lector en cada ficha

1. **Los datos oficiales del proyecto.**
2. **"¿Dice cuánto cuesta?"**: los criterios automáticos, publicados solos.
3. **"Calificación del análisis"**: los criterios que requieren juicio. Se publica solo después de tu aprobación. En los proyectos que no entran en la revisión, la ficha dice "calificación completa no realizada".
4. **"Costo"**: una cifra oficial con su fuente (MEF, Consejo Fiscal, informe de sostenibilidad), una cifra propia con método, o "no estimado, y por qué".

## Cuánto trabajo de revisión te toca

**Lo que mide la API al 2/12/2026, período 2026-2031:**

| Cámara | Total | Estado |
|---|---|---|
| Diputados | 1.023 | 821 en comisión, 95 archivados de plano, 28 remitidos al Senado, 23 en agenda del Pleno, 23 presentados, 14 con dictamen, 4 aprobados, 1 publicado y 14 retirados o archivados |
| Senado | 33 | 16 en comisión y 14 ya publicados como ley |

Diputados recibe unos 55 proyectos por semana. **Revisar todo sería demasiado, así que la calificación completa no va a todos los proyectos:**

- **Todos los proyectos** reciben los criterios automáticos, publicados solos.
- **La calificación completa se revisa en dos grupos:**
  - **Los proyectos que avanzan:** con dictamen, en agenda, remitidos al Senado, aprobados o publicados. Hoy son unos 70 a 85 en cuatro meses, **unos 5 por semana**. Con la IA proponiendo y vos aprobando, estimo menos de una hora por semana.
  - **Una muestra al azar del resto,** elegida por código entre los proyectos legibles. Sirve para decir cómo son todos los análisis. La cifra se publica acumulada y con su margen de error. Con 10 por mes, a los 6 meses el margen es de unos ±13 puntos. Para ±10 puntos hacen falta unos 100 (por ejemplo, 25 por mes durante 4 meses). El tamaño lo elegís vos en la Etapa 2.

## Arquitectura y costos

- **Repositorio público:** descarga del Congreso, lectura de los PDF, criterios automáticos, juicios ya aprobados y el sitio publicado en GitHub Pages. Es gratis.
- **Repositorio privado, desde la Etapa 2:** los borradores de la IA y la revisión semanal en una issue con casillas. Gratis dentro de la cuota incluida. Sin método de pago cargado, al agotarse se frena; con tarjeta, hay que fijar el presupuesto en cero.
- **No se guardan** los PDF (se enlaza el oficial) ni el sitio armado. El texto extraído se guarda comprimido en el repositorio público.
- **Claude trabaja en sesiones en la nube,** si tu plan de Claude las incluye. Usan los límites del plan. La app de Claude para GitHub necesita acceso a este proyecto y al repositorio de Datina.
- **Único costo inevitable: la API de Claude, desde la Etapa 2.** Se paga aparte del plan. Como referencia, la estimación anterior era de US$ 120 a 400 por año según el modelo, para leer todos los proyectos. Calificar solo lo que avanza, más una muestra, debería costar menos. Se mide al comienzo de la Etapa 2 y el modelo lo elegís vos.

## Fase 0 (hecha): relevamiento

- **Benchmark:** `docs/benchmark.md`.
- **API del Congreso probada desde la PC:** ver el anexo.
- **Reglamento de Diputados 2026:** artículos 106 y 107 leídos.
- **Sentencia del TC:** leída en su texto.

## Etapas

Cada etapa trae una parte para vos y un bloque "Para la sesión de Claude", para que una sesión nueva pueda seguir sin depender de esta conversación. Las duraciones son estimaciones. Este plan pide aprobación para las **Etapas 0 y 1**.

### Etapa 0. Factibilidad: ¿se pueden leer los datos desde GitHub? (1 a 2 semanas, sin IA)

**Vos:**
- elegís el nombre;
- creás el repositorio público;
- instalás la app de Claude para GitHub;
- leés el informe.

**Ves:** una issue "Informe de factibilidad" que dice si se sigue o no.

**Se verifica, en este orden:**
1. **Acceso:** que la lista de proyectos responda desde los servidores de GitHub. Si no responde, se frena todo y se decide con vos.
2. **Ficha de cada proyecto:** que responda la ficha (`/expediente`) o una consulta sin cifrado que dé los ids de los archivos.
3. **PDF:** qué parte son escaneos y si la lectura de texto (OCR) los resuelve.
4. **Detección automática:** sobre 50 proyectos, comparo lo que marcan los detectores (sección presente, fórmula "no irroga gasto", cifras en soles) con lo que dice el texto. Vos controlás 10 de esos casos al azar. Hace falta acertar en al menos el 95% de los casos antes de mandar cualquier cifra a periodistas.
5. **Trámite:** confirmar el ritmo de proyectos que avanzan (hoy unos 5 por semana) y si los dictámenes se pueden leer.
6. **Normas:** el Reglamento del Senado y la guía de costo-beneficio del Congreso. **Hecho el 2/12/2026:** ver "La vara".
7. **MEF:** dónde publica sus estimaciones de costo y si son proyecto por proyecto. **Hecho el 2/12/2026, sin tabla:**
   - Ni el MEF ni el Consejo Fiscal publican una tabla descargable de costos por proyecto o por ley.
   - El MEF opina sobre algunos proyectos con oficios en PDF que el Congreso aloja en el mismo servicio de archivos. Se usan como señal (si existe la opinión, su fecha y su conclusión), no como cifra.
   - El anexo de la Nota de Discusión 01-2025 del Consejo Fiscal lista 229 leyes (2021 a octubre de 2025) con impacto fiscal adverso y su forma de aprobación (regular, insistencia o allanamiento), sin montos.
   - Para la Etapa 3, el costo oficial va a salir de documentos sueltos, no de una base.

**Para la sesión de Claude:**
- **Leer primero:** el plan, el benchmark, el anexo técnico y el CLAUDE.md de Datina.
- **Copiar de:** el patrón `FUENTES`, `VALIDA` y `_registro.csv` de `scripts/01_descargar.py` de Datina.
- **Verificar:**
  - la automatización corre en verde en Actions;
  - los totales coinciden con los del Congreso para cada cámara y período;
  - el informe trae una cifra para cada uno de los 7 puntos.
- **No hacer:**
  - inventar endpoints;
  - correr nada en la PC del autor;
  - guardar PDF en el repositorio;
  - hacer más de un pedido por segundo al Congreso.

### Etapa 1. Sitio automático con "¿Dice cuánto cuesta?" (2 a 3 semanas, sin IA)

**Vos:** activás GitHub Pages (un clic) y revisás el sitio.

**Ves:**
- el sitio actualizado todos los días;
- una ficha por proyecto con los criterios automáticos;
- un buscador;
- una portada con preguntas:
  - "¿Cuántos proyectos se presentan por semana?"
  - "¿Cuántos mencionan cifras en soles?"
  - "¿Cuántos usan la fórmula 'no irroga gasto'?"
- una página de metodología con la pauta.

**Prueba de público:** con la cifra de portada se arma un primer informe mensual. Lo mandás vos a 3 a 5 periodistas, para medir si lo retoman.

**Para la sesión de Claude:**
- **Leer primero:** `ESTADO.md` y el informe de la Etapa 0.
- **Copiar de:** `scripts/servir.py`, `scripts/cdp.mjs` y la base de `scripts/prueba_paginas.mjs` de Datina. Las reglas de redacción, del CLAUDE.md de Datina.
- **Verificar:**
  - los conteos coinciden con el Congreso;
  - cada cifra de portada dice sobre cuántos proyectos legibles se calculó;
  - el aviso de fallas llega cuando se provoca una falla de prueba;
  - el tamaño del sitio y el tiempo de publicación quedan dentro de los límites de Pages (1 GB y 10 minutos).
- **No hacer:**
  - publicar juicios;
  - usar adjetivos;
  - armar rankings de legisladores;
  - escribir años o cifras a mano en los textos.

### Etapas siguientes (esquema)

- **Etapa 2. Calificación con IA y revisión.**
  - **Prueba de entrada:**
    - acordás la pauta y el umbral de coincidencia antes de etiquetar;
    - calificás 30 análisis sin ver a la IA. Los 30 se eligen variados: fórmulas vacías, análisis con cifras, del Ejecutivo, de las dos cámaras y escaneos;
    - comparo la IA con tu calificación, criterio por criterio, probando dos modelos.
  - **Después:** cada lunes recibís una issue privada con casillas. Solo cuentan tus aprobaciones.
  - **Una sola vez hacés:** cargar saldo en la API, guardar la clave como secreto en GitHub y crear el permiso de publicación hacia el repositorio público.
- **Etapa 3. Costo donde hay una cifra defendible.**
  - Reutilizar las estimaciones del MEF, del Consejo Fiscal y de los informes de sostenibilidad. Costear por cuenta propia solo de forma selectiva.
  - Plantilla única: mejor estimación, rango, horizonte, quién paga e incertidumbre en tres niveles.
  - Formas de mostrarlo: soles por año, porcentaje del PBI y soles por habitante.
- **Etapa 4. "¿Qué pasó después?":** casos de evaluación ex post. Candidatos por verificar: el tope a las tasas de interés y los retiros de fondos de las AFP.
- **Etapa 5. Argentina.** Depende de algo no verificado: si los proyectos argentinos traen alguna declaración de costo que se pueda calificar. Existe el art. 38 de la Ley 24.156, pero el análisis costo-beneficio no es obligatorio. Si no la traen, la pauta se adapta.

## Pasos que solo podés hacer vos

| Etapa | Paso |
|---|---|
| 0 | Elegir el nombre, crear el repositorio público e instalar la app de Claude para GitHub (unos 5 minutos) |
| 1 | Activar Pages. Enviar el informe mensual a periodistas |
| 2 | Crear el repositorio privado. Acordar la pauta y calificar 30 análisis (unas 2 horas). Cargar saldo en la API y la clave. Crear el permiso de publicación |

## Verificación general

- Los conteos coinciden con el Congreso y con sus informes mensuales de estadística.
- Ningún juicio se publica sin tu aprobación. Una prueba automática frena el armado si aparece uno.
- Cada cita de la IA tiene que estar en el texto del proyecto. Si no está, vuelve a revisión.
- Los detectores automáticos se controlan a mano antes de publicar cifras.
- Los datos sin fuente primaria confirmada no se publican.

## Anexo técnico (para Claude)

- **API del Congreso** (`https://api.congreso.gob.pe/spley-portal-service`). Probada el 2/12/2026, solo desde la PC del autor:
  - `GET /periodo-parlamentario`;
  - `POST /proyecto-ley/lista-con-filtro` con `{perParId, perLegId, codTipoParl: D|S|C, pageSize, rowStart}`. Devuelve `desEstado` y está en UTF-8. En 2026-2031: D 1023, S 33. En 2021-2026: C 14.864;
  - `GET /archivo/{base64(id)}/pdf`.
- **Leído en el código del portal, sin probar:**
  - `GET /expediente/{AES-ECB(año)}/{AES-ECB(id)}?codTipoParl=`, con la clave publicada en el JavaScript del portal;
  - `/dictamen/lista-con-filtro` y `/proyecto-ley/periodo/{t}/parlamentario/{e}`.
- **Reglamentos:**
  - Diputados: `https://bicameral.congreso.gob.pe/wp-content/uploads/2026/07/Reglamento-de-la-Camara-de-Diputados.pdf`. Parte del texto sale con la codificación de letras corrida: hay que extraerlo con pdftotext y revisar.
  - Senado: `https://bicameral.congreso.gob.pe/wp-content/uploads/2026/07/Reglamento-del-Senado-de-la-Republica.pdf`. Tiene el mismo problema de codificación.
- **PDF:** en la muestra de dos proyectos hubo un escaneo y uno con texto. OCR con Tesseract en español, en las Actions del repositorio público.
- **Sitio:** Python con Jinja2 en Actions, publicado con `actions/deploy-pages`. Datos en JSON o CSV partidos por mes, con la versión de cada proyecto.
- **IA:** Message Batches con salida estructurada. Los resultados se guardan según el texto y la versión de la pauta. Las citas se controlan comparando con el texto, sin usar la función de citas de la API.
- **Revisión:** la automatización que publica solo actúa sobre ediciones y comentarios del dueño del repositorio.
- **Actualización:** una vez por día. Los commits diarios evitan que GitHub desactive las tareas programadas tras 60 días sin actividad.
- **Prohibido en todo el proyecto:**
  - inventar endpoints o parámetros;
  - cifras de memoria;
  - publicar juicios sin aprobar;
  - las palabras "inconstitucional" o "ilegal";
  - rankings de legisladores;
  - guardar PDF o el sitio armado en git;
  - modificar el repositorio de Datina, que es solo de lectura.
