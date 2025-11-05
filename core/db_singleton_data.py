from __future__ import annotations
from threading import Lock
from typing import Optional, Dict, Any, List
import boto3
from botocore.exceptions import BotoCoreError, ClientError
import logging


class _DataDB:
    """
    Encapsula el acceso físico a la tabla DynamoDB 'CorporateData'.
    Se crea una sola vez y se reutiliza mediante el Singleton público (DataDB).
    """

    def __init__(self, table_name: str = "CorporateData"):
        self._table =  self._table =boto3.resource("dynamodb", region_name="us-east-1").Table(table_name)

    def get(self, key_id: str) -> Optional[Dict[str, Any]]:
        """
        Recupera un ítem por su clave primaria 'id'.
        """
        try:
            resp = self._table.get_item(Key={"id": key_id})
            return resp.get("Item")
        except (BotoCoreError, ClientError) as e:
            raise RuntimeError(f"CorporateData.get failed: {e}") from e

    def scan(self) -> List[Dict[str, Any]]:
        """
        Devuelve todos los ítems de la tabla CorporateData.
        """
        try:
            response = self._table.scan()
            items = response.get("Items", [])
            logging.debug("CorporateData.scan obtuvo %d items", len(items))
            return items
        except (BotoCoreError, ClientError) as e:
            logging.exception("Error en DataDB.scan: %s", e)
            return []

    def put(self, item: Dict[str, Any]) -> None:
        """
        Inserta o actualiza un ítem en la tabla CorporateData.
        """
        try:
            if "id" not in item:
                raise ValueError("El ítem debe contener una clave primaria 'id'")
            self._table.put_item(Item=item)
            logging.debug("CorporateData.put: ítem guardado correctamente -> %s", item)
        except (BotoCoreError, ClientError, ValueError) as e:
            raise RuntimeError(f"CorporateData.put failed: {e}") from e
    
    def set_item(self, req: dict) -> dict:
        key_id = req.get("id") or req.get("ID")
        if not key_id:
            raise ValueError("id_required")
        item = {k: v for k, v in req.items() if k.lower() not in ("action", "uuid", "session")}
        item["id"] = key_id  

        self.put(item)

        from decimal import Decimal
        def _clean(o):
            if isinstance(o, dict):
                return {k: _clean(v) for k, v in o.items()}
            if isinstance(o, list):
                return [_clean(x) for x in o]
            if isinstance(o, Decimal):
                return int(o) if o % 1 == 0 else float(o)
            return o

        return _clean(item)




class DataDB:
    _inst: Optional[_DataDB] = None
    _lock: Lock = Lock()

    @classmethod
    def instance(cls) -> _DataDB:
        with cls._lock:
            if cls._inst is None:
                cls._inst = _DataDB()
            return cls._inst
