# Estado del proyecto

## Trabajo en curso

Etapa 0 (factibilidad), pasos 3 a 5. La automatización `.github/workflows/factibilidad.yml` corre `scripts/factibilidad.py` sobre una muestra de 50 proyectos: lectura de los PDF (con OCR), detectores automáticos y trámite. Publica el informe en la issue "Informe de factibilidad" y deja el detalle por proyecto como archivos de la corrida.

## Hecho

- **2/12/2026. Fase 0 (relevamiento).**
  - Benchmark de iniciativas parecidas en `docs/benchmark.md`.
  - Prueba de la API del Congreso desde la PC del autor: lista de proyectos, PDF y cantidades por estado.
  - Lectura de los arts. 106 y 107 del Reglamento de la Cámara de Diputados y de la sentencia del TC.
  - Decisiones del autor: nombre "Costo de Ley", todo en GitHub, calificación del análisis como centro del producto, aprobación de las Etapas 0 y 1.
- **2/12/2026.** Se creó el repositorio público con el plan, las reglas (`CLAUDE.md`) y la prueba de acceso.
- **2/12/2026. Etapa 0, paso 1 superado:** la API del Congreso responde desde los servidores de GitHub (issue #1).
- **2/12/2026. Etapa 0, paso 2 superado desde la PC:** la ficha de cada proyecto (`/expediente`, con el cifrado del portal en `scripts/congreso.py`) responde. Trae el trámite completo y los ids de los PDF de cada etapa: proyecto, dictamen, votación, autógrafa y ley publicada.

## Próxima tarea

1. Leer el informe de la muestra.
2. Control a mano de los detectores: Claude revisa los 50 casos contra el texto y el autor revisa 10 al azar. Hace falta acertar en al menos el 95% de los casos.
3. Pasos 6 (Reglamento del Senado y guía de costo-beneficio) y 7 (dónde publica el MEF sus estimaciones).
4. Informe final de factibilidad y paso a la Etapa 1.

## Pendiente del autor

- Instalar la app de Claude para GitHub con acceso a `costo-de-ley` y a `datina`: https://github.com/apps/claude
