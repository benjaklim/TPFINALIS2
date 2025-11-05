import uuid
import platform

def new_session_id() -> str:
    """Genera un UUID v4 para identificar la sesión."""
    return str(uuid.uuid4())

def cpu_uuid() -> str:
    return f"{uuid.getnode():015d}" #15 digitos

def cpu_info() -> dict:
    """Info básica del sistema (útil para logs)."""
    return {
        "system": platform.system(),
        "node": platform.node(),
        "release": platform.release(),
        "version": platform.version(),
        "machine": platform.machine(),
        "processor": platform.processor(),
    }

