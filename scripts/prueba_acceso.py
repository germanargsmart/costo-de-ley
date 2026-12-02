"""Etapa 0, paso 1: ¿el Congreso del Perú responde desde los servidores de GitHub?

Pide a la API pública del portal de proyectos de ley (la misma que usa su sitio web):
  1. la lista de períodos parlamentarios,
  2. la cantidad de proyectos por cámara del período 2026-2031 y del período 2021-2026,
  3. un PDF de un proyecto conocido.

Escribe un informe en Markdown y termina con error si alguna prueba esencial falla.
Solo usa la biblioteca estándar de Python. Hace como máximo un pedido por segundo.

Uso: python scripts/prueba_acceso.py --salida informe.md
"""

import argparse
import base64
import datetime
import json
import time
import urllib.error
import urllib.request

API = "https://api.congreso.gob.pe/spley-portal-service"
AGENTE = "Mozilla/5.0 (compatible; costo-de-ley/0.1)"
PAUSA = 1.0  # segundos entre pedidos
# PDF de la proposición 01023-2026-2031-CD (Diputados, presentada el 2/12/2026), visto en el portal
ARCHIVO_PRUEBA = 417071


def pedir(url, cuerpo=None, intentos=3):
    """Devuelve (estado_http, tipo_de_contenido, bytes, segundos). estado 0 = sin conexión."""
    datos = json.dumps(cuerpo).encode("utf-8") if cuerpo is not None else None
    encabezados = {"User-Agent": AGENTE, "Accept": "application/json, application/pdf, */*"}
    if datos is not None:
        encabezados["Content-Type"] = "application/json"
    ultimo = (0, "", b"", 0.0)
    for intento in range(intentos):
        inicio = time.monotonic()
        try:
            req = urllib.request.Request(url, data=datos, headers=encabezados)
            with urllib.request.urlopen(req, timeout=60) as r:
                cuerpo_resp = r.read()
                return r.status, r.headers.get("Content-Type", ""), cuerpo_resp, time.monotonic() - inicio
        except urllib.error.HTTPError as e:
            ultimo = (e.code, e.headers.get("Content-Type", "") if e.headers else "", e.read() or b"", time.monotonic() - inicio)
            if e.code in (401, 403, 404):
                return ultimo  # no tiene sentido reintentar
        except Exception as e:  # sin conexión, tiempo agotado, certificado
            ultimo = (0, type(e).__name__, str(e).encode("utf-8"), time.monotonic() - inicio)
        time.sleep(PAUSA * (intento + 2))
    return ultimo


def total_proyectos(periodo, camara):
    cuerpo = {"perParId": periodo, "perLegId": None, "codTipoParl": camara,
              "pageSize": 5, "rowStart": 0, "conAcumulado": False}
    estado, tipo, datos, seg = pedir(f"{API}/proyecto-ley/lista-con-filtro", cuerpo)
    total = None
    if estado == 200:
        try:
            total = json.loads(datos.decode("utf-8"))["data"]["rowsTotal"]
        except Exception:
            total = None
    return estado, total, seg


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--salida", default="informe.md")
    args = ap.parse_args()

    filas = []  # (prueba, esencial, ok, detalle)

    # 1. Períodos
    estado, tipo, datos, seg = pedir(f"{API}/periodo-parlamentario")
    periodos = []
    if estado == 200:
        try:
            periodos = [p["desPerParAbrev"] for p in json.loads(datos.decode("utf-8"))["data"]]
        except Exception:
            pass
    filas.append(("Lista de períodos parlamentarios", True, estado == 200 and bool(periodos),
                  f"HTTP {estado}, {seg:.1f} s. Períodos: {', '.join(periodos) or 'ninguno'}"))
    time.sleep(PAUSA)

    # 2. Totales por cámara
    for periodo, camara, nombre in [(2026, "D", "Diputados 2026-2031"), (2026, "S", "Senado 2026-2031"),
                                    (2021, "C", "Congreso unicameral 2021-2026")]:
        estado, total, seg = total_proyectos(periodo, camara)
        filas.append((f"Cantidad de proyectos: {nombre}", True, estado == 200 and total is not None,
                      f"HTTP {estado}, {seg:.1f} s. Total: {total if total is not None else 'sin dato'}"))
        time.sleep(PAUSA)

    # 3. Un PDF conocido
    ident = base64.b64encode(str(ARCHIVO_PRUEBA).encode()).decode()
    estado, tipo, datos, seg = pedir(f"{API}/archivo/{ident}/pdf")
    es_pdf = estado == 200 and datos[:5] == b"%PDF-"
    filas.append(("Descarga de un PDF de proyecto", True, es_pdf,
                  f"HTTP {estado}, {seg:.1f} s. Tipo: {tipo or 'sin dato'}. Tamaño: {len(datos) / 1e6:.1f} MB. "
                  f"{'Es un PDF' if es_pdf else 'No es un PDF'}"))

    todo_ok = all(ok for _, esencial, ok, _ in filas if esencial)
    ahora = datetime.datetime.now(datetime.timezone.utc).strftime("%d/%m/%Y %H:%M UTC")
    lineas = [
        "## Etapa 0, paso 1: ¿el Congreso responde desde los servidores de GitHub?",
        "",
        f"Corrida del {ahora}.",
        "",
        ("**Resultado: sí.** El Congreso responde desde GitHub, así que el proyecto puede funcionar sin nada en la PC."
         if todo_ok else
         "**Resultado: no del todo.** Alguna prueba esencial falló. Hay que decidir con el autor antes de seguir."),
        "",
        "| Prueba | Resultado | Detalle |",
        "|---|---|---|",
    ]
    for prueba, esencial, ok, detalle in filas:
        lineas.append(f"| {prueba} | {'Funciona' if ok else 'Falla'} | {detalle} |")
    lineas += ["", "Qué significa cada código: HTTP 200 es respuesta correcta, 403 es acceso rechazado, 0 es sin conexión."]

    with open(args.salida, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lineas) + "\n")
    print("\n".join(lineas))
    raise SystemExit(0 if todo_ok else 1)


if __name__ == "__main__":
    main()
