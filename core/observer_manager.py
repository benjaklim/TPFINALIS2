import socket
class ObserverManager:
    def __init__(self):
        self._subs: dict[str, socket.socket] = {}

    def add(self, uuid: str, conn: socket.socket) -> None:  
        self._subs[uuid] = conn

    def remove(self, uuid: str) -> None:                     
        self._subs.pop(uuid, None)

    def notify_all(self, payload: bytes) -> None:
        muertos = []
        for uid, s in self._subs.items():
            try:
                s.sendall(payload)
            except Exception:
                muertos.append(uid)
        for uid in muertos:
            self.remove(uid)