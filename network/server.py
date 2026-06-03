from __future__ import annotations

import queue
import socket
import threading
from copy import deepcopy

from network.client_socket import ClientSocket
from network.protocol import ProtocolMessage
from models.drink import Drink
from storage.file_manager import append_sale, load_drinks, load_money, load_sales, save_drinks, save_money


class ServerStateStack:
    def __init__(self):
        self._items: list[dict] = []

    def push_current_state(self) -> None:
        self._items.append(
            {
                "drinks": [d.to_dict() for d in load_drinks()],
                "money": load_money().to_dict(),
                "sales": deepcopy(load_sales()),
            }
        )

    def pop(self) -> dict | None:
        if not self._items:
            return None
        return self._items.pop()


class SyncManager:
    def __init__(self, peer_host: str | None = None, peer_port: int | None = None):
        self.peer_host = peer_host
        self.peer_port = peer_port
        self.sync_queue: queue.Queue[ProtocolMessage] = queue.Queue()
        self.running = False

    def enqueue(self, message: ProtocolMessage) -> None:
        if self.peer_host and self.peer_port and message.message_type != "SYNC":
            sync_message = ProtocolMessage.create("SYNC", "Server", message.payload)
            self.sync_queue.put(sync_message)

    def start(self) -> None:
        if not self.peer_host or not self.peer_port:
            return
        self.running = True
        threading.Thread(target=self._worker, daemon=True).start()

    def _worker(self) -> None:
        client = ClientSocket(self.peer_host, self.peer_port)
        while self.running:
            message = self.sync_queue.get()
            try:
                client.send(message.message_type, message.machine_id, message.payload)
            except OSError:
                self.sync_queue.put(message)


class SocketServer:
    def __init__(self, host: str = "127.0.0.1", port: int = 9001, peer_host: str | None = None, peer_port: int | None = None):
        self.host = host
        self.port = port
        self.request_queue: queue.Queue[ProtocolMessage] = queue.Queue()
        self.state_stack = ServerStateStack()
        self.sync_manager = SyncManager(peer_host, peer_port)
        self.running = False

    def start(self) -> None:
        self.running = True
        self.sync_manager.start()
        threading.Thread(target=self._process_worker, daemon=True).start()
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
            server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            server.bind((self.host, self.port))
            server.listen()
            print(f"Server running on {self.host}:{self.port}")
            while self.running:
                conn, _ = server.accept()
                threading.Thread(target=self._handle_client, args=(conn,), daemon=True).start()

    def _handle_client(self, conn: socket.socket) -> None:
        with conn:
            data = conn.recv(8192).decode("utf-8").strip()
            if not data:
                return
            try:
                message = ProtocolMessage.from_json(data)
                self.request_queue.put(message)
                conn.sendall(b"OK\n")
            except Exception as exc:
                conn.sendall(f"ERROR:{exc}\n".encode("utf-8"))

    def _process_worker(self) -> None:
        while self.running:
            message = self.request_queue.get()
            try:
                self.state_stack.push_current_state()
                self._process_message(message)
                self.sync_manager.enqueue(message)
            except Exception as exc:
                print(f"server process error: {exc}")
                self.state_stack.pop()

    def _process_message(self, message: ProtocolMessage) -> None:
        if message.message_type in {"SALE", "SYNC"}:
            payload = message.payload
            if "sale_id" in payload:
                existing = {item.get("sale_id") for item in load_sales()}
                if payload["sale_id"] not in existing:
                    append_sale(payload)
        elif message.message_type == "STOCK_UPDATE":
            save_drinks([Drink.from_dict(item) for item in message.payload.get("drinks", [])])
        elif message.message_type == "MONEY_UPDATE":
            money = load_money()
            save_money(money)
