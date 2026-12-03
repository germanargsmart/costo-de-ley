"""Etapa 0, pasos 2 a 5: prueba de factibilidad sobre una muestra de proyectos del período 2026-2031.

Para cada proyecto de la muestra:
  - pide la ficha (/expediente) y toma el PDF inicial y, si existe, el del dictamen;
  - extrae el texto con pdftotext y, si el texto no es legible, lo lee con OCR (tesseract, español);
  - corre los detectores automáticos: sección de costo-beneficio, fórmula "no irroga gasto",
    "con cargo al presupuesto institucional", cifras en soles, mención de la fuente de financiamiento;
  - en el dictamen busca si menciona un informe de sostenibilidad fiscal.
Además cuenta los proyectos por estado del trámite y por proponente.

Escribe un informe en Markdown, un JSON por proyecto y el texto extraído (comprimido) para el control a mano.
No guarda PDF. Como máximo un pedido por segundo (congreso.py).

Uso: python scripts/factibilidad.py --muestra 50 --salida informe.md --carpeta resultados
"""

import argparse
import collections
import datetime
import gzip
import json
import os
import random
import re
import shutil
import subprocess
import tempfile
import time

import congreso as c

SEMILLA = 20261202
INICIO_PERIODO = datetime.date(2026, 7, 27)
ESTADOS_QUE_AVANZAN = ("DICTAMEN", "AGENDA", "REMITID", "APROBADO", "PUBLICADA", "AUTÓGRAFA", "AUTOGRAFA")
MAX_PAGINAS_OCR = 40

# --- detectores (hechos del texto, no calificaciones) ---
RE_TITULO_ACB = re.compile(r"AN[ÁA]LISIS\s+(?:DE\s+|DEL\s+)?COSTO[\s\-–—]*BENEFICIO", re.I)
RE_FORMULA = re.compile(
    r"no\s+(?:irroga|genera|demanda|ocasiona|implica|requiere|representa|irrogar[áa])\s+(?:ning[uú]n\s+)?"
    r"(?:tipo\s+de\s+)?(?:gasto|costo|recursos|egreso|presupuesto)", re.I)
RE_SIN_RECURSOS = re.compile(r"sin\s+(?:demandar|irrogar|generar|requerir)\s+(?:recursos|gasto)", re.I)
RE_CARGO_INSTITUCIONAL = re.compile(r"con\s+cargo\s+(?:al|a\s+los|a\s+su|a\s+sus)\s+presupuestos?\s+institucional", re.I)
RE_SOLES = re.compile(r"(?:S/\s?\.?\s?\d)|(?:\d[\d.,]*\s*(?:millones\s+de\s+)?soles)", re.I)
RE_FUENTE = re.compile(r"fuente\s+de\s+financiamiento", re.I)
RE_SOSTENIBILIDAD = re.compile(r"sostenibilidad\s+fiscal", re.I)
RE_SIGUIENTE_TITULO = re.compile(r"\n\s*(?:[IVXLC]{1,6}|\d{1,2})[\.\)]\s+[A-ZÁÉÍÓÚÑ][A-ZÁÉÍÓÚÑ ,\-]{6,}\n")
PALABRAS_COMUNES = {"de", "la", "que", "el", "en", "los", "del", "las", "por", "con", "para", "se", "una", "un", "al", "es", "su", "a", "y"}


def legibilidad(texto, paginas):
    palabras = re.findall(r"[a-záéíóúñü]+", texto.lower())
    if not palabras:
        return 0.0, 0
    comunes = sum(1 for p in palabras if p in PALABRAS_COMUNES)
    return comunes / len(palabras), len(texto) // max(paginas, 1)


def es_legible(texto, paginas):
    proporcion, por_pagina = legibilidad(texto, paginas)
    return proporcion >= 0.18 and por_pagina >= 300


def paginas_pdf(ruta):
    try:
        salida = subprocess.run(["pdfinfo", ruta], capture_output=True, text=True, timeout=60).stdout
        m = re.search(r"Pages:\s+(\d+)", salida)
        return int(m.group(1)) if m else 0
    except Exception:
        return 0


def texto_pdf(ruta):
    try:
        return subprocess.run(["pdftotext", "-q", "-enc", "UTF-8", ruta, "-"], capture_output=True, timeout=120).stdout.decode("utf-8", "replace")
    except Exception:
        return ""


def tramos_ocr(paginas):
    """Páginas a leer con OCR. En los PDF largos, el principio y el final: el análisis costo-beneficio suele estar al final."""
    if paginas <= MAX_PAGINAS_OCR:
        return [(1, max(paginas, 1))]
    return [(1, 8), (paginas - (MAX_PAGINAS_OCR - 8) + 1, paginas)]


def texto_ocr(ruta, paginas):
    if not shutil.which("tesseract"):
        return "", "sin tesseract"
    with tempfile.TemporaryDirectory() as tmp:
        for n, (desde, hasta) in enumerate(tramos_ocr(paginas)):
            subprocess.run(["pdftoppm", "-r", "200", "-gray", "-png", "-f", str(desde), "-l", str(hasta), ruta,
                            os.path.join(tmp, f"t{n}")], capture_output=True, timeout=900)
        partes = []
        for img in sorted(os.listdir(tmp)):
            r = subprocess.run(["tesseract", os.path.join(tmp, img), "-", "-l", "spa"], capture_output=True, timeout=300)
            partes.append(r.stdout.decode("utf-8", "replace"))
        nota = "" if paginas <= MAX_PAGINAS_OCR else f"OCR de las páginas 1 a 8 y de las últimas {MAX_PAGINAS_OCR - 8} de {paginas}"
        return "\n".join(partes), nota


def leer_documento(id_archivo, sin_ocr=False):
    """Baja el PDF a un archivo temporal, extrae el texto y borra el PDF."""
    estado, tipo, datos = c.pedir(c.url_archivo(id_archivo), timeout=180)
    res = {"archivo_id": id_archivo, "http": estado, "mb": round(len(datos) / 1e6, 2)}
    if estado != 200 or datos[:5] != b"%PDF-":
        res.update(metodo="no descargado", legible=False, texto="")
        return res
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as f:
        f.write(datos)
        ruta = f.name
    try:
        paginas = paginas_pdf(ruta)
        texto = texto_pdf(ruta)
        res["paginas"] = paginas
        if es_legible(texto, paginas):
            res.update(metodo="texto del PDF", legible=True, texto=texto)
        elif sin_ocr:
            res.update(metodo="ilegible (OCR desactivado)", legible=False, texto=texto)
        else:
            inicio = time.monotonic()
            ocr, nota = texto_ocr(ruta, paginas)
            res["segundos_ocr"] = round(time.monotonic() - inicio, 1)
            if nota:
                res["nota"] = nota
            if es_legible(ocr, min(paginas, MAX_PAGINAS_OCR)):
                res.update(metodo="OCR", legible=True, texto=ocr)
            else:
                res.update(metodo="ilegible aun con OCR", legible=False, texto=ocr or texto)
    finally:
        os.unlink(ruta)
    return res


def seccion_acb(texto):
    """Devuelve el texto de la sección de costo-beneficio o None. Prefiere un título en mayúsculas."""
    candidatos = list(RE_TITULO_ACB.finditer(texto))
    if not candidatos:
        return None
    titulos = []
    for m in candidatos:
        linea_ini = texto.rfind("\n", 0, m.start()) + 1
        linea_fin = texto.find("\n", m.end())
        linea = texto[linea_ini: linea_fin if linea_fin > 0 else len(texto)]
        letras = [ch for ch in linea if ch.isalpha()]
        if letras and sum(ch.isupper() for ch in letras) / len(letras) > 0.7 and len(linea.strip()) < 90:
            titulos.append(m)
    m = (titulos or candidatos)[-1]
    resto = texto[m.end(): m.end() + 8000]
    sig = RE_SIGUIENTE_TITULO.search(resto)
    return resto[: sig.start()] if sig else resto


def detectores(texto):
    sec = seccion_acb(texto)
    ambito = sec if sec is not None else texto
    return {
        "seccion_detectada": sec is not None,
        "formula_no_gasto": bool(RE_FORMULA.search(ambito) or RE_SIN_RECURSOS.search(ambito)),
        "cargo_presupuesto_institucional": bool(RE_CARGO_INSTITUCIONAL.search(ambito)),
        "cifras_en_soles": bool(RE_SOLES.search(ambito)),
        "menciona_fuente_financiamiento": bool(RE_FUENTE.search(ambito)),
        "ambito": "sección" if sec is not None else "documento completo",
        "extracto_seccion": (sec or "")[:1500],
    }


def lista_completa(periodo, camara):
    estado, d = c.lista(periodo, camara, 0, 100)
    if not d:
        raise RuntimeError(f"La lista {camara} respondió HTTP {estado}")
    total = d["data"]["rowsTotal"]
    proyectos = list(d["data"]["proyectos"])
    while len(proyectos) < total:
        estado, d = c.lista(periodo, camara, len(proyectos), 100)
        nuevos = d["data"]["proyectos"] if d else []
        if not nuevos:
            break
        proyectos += nuevos
    return proyectos, total


def avanza(p):
    return any(k in (p.get("desEstado") or "").upper() for k in ESTADOS_QUE_AVANZAN)


def elegir_muestra(proyectos, n):
    azar = random.Random(SEMILLA)
    que_avanzan = [p for p in proyectos if avanza(p)]
    ejecutivo = [p for p in proyectos if "EJECUTIVO" in (p.get("desProponente") or "").upper() and not avanza(p)]
    resto = [p for p in proyectos if p not in que_avanzan and p not in ejecutivo]
    muestra = azar.sample(que_avanzan, min(len(que_avanzan), n * 3 // 10))
    muestra += azar.sample(ejecutivo, min(len(ejecutivo), n // 5))
    muestra += azar.sample(resto, min(len(resto), n - len(muestra)))
    return muestra


RE_DESC_PROYECTO = re.compile(r"^\s*P\.?\s?R?L\b|PROYECTO|PROPOSICI|PROPUESTA|EXPEDIENTE|MOTIVOS|EXPO\b", re.I)
RE_DESC_EXCLUIR = re.compile(r"OFICIO|DECRETO|TS_|VOTACI|ASISTENCIA|DICTAMEN|AUT[OÓ]GRAFA|^\s*\d+-LEY", re.I)
RE_MARCAS_PROYECTO = re.compile(r"EXPOSICI[ÓO]N\s+DE\s+MOTIVOS|F[ÓO]RMULA\s+LEGAL|Art[íi]culo\s+1[\.°º]?\s", re.I)
MAX_CANDIDATOS = 4


def candidatos_iniciales(exp):
    """Archivos de la etapa de presentación (antes del primer dictamen), del más probable al menos probable.

    El primer archivo no siempre es el proyecto: a veces es el oficio de remisión, la nota de actualización de un proyecto
    del período anterior o el oficio de Diputados al Senado. Por eso se ordenan por su descripción."""
    segs = list(reversed(exp.get("seguimientos") or []))  # del más viejo al más nuevo
    archivos = []
    for s in segs:
        if "DICTAMEN" in (s.get("desEstado") or "").upper():
            break
        for a in s.get("archivos") or []:
            archivos.append((a.get("proyectoArchivoId"), a.get("descripcion") or "", s.get("desEstado") or ""))
    for a in exp.get("documentosAnexos") or []:
        ident = a.get("proyectoArchivoId") or a.get("archivoId")
        if ident:
            archivos.append((ident, a.get("descripcion") or a.get("desDocumento") or "", "anexo"))

    def prioridad(item):
        desc = item[1]
        if RE_DESC_EXCLUIR.search(desc):
            return 2
        return 0 if RE_DESC_PROYECTO.search(desc) else 1

    vistos, ordenados = set(), []
    for item in sorted(archivos, key=prioridad):  # sorted es estable: dentro de cada prioridad, del más viejo al más nuevo
        if item[0] and item[0] not in vistos:
            vistos.add(item[0])
            ordenados.append(item)
    return ordenados


def leer_proyecto(exp, sin_ocr=False):
    """Prueba los candidatos y se queda con el que tiene el texto del proyecto. Devuelve (documento, texto, probados)."""
    mejor, mejor_texto, mejor_puntaje, probados = None, "", -1, []
    for ident, desc, etapa in candidatos_iniciales(exp)[:MAX_CANDIDATOS]:
        doc = leer_documento(ident, sin_ocr)
        texto = doc.pop("texto")
        doc["descripcion"] = desc
        doc["etapa"] = etapa
        marcas = bool(RE_MARCAS_PROYECTO.search(texto)) if doc["legible"] else False
        acb = bool(RE_TITULO_ACB.search(texto)) if doc["legible"] else False
        puntaje = (2 if acb else 0) + (2 if marcas else 0) + (1 if doc["legible"] else 0)
        probados.append({"archivo_id": ident, "descripcion": desc, "metodo": doc["metodo"], "puntaje": puntaje})
        if puntaje > mejor_puntaje or (puntaje == mejor_puntaje and len(texto) > len(mejor_texto)):
            mejor, mejor_texto, mejor_puntaje = doc, texto, puntaje
        if puntaje >= 4:  # trae texto de proyecto y sección de costo-beneficio: no hace falta seguir
            break
    return mejor, mejor_texto, probados


RE_RESOLUCION = re.compile(r"RESOLUCI[ÓO]N\s+LEGISLATIVA", re.I)


def archivo_dictamen(exp):
    for s in exp.get("seguimientos") or []:
        if "DICTAMEN" in (s.get("desEstado") or "").upper():
            for a in s.get("archivos") or []:
                return a.get("proyectoArchivoId")
    return None


def pct(a, b):
    return f"{a} de {b} ({100 * a / b:.0f}%)" if b else "sin casos"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--muestra", type=int, default=50)
    ap.add_argument("--salida", default="informe.md")
    ap.add_argument("--carpeta", default="resultados")
    ap.add_argument("--sin-ocr", action="store_true")
    args = ap.parse_args()
    os.makedirs(os.path.join(args.carpeta, "textos"), exist_ok=True)
    inicio_corrida = time.monotonic()

    # Paso 5 (trámite): listas completas
    listas = {}
    for camara in ("D", "S"):
        listas[camara], _ = lista_completa(2026, camara)
    todos = listas["D"] + listas["S"]

    # Paso 2: clave y fichas de la muestra
    clave = c.clave_del_portal()
    muestra = elegir_muestra(todos, args.muestra)
    registros, fallas_ficha = [], 0
    for p in muestra:
        reg = {k: p.get(k) for k in ("proyectoLey", "codTipoParl", "desEstado", "desProponente", "titulo", "fecPresentacion")}
        reg["avanza"] = avanza(p)
        estado, d = c.expediente(p["perParId"], p["pleyNum"], p["codTipoParl"], clave)
        reg["ficha_http"] = estado
        if not d:
            fallas_ficha += 1
            registros.append(reg)
            continue
        exp = d.get("data", {})
        reg["seguimientos"] = len(exp.get("seguimientos") or [])
        reg["tipo"] = "resolución legislativa" if RE_RESOLUCION.search(p.get("titulo") or "") else "ley"
        # Pasos 3 y 4: documento del proyecto (no el oficio), legibilidad y detectores
        doc, texto, probados = leer_proyecto(exp, args.sin_ocr)
        reg["candidatos_probados"] = probados
        if doc:
            reg["inicial"] = doc
            if doc["legible"]:
                reg["inicial"].update(detectores(texto))
            with gzip.open(os.path.join(args.carpeta, "textos", f"{reg['proyectoLey']}.txt.gz"), "wt", encoding="utf-8") as f:
                f.write(texto)
        # Dictamen (pasos 5 y criterio del TC)
        dic = archivo_dictamen(exp)
        if dic:
            doc = leer_documento(dic, args.sin_ocr)
            texto = doc.pop("texto")
            doc["menciona_sostenibilidad_fiscal"] = bool(RE_SOSTENIBILIDAD.search(texto)) if doc["legible"] else None
            doc["trae_costo_beneficio"] = bool(RE_TITULO_ACB.search(texto)) if doc["legible"] else None
            reg["dictamen"] = doc
        registros.append(reg)

    with open(os.path.join(args.carpeta, "muestra.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(registros, f, ensure_ascii=False, indent=1)

    # --- informe ---
    n = len(registros)
    con_ficha = [r for r in registros if r.get("ficha_http") == 200]
    con_pdf = [r for r in registros if r.get("inicial", {}).get("http") == 200]
    metodos = collections.Counter(r["inicial"]["metodo"] for r in registros if "inicial" in r)
    legibles = [r for r in registros if r.get("inicial", {}).get("legible")]
    det = lambda k: sum(1 for r in legibles if r["inicial"].get(k))
    dictamenes = [r["dictamen"] for r in registros if "dictamen" in r]
    dic_legibles = [d for d in dictamenes if d.get("legible")]
    semanas = max((datetime.date.today() - INICIO_PERIODO).days / 7, 1)
    avanzan = [p for p in todos if avanza(p)]
    ocr_seg = [r["inicial"].get("segundos_ocr") for r in registros if r.get("inicial", {}).get("segundos_ocr")]

    L = ["## Etapa 0, pasos 2 a 5: muestra de proyectos 2026-2031", "",
         f"Corrida del {datetime.datetime.now(datetime.timezone.utc).strftime('%d/%m/%Y %H:%M UTC')}, "
         f"en {(time.monotonic() - inicio_corrida) / 60:.0f} minutos. Muestra de {n} proyectos elegida al azar con semilla fija: "
         "3 de cada 10 entre los que avanzan, 2 de cada 10 del Poder Ejecutivo y el resto entre los demás.", "",
         "### Paso 2. Ficha de cada proyecto", "",
         f"- Fichas que respondieron: {pct(len(con_ficha), n)}.",
         f"- PDF inicial descargado: {pct(len(con_pdf), n)}.", "",
         "### Paso 3. ¿Se puede leer el texto?", ""]
    for m, k in metodos.most_common():
        L.append(f"- {m}: {k}")
    if ocr_seg:
        L.append(f"- Tiempo de OCR por documento: mediana {sorted(ocr_seg)[len(ocr_seg) // 2]:.0f} segundos, máximo {max(ocr_seg):.0f}.")
    L += ["", f"### Paso 4. Detectores automáticos (sobre los {len(legibles)} proyectos legibles)", "",
          "Son hechos del texto, no calificaciones. Falta el control a mano antes de usar cualquier cifra.", "",
          f"- Trae una sección titulada \"análisis costo-beneficio\": {pct(det('seccion_detectada'), len(legibles))}",
          f"- Usa la fórmula \"no irroga gasto\" o equivalente: {pct(det('formula_no_gasto'), len(legibles))}",
          f"- Dice \"con cargo al presupuesto institucional\": {pct(det('cargo_presupuesto_institucional'), len(legibles))}",
          f"- Menciona cifras en soles: {pct(det('cifras_en_soles'), len(legibles))}",
          f"- Menciona \"fuente de financiamiento\": {pct(det('menciona_fuente_financiamiento'), len(legibles))}", "",
          "Sección de costo-beneficio detectada, por grupo:", ""]
    grupos = collections.defaultdict(list)
    for r in legibles:
        prop = "Poder Ejecutivo" if "EJECUTIVO" in (r.get("desProponente") or "").upper() else "Congreso y otros"
        grupos[f"{prop}, {r.get('tipo', 'ley')}"].append(r)
    for g, rs in sorted(grupos.items()):
        L.append(f"- {g}: {pct(sum(1 for r in rs if r['inicial'].get('seccion_detectada')), len(rs))}")
    elegidos_no_primero = sum(1 for r in registros if len(r.get("candidatos_probados") or []) > 1)
    L += ["", f"Proyectos en los que se probó más de un archivo hasta encontrar el texto del proyecto: {elegidos_no_primero}.", "",
          "### Paso 5. Trámite y dictámenes", "",
          f"- Proyectos del período 2026-2031: Diputados {len(listas['D'])}, Senado {len(listas['S'])}.",
          f"- Proyectos que avanzan (dictamen, agenda, remitidos, aprobados o publicados): {len(avanzan)}, "
          f"unos {len(avanzan) / semanas:.1f} por semana desde el 27/07/2026.",
          f"- Dictámenes en la muestra: {len(dictamenes)}, legibles {len(dic_legibles)}, "
          f"traen sección de costo-beneficio {sum(1 for d in dic_legibles if d.get('trae_costo_beneficio'))}, "
          f"mencionan \"sostenibilidad fiscal\" {sum(1 for d in dic_legibles if d.get('menciona_sostenibilidad_fiscal'))}.", "",
          "Estados del trámite:", ""]
    for camara, nombre in (("D", "Diputados"), ("S", "Senado")):
        cuenta = collections.Counter(p["desEstado"] for p in listas[camara])
        L.append(f"- {nombre}: " + ", ".join(f"{v} {k.lower()}" for k, v in cuenta.most_common()))
    prop = collections.Counter(p.get("desProponente") for p in todos)
    L += ["", "Proponentes: " + ", ".join(f"{v} {k}" for k, v in prop.most_common(6)), "",
          "El detalle por proyecto y el texto extraído quedan en los archivos de la corrida (muestra.json y textos/)."]

    with open(args.salida, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))

    # Lista para el control a mano del autor: 10 proyectos legibles al azar, con lo que marcó cada detector
    control = random.Random(SEMILLA + 1).sample(legibles, min(10, len(legibles)))
    C = ["Control a mano de los detectores. Para cada proyecto, abrí el PDF y marcá la casilla si el detector acertó.",
         "Si no acertó, dejala sin marcar y comentá cuál. No hace falta leer todo el PDF: basta con buscar la sección "
         "\"análisis costo-beneficio\" (suele estar al final de la exposición de motivos).", ""]
    si_no = lambda v: "sí" if v else "no"
    for r in control:
        d = r["inicial"]
        C += [f"### {r['proyectoLey']} ({r.get('desProponente')})", f"[PDF oficial]({c.url_archivo(d['archivo_id'])}), "
              f"{d.get('paginas')} páginas, leído con {d['metodo']}", "",
              f"- [ ] Trae sección de costo-beneficio: **{si_no(d.get('seccion_detectada'))}**",
              f"- [ ] Usa la fórmula \"no irroga gasto\" o equivalente: **{si_no(d.get('formula_no_gasto'))}**",
              f"- [ ] Menciona cifras en soles: **{si_no(d.get('cifras_en_soles'))}**", ""]
    with open(os.path.join(args.carpeta, "control.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(C) + "\n")
    raise SystemExit(0 if len(con_ficha) >= 0.9 * n else 1)


if __name__ == "__main__":
    main()
