from __future__ import annotations

import socket
import threading

from network.protocol import ProtocolMessage


class ClientSocket:
    def __init__(self, host: str = "127.0.0.1", port: int = 9001, timeout: float = 2.0):
        self.host = host
        self.port = port
        self.timeout = timeout

    def send(self, message_type: str, machine_id: str, payload: dict) -> dict:
        message = ProtocolMessage.create(message_type, machine_id, payload)
        with socket.create_connection((self.host, self.port), timeout=self.timeout) as sock:
            sock.sendall(message.to_json().encode("utf-8"))
            data = sock.recv(4096).decode("utf-8").strip()
        if not data:
            return {"status": "NO_RESPONSE"}
        return {"status": data}

    def send_async(self, message_type: str, machine_id: str, payload: dict) -> None:
        def worker() -> None:
            try:
                self.send(message_type, machine_id, payload)
            except OSError:
                # GUI purchase should not fail just because the demo server is offline.
                pass

        threading.Thread(target=worker, daemon=True).start()
