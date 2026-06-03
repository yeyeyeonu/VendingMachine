import argparse

from network.server import SocketServer
from storage.file_manager import initialize_data


def main() -> None:
    parser = argparse.ArgumentParser(description="Vending machine TCP server")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=9001)
    parser.add_argument("--peer-host", default=None)
    parser.add_argument("--peer-port", type=int, default=None)
    args = parser.parse_args()

    initialize_data()
    server = SocketServer(args.host, args.port, args.peer_host, args.peer_port)
    server.start()


if __name__ == "__main__":
    main()
