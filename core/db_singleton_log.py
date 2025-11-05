from __future__ import annotations
from threading import Lock
from typing import Optional
from datetime import datetime
import boto3
from botocore.exceptions import BotoCoreError, ClientError
import logging


class _LogDB:
    """
    Encapsula el acceso físico a la tabla DynamoDB 'CorporateLog'.
    Se crea UNA sola vez y se reutiliza mediante el Singleton público (LogDB).
    """

    def __init__(self, table_name: str = "CorporateLog"):
        # Conexión a la tabla DynamoDB
        self._table =boto3.resource("dynamodb", region_name="us-east-1").Table(table_name)

    def log(self, uuid: str, session: str, action: str, **extra):
        """
        Inserta un registro de auditoría en la tabla CorporateLog.
        Usa 'id' como clave primaria (requerida por DynamoDB).
        """
        try:
            item = {
                "id": f"{uuid}#{session}",     # Clave primaria esperada
                "action": action,
                "ts": datetime.now().isoformat(),
            }
            # Agrega cualquier campo extra opcional (por ejemplo id del registro afectado)
            item.update(extra)

            # Inserta en la tabla
            self._table.put_item(Item=item)

            logging.debug("CorporateLog registrado: %s", item)

        except (BotoCoreError, ClientError) as e:
            raise RuntimeError(f"CorporateLog.log failed: {e}") from e
    
    def get_all_logs(self) -> list[dict]:
        """
        Devuelve todos los registros de auditoría en CorporateLog.
        """
        try:
            response = self._table.scan()
            items = response.get("Items", [])
            logging.debug("CorporateLog.scan obtuvo %d registros", len(items))
            return items
        except (BotoCoreError, ClientError) as e:
            logging.exception("Error al leer logs: %s", e)
            return []


class LogDB:
    """
    Singleton público que expone 'instance()' para devolver SIEMPRE
    la misma instancia interna _LogDB (thread-safe).
    """

    _inst: Optional[_LogDB] = None
    _lock: Lock = Lock()

    @classmethod
    def instance(cls) -> _LogDB:
        with cls._lock:
            if cls._inst is None:
                cls._inst = _LogDB()
            return cls._inst
    
    @classmethod
    def all_logs(cls) -> list[dict]:
        """
        Devuelve todos los logs a través del singleton.
        """
        return cls.instance().get_all_logs()

