"""Acceso a la API pública del portal de proyectos de ley del Congreso del Perú.

Es la misma API que usa el sitio https://wb2server.congreso.gob.pe/spley-portal/ desde el navegador.
La ficha de cada proyecto (/expediente) recibe el año y el número cifrados con AES-ECB. La clave la publica
el propio portal en su JavaScript. Este módulo la lee del portal en cada corrida (no la guarda) y cifra igual
que el navegador.

Reglas (CLAUDE.md): como máximo un pedido por segundo y User-Agent genérico.
"""

import base64
import json
import re
import time
import urllib.error
import urllib.request

PORTAL = "https://wb2server.congreso.gob.pe/spley-portal/"
API = "https://api.congreso.gob.pe/spley-portal-service"
AGENTE = "Mozilla/5.0 (compatible; costo-de-ley/0.1)"
PAUSA = 1.0

_ultimo_pedido = 0.0


def pedir(url, cuerpo=None, intentos=3, timeout=60):
    """Devuelve (estado_http, tipo_de_contenido, bytes). Estado 0 = sin conexión. Respeta la pausa entre pedidos."""
    global _ultimo_pedido
    datos = json.dumps(cuerpo).encode("utf-8") if cuerpo is not None else None
    encabezados = {"User-Agent": AGENTE, "Accept": "application/json, application/pdf, text/html, */*"}
    if datos is not None:
        encabezados["Content-Type"] = "application/json"
    ultimo = (0, "", b"")
    for intento in range(intentos):
        espera = PAUSA - (time.monotonic() - _ultimo_pedido)
        if espera > 0:
            time.sleep(espera)
        _ultimo_pedido = time.monotonic()
        try:
            req = urllib.request.Request(url, data=datos, headers=encabezados)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.status, r.headers.get("Content-Type", ""), r.read()
        except urllib.error.HTTPError as e:
            ultimo = (e.code, e.headers.get("Content-Type", "") if e.headers else "", e.read() or b"")
            if e.code in (400, 401, 403, 404):
                return ultimo
        except Exception as e:
            ultimo = (0, type(e).__name__, str(e).encode("utf-8"))
        time.sleep(PAUSA * (intento + 2))
    return ultimo


def pedir_json(url, cuerpo=None):
    estado, _, datos = pedir(url, cuerpo)
    if estado != 200:
        return estado, None
    try:
        return estado, json.loads(datos.decode("utf-8"))
    except Exception:
        return estado, None


def clave_del_portal():
    """Lee la clave de cifrado que el portal publica en su JavaScript principal."""
    estado, _, html = pedir(PORTAL)
    if estado != 200:
        raise RuntimeError(f"El portal respondió HTTP {estado}")
    m = re.search(rb'src="(main-[^"]+\.js)"', html)
    if not m:
        raise RuntimeError("No se encontró el JavaScript principal del portal")
    estado, _, js = pedir(PORTAL + m.group(1).decode())
    if estado != 200:
        raise RuntimeError(f"El JavaScript del portal respondió HTTP {estado}")
    k = re.search(rb'ENCRYPTION_KEY:"([^"]+)"', js)
    if not k:
        raise RuntimeError("No se encontró la clave en el JavaScript del portal")
    return k.group(1).decode()


def cifrar(texto, clave):
    """AES-ECB con relleno PKCS7 y base64 apto para URL, igual que el navegador."""
    from cryptography.hazmat.primitives import padding
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

    relleno = padding.PKCS7(128).padder()
    datos = relleno.update(str(texto).encode("utf-8")) + relleno.finalize()
    cifrador = Cipher(algorithms.AES(clave.encode("utf-8")), modes.ECB()).encryptor()
    crudo = cifrador.update(datos) + cifrador.finalize()
    return base64.b64encode(crudo).decode().replace("+", "-").replace("/", "_").replace("=", "")


def lista(periodo, camara, inicio=0, tamanio=100):
    cuerpo = {"perParId": periodo, "perLegId": None, "codTipoParl": camara,
              "pageSize": tamanio, "rowStart": inicio, "conAcumulado": False}
    return pedir_json(f"{API}/proyecto-ley/lista-con-filtro", cuerpo)


def expediente(anio, numero, camara, clave):
    url = f"{API}/expediente/{cifrar(anio, clave)}/{cifrar(numero, clave)}?codTipoParl={camara}"
    return pedir_json(url)


def url_archivo(id_archivo):
    return f"{API}/archivo/{base64.b64encode(str(id_archivo).encode()).decode()}/pdf"
