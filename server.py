import threading
import socket
import pickle
import pygame as pg


class Server:
    def __init__(self, host: str, port: int) -> None:
        self.host = host
        self.port = port

        pg.init()
        self.clock = pg.time.Clock()

        self.images = {}

        self.running = True
        self.frame = None
        self.clients = []

    def get(self, conn: socket.socket) -> None:
        conn.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, True)
        conn.settimeout(1)

        try:
            data = conn.recv(4096)
            if len(data):
                data = pickle.loads(data)
                self.frame = pg.surfarray.make_surface(data)
        except socket.timeout:
            pass
        except (ConnectionAbortedError, ConnectionResetError):
            self.running = False

    def send(self, conn: socket.socket) -> None:
        conn.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, True)
        conn.settimeout(1)

        try:
            data = pickle.dumps(pg.surfarray.array3d(self.frame))
            for i in self.clients:
                if i != conn:
                    i.send(data)
        except socket.timeout:
            pass
        except (ConnectionAbortedError, ConnectionResetError):
            self.running = False

    def handle_client(self, conn: socket.socket) -> None:
        conn.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, True)
        conn.settimeout(1)
        while self.running:
            try:
                data = conn.recv(4096)
                if data:
                    frame = pickle.loads(data)
                    self.frame = pg.surfarray.make_surface(frame)

                    # Broadcast to all other clients
                    broadcast = pickle.dumps(pg.surfarray.array3d(self.frame))
                    for client in self.clients:
                        if client != conn:
                            try:
                                client.send(broadcast)
                            except (socket.timeout, ConnectionResetError):
                                self.clients.remove(client)

            except (socket.timeout, ConnectionResetError):
                self.clients.remove(conn)
                break

    def set_socket(self) -> None:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, True)
            s.bind((self.host, self.port))
            s.listen()

            while self.running:
                try:
                    conn, addr = s.accept()
                    self.clients.append(conn)
                    print("new connection:", addr)
                    threading.Thread(
                        target=self.handle_client, args=(conn,), daemon=True
                    ).start()
                except socket.timeout:
                    continue

    def run(self) -> None:
        threading.Thread(target=self.set_socket).start()
        while self.running:
            self.dt = self.clock.tick(60) / 1000

        pg.quit()
        raise SystemExit


if __name__ == "__main__":
    main = Server(socket.gethostbyname(socket.gethostname()), 6767)
    main.run()
