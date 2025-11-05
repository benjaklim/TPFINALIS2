import os
import sys
import re
import errno
import json
import socket
import threading
import logging
from decimal import Decimal
import argparse

# Agregar la carpeta padre (donde están 'main' y 'core') al path
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from core.observer_manager import ObserverManager
from core.db_singleton_data import DataDB
from core.db_singleton_log import LogDB
from core.proxy_service import ProxyService

# ------------------------ UUID helpers ------------------------
UUID_RE = re.compile(r"^\d{15}$")  # exactamente 15 dígitos

def _get_uuid(req: dict) -> str | None:
    u = req.get("uuid") or req.get("UUID")
    if isinstance(u, str):
        u = u.replace("-", "").replace(":", "").strip()
    return u

def _is_valid_uuid(u: str) -> bool:
    ok = isinstance(u, str) and bool(UUID_RE.fullmatch(u))
    logging.debug("UUID(%r) válido? %s", u, ok)
    return ok

def _normalize_req(req: dict) -> dict:
    out = {(k.lower() if isinstance(k, str) else k): v for k, v in req.items()}
    u = out.get("uuid")
    if isinstance(u, str):
        out["uuid"] = u.replace("-", "").replace(":", "").strip()
    return out

def _compat_for_proxy(req_lower: dict) -> dict:
    comp = dict(req_lower)
    if "uuid" in req_lower:
        comp["UUID"] = req_lower["uuid"]
    if "action" in req_lower:
        comp["ACTION"] = req_lower["action"].upper()
    if "id" in req_lower:
        comp["ID"] = req_lower["id"]
    return comp

def _validate_basics(req: dict) -> tuple[bool, dict | None]:
    action = (req.get("action") or "").lower()
    if not action:
        logging.warning("Validación falló: action requerida")
        return False, {"ok": False, "error": "action_required"}

    u = _get_uuid(req) if "uuid" not in req else req["uuid"]
    if not _is_valid_uuid(u):
        logging.warning("Validación falló: UUID inválido %r", u)
        return False, {"ok": False, "error": "invalid_uuid", "detail": "uuid must be 15 numeric digits"}

    if action == "subscribe" and not req.get("session"):
        logging.warning("Validación falló: subscribe sin session")
        return False, {"ok": False, "error": "uuid_or_session_required"}

    return True, None
# --------------------------------------------------------------

def build_argparser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="SingletonProxyObserverTPFI - servidor TCP")
    ap.add_argument("-p", "--port", type=int, default=8080, help="puerto TCP (default 8080)")
    ap.add_argument("-v", "--verbose", action="store_true", help="activa logs de debug")
    return ap

def setup_logging(verbose: bool) -> None:
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[logging.StreamHandler(sys.stdout)],
    )

def _recv_one_json(conn: socket.socket, max_bytes: int = 1 << 20) -> dict | None:
    try:
        conn.settimeout(10)
        data = conn.recv(max_bytes)
        if not data:
            return None
        return json.loads(data.decode("utf-8"))
    except Exception:
        return None

def _send_json(conn: socket.socket, payload: dict) -> None:
    def default(o):
        if isinstance(o, Decimal):
            return int(o) if o % 1 == 0 else float(o)
        try:
            import datetime as _dt
            if isinstance(o, (_dt.date, _dt.datetime, _dt.time)):
                return o.isoformat()
        except Exception:
            pass
        raise TypeError(f"Object of type {o.__class__.__name__} is not JSON serializable")

    data = json.dumps(payload, default=default) + "\n"
    conn.sendall(data.encode("utf-8"))

def _err(conn: socket.socket, code: str, detail: str | None = None) -> None:
    payload = {"ok": False, "error": code}
    if detail:
        payload["detail"] = detail
    _send_json(conn, payload)
    logging.warning("Se envió error al cliente: %s %s", code, detail or "")

def _handle_subscribe(conn: socket.socket, addr, proxy: ProxyService, req: dict) -> None:
    uid = req.get("uuid")
    ses = req.get("session")
    if not uid or not ses:
        _err(conn, "uuid_or_session_required")
        logging.warning("Subscribe falló desde %s: uuid/session faltante", addr)
        return

    proxy._observer.add(uid, conn)
    try:
        proxy._log.log(uid, ses, "subscribe")
    except Exception as e:
        logging.warning("No se pudo auditar subscribe: %s (continuo)", e)

    logging.info("subscribe: %s desde %s", uid, addr)

    try:
        conn.settimeout(None)
        while True:
            data = conn.recv(1)
            if not data:
                break
    except Exception:
        pass
    finally:
        proxy._observer.remove(uid)
        try:
            conn.close()
        except Exception:
            pass
        logging.info("unsubscribe: %s (desconectado)", uid)

def handle_client(conn: socket.socket, addr, proxy: ProxyService) -> None:
    should_close = True
    try:
        logging.info("Conexión entrante de %s", addr)
        req_raw = _recv_one_json(conn)
        if req_raw is None:
            logging.debug("(%s) JSON inválido o vacío", addr)
            _err(conn, "bad_json")
            return

        req = _normalize_req(req_raw)
        okb, err = _validate_basics(req)
        if not okb:
            _send_json(conn, err)
            logging.warning("Validación básica fallida para %s: %s", addr, err)
            return

        action = (req.get("action") or "").lower()
        logging.info("(%s) Acción recibida: %s", addr, action)
        req_for_proxy = _compat_for_proxy(req)

        if action == "subscribe":
            should_close = False
            _handle_subscribe(conn, addr, proxy, req)
            return

        if action == "get":
            if not req.get("id"):
                _err(conn, "id_required")
                logging.warning("GET falló: id no proporcionado por %s", addr)
                return
            resp = proxy.handle_get(req_for_proxy)
            _send_json(conn, resp)
            logging.info("GET exitoso: %s -> %s", req.get("id"), resp)
            return

        if action == "list":
            resp = proxy.handle_list(req_for_proxy)
            _send_json(conn, resp)
            logging.info("LIST exitoso para %s -> %d items", addr, len(resp.get("items", [])))
            return

        if action == "set":
            if not req.get("id"):
                _err(conn, "id_required")
                logging.warning("SET falló: id no proporcionado por %s", addr)
                return
            try:
                resp = proxy.handle_set(req_for_proxy)
                _send_json(conn, resp)
                logging.info("SET exitoso: %s -> %s", req.get("id"), resp)
            except Exception as e:
                logging.exception("SET lanzó excepción")
                _err(conn, "backend_error", str(e)[:300])
            return

        _err(conn, "unknown_action")
        logging.warning("Acción desconocida desde %s: %s", addr, action)

    except Exception as e:
        logging.exception("Error con cliente %s: %s", addr, e)
        try:
            _err(conn, "server_error", str(e)[:300])
        except Exception:
            pass
    finally:
        if should_close:
            try:
                conn.close()
            except Exception:
                pass
            logging.info("Conexión cerrada para %s", addr)

def serve_forever(port: int, proxy: ProxyService) -> None:
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    exclusive = getattr(socket, "SO_EXCLUSIVEADDRUSE", None)
    if os.name == "nt" and exclusive is not None:
        srv.setsockopt(socket.SOL_SOCKET, exclusive, 1)
        logging.debug("SO_EXCLUSIVEADDRUSE activado (Windows).")
    else:
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        logging.debug("SO_REUSEADDR activado (Unix-like).")

    host = "0.0.0.0"
    try:
        srv.bind((host, port))
    except OSError as e:
        logging.error("Bind falló en %s:%d -> %s", host, port, e)
        raise

    srv.listen(128)
    logging.info("Servidor escuchando en :%d", port)

    try:
        while True:
            conn, addr = srv.accept()
            t = threading.Thread(target=handle_client, args=(conn, addr, proxy), daemon=True)
            t.start()
    except KeyboardInterrupt:
        logging.info("Servidor detenido manualmente (Ctrl+C).")
    finally:
        try:
            srv.close()
        finally:
            logging.info("Socket cerrado correctamente.")

def main():
    args = build_argparser().parse_args()
    setup_logging(args.verbose)
    logging.debug("OS=%s  Python=%s  Verbose=%s", os.name, sys.version.split()[0], args.verbose)
    logging.debug("Inicializando servicios…")

    observer = ObserverManager()
    data = DataDB.instance()
    log = LogDB.instance()
    proxy = ProxyService(data, log, observer)

    try:
        serve_forever(args.port, proxy)
    except OSError as e:
        if (e.errno in (errno.EADDRINUSE, 10048)) or ("in use" in str(e).lower()):
            logging.error("El servidor ya está en ejecución (puerto %d ocupado)", args.port)
            sys.exit(1)
        raise

if __name__ == "__main__":
    main()