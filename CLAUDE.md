# Costo de Ley

Monitor del Congreso del Perú. Su objetivo es calificar el análisis de costo-beneficio que trae cada proyecto de ley y mostrar cuánto cuesta cada uno cuando existe una cifra defendible. La vara de la calificación no es propia del sitio: la fija el art. 106 del Reglamento de la Cámara de Diputados (2026) junto con la sentencia del Tribunal Constitucional 00018-2023-PI/TC. El plan completo está en `docs/PLAN.md` y el relevamiento de iniciativas parecidas en `docs/benchmark.md`.

El autor no programa. Claude Code hace el trabajo técnico, explica cada cambio en lenguaje simple y verifica el resultado antes de darlo por terminado. El autor decide y aprueba desde el navegador o el celular.

## Al empezar una sesión

1. Leer `docs/ESTADO.md` para saber qué se hizo y cuál es la próxima tarea. Después, leer en `docs/PLAN.md` la etapa en curso y su bloque "Para la sesión de Claude".
2. Hacer un solo cambio funcional por commit. El informe final es breve: qué archivos cambiaron, qué se hizo, cómo se probó, qué riesgos quedan y cuál es la tarea siguiente.
3. Actualizar `docs/ESTADO.md` al terminar.

## Todo en GitHub

- El trabajo vive en este repositorio y en GitHub Actions. En la PC del autor no se deja nada: ni copias de trabajo, ni tareas programadas, ni datos.
- Hasta la Etapa 2 todo es público. La revisión de los juicios de la IA va a vivir en un repositorio privado aparte, `costo-de-ley-revision`.
- Cambios de infraestructura (repositorios, secretos, Pages, permisos, pagos): siempre los aprueba el autor.

## Reglas de datos

- La API del Congreso se describe en el anexo técnico de `docs/PLAN.md`. Solo se usan endpoints que ya se vieron responder. Lo leído en el código del portal se marca "sin probar" hasta que responda.
- Como máximo un pedido por segundo al Congreso, y siempre con el User-Agent genérico de `scripts/prueba_acceso.py`.
- No se guardan PDF ni el sitio armado en git. El texto extraído se guarda comprimido.
- Ninguna cifra sale de la memoria: toda cifra lleva su fuente, su fecha y su universo (sobre cuántos proyectos se calculó).
- Los textos que no se pudieron leer (escaneos), la sección no detectada y la ausencia de análisis son tres estados distintos. Las cifras de portada cuentan solo los proyectos legibles.

## Reglas de la calificación

- Se aplica la misma pauta a todos los proponentes, también al Poder Ejecutivo. Los criterios del TC no aplican a los proyectos del Ejecutivo.
- Cada criterio se responde "cumple", "cumple en parte", "no cumple" o "no aplica", siempre con la cita textual que lo respalda. Esa cita se verifica con código contra el texto extraído.
- Ningún juicio de la IA se publica sin la aprobación del autor.
- No se usan las palabras "inconstitucional" ni "ilegal". No se arman rankings de legisladores.

## Reglas de redacción (las mismas de Datina)

- Español rioplatense, tono neutro: describir, no adjetivar.
- Los títulos son preguntas concretas con respuesta cuantificable, nunca retóricas.
- Toda cifra dice qué mide, en qué unidad, de qué fecha y sobre qué población.
- No usar punto y coma en ningún texto visible.

## Prohibido

- Inventar endpoints, parámetros o cifras.
- Correr procesos en la PC del autor.
- Modificar el repositorio de Datina (`germanargsmart/datina`): solo se lee, para copiar patrones.
