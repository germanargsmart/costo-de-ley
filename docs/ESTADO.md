# Estado del proyecto

## Trabajo en curso

Etapa 0 (factibilidad): control a mano de los detectores. Los primeros resultados están en la issue "Informe de factibilidad" (corrida 46952011427).

## Hecho

- **2/12/2026. Fase 0 (relevamiento).**
  - Benchmark de iniciativas parecidas en `docs/benchmark.md`.
  - Prueba de la API del Congreso desde la PC del autor: lista de proyectos, PDF y cantidades por estado.
  - Lectura de los arts. 106 y 107 del Reglamento de la Cámara de Diputados y de la sentencia del TC.
  - Decisiones del autor: nombre "Costo de Ley", todo en GitHub, calificación del análisis como centro del producto, aprobación de las Etapas 0 y 1.
- **2/12/2026.** Se creó el repositorio público con el plan, las reglas (`CLAUDE.md`) y la prueba de acceso.
- **2/12/2026. Etapa 0, paso 1 superado:** la API del Congreso responde desde los servidores de GitHub (issue #1).
- **2/12/2026. Etapa 0, paso 2 superado desde la PC:** la ficha de cada proyecto (`/expediente`, con el cifrado del portal en `scripts/congreso.py`) responde. Trae el trámite completo y los ids de los PDF de cada etapa: proyecto, dictamen, votación, autógrafa y ley publicada.

- **2/12/2026. Etapa 0, pasos 2 a 5 sobre una muestra de 50 proyectos (corrida 46952011427, 19 minutos):**
  - 50 de 50 fichas y PDF descargados;
  - 32 textos leídos directo del PDF y 18 escaneos leídos con OCR (mediana de 40 segundos por documento);
  - 85 proyectos que avanzan en el período, unos 4,6 por semana;
  - 14 dictámenes legibles en la muestra: 13 traen sección de costo-beneficio y 1 menciona "sostenibilidad fiscal".
- **2/12/2026. Pasos 6 y 7:**
  - El Reglamento del Senado no exige análisis costo-beneficio en la proposición (art. 109), pero sí en los dictámenes (art. 140 f).
  - Se encontró la guía de costo-beneficio del Congreso (URL en `docs/PLAN.md`).
  - Ni el MEF ni el Consejo Fiscal publican costos por proyecto en una tabla.
- **3/12/2026. Primer control a mano de los detectores:** 15 de 50 proyectos dieron "sin sección de costo-beneficio".
  - 11 son del Poder Ejecutivo.
  - En varios casos el script leyó **el documento equivocado**: el oficio de remisión, la nota de "actualización" de un proyecto del período anterior, o el oficio de Diputados al Senado, en vez del texto del proyecto.
  - En un PDF de 78 páginas, el OCR leyó solo las primeras 40.
  - **Por eso el 70% de proyectos con sección todavía no es una cifra confiable.**

## Próxima tarea

1. Corregir la elección del documento en `scripts/factibilidad.py`:
   - revisar todos los archivos del primer trámite y elegir el que trae el texto del proyecto, no el oficio;
   - en los proyectos remitidos al Senado, usar el expediente;
   - en los PDF largos, hacer OCR también de las últimas páginas, donde suele estar el análisis.
2. Volver a correr la muestra con la misma semilla y repetir el control: Claude revisa los 50 casos y el autor revisa 10 al azar. Hace falta acertar en al menos el 95%.
3. Informe final de factibilidad y paso a la Etapa 1.

## Pendiente del autor

- Instalar la app de Claude para GitHub con acceso a `costo-de-ley` y a `datina`: https://github.com/apps/claude
