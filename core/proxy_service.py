import json
from typing import Any, Dict
from decimal import Decimal

class ProxyService:
    def __init__(self, data_db, log_db, observer=None):
        self._data = data_db
        self._log = log_db
        self._observer = observer  # Puede ser None o un objeto que tenga notify_all()

    def _normalize_item(self, item: dict) -> dict:
        """
        Normaliza el item para que solo tenga 'id' en minúscula y elimine 'ID'.
        """
        if "ID" in item:
            item["id"] = item.pop("ID")
        return item

    def handle_get(self, req: Dict[str, Any]) -> Dict[str, Any]:
        uid, ses, key_id = req.get("uuid"), req.get("session"), req.get("id")
        if not key_id:
            return {"ok": False, "error": "id_required"}
        self._log.log(uid, ses, "get", id=key_id)
        item = self._data.get(key_id)
        if not item:
            return {"ok": False, "error": "not_found"}
        return {"ok": True, "item": self._normalize_item(dict(item))}

    def handle_list(self, req: Dict[str, Any]) -> Dict[str, Any]:
        uid, ses = req.get("uuid"), req.get("session")
        self._log.log(uid, ses, "list")
        items = [self._normalize_item(dict(it)) for it in self._data.scan()]
        return {"ok": True, "items": items}
    
    def handle_set(self, req: Dict[str, Any]) -> Dict[str, Any]:
        key_id = req.get("id") or req.get("ID")
        cur = self._data.set_item(req)

        # Normalizamos la respuesta para evitar duplicar ID
        cur = self._normalize_item(dict(cur))

        def default(o):
            if isinstance(o, Decimal):
                return int(o) if o % 1 == 0 else float(o)
            raise TypeError

        evt = json.dumps({"event": "set", "id": key_id, "item": cur}, default=default).encode("utf-8")
        if self._observer:
            self._observer.notify_all(evt)

        self._log.log(req.get("uuid") or req.get("UUID"), key_id, "set")
        return {"ok": True}
