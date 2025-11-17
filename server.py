import threading
import socket
import pygame as pg


class Server:
    def __init__(self, host: str, port: int) -> None:
        self.host = host
        self.port = port

        pg.init()
        self.clock = pg.time.Clock()

        self.images = {}

        self.running = True
        self.frame = pg.Surface((640, 480))
        self.clients = []

    def get(self, conn: socket.socket) -> None:
        conn.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, True)
        conn.settimeout(1)

        try:
            size = b""
            while not len(size) < 4:
                chunk = conn.recv(4)
                size += chunk

            size = int.from_bytes(size, "big")
            print(size)

            data = b""
            while len(data) < size:
                chunk = conn.recv(min(1024 * 16, (size - len(data))))
                data += chunk

            if size == (640 * 480) * 3:
                self.frame = pg.image.frombytes(data, (640, 480), "RGB")
            else:
                pass
        except socket.timeout:
            pass
        except (ConnectionAbortedError, ConnectionResetError):
            self.running = False

    def send(self, conn: socket.socket) -> None:
        conn.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, True)
        conn.settimeout(1)

        try:
            data = pg.image.tobytes(self.frame, "RGB")
            for i in self.clients:
                if i != conn:
                    i.sendall(data)
        except socket.timeout:
            pass
        except (ConnectionAbortedError, ConnectionResetError):
            self.running = False

    def set_socket(self) -> None:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, True)
            s.bind((self.host, self.port))
            s.listen(2)

            conn1, addr1 = s.accept()
            self.clients.append(conn1)
            print("New connection: ", addr1)
            conn1.sendall(b"sender")

            conn2, addr2 = s.accept()
            self.clients.append(conn2)
            print("New connection: ", addr2)
            conn2.sendall(b"reciever")

            while self.running:
                try:
                    threading.Thread(
                        target=self.get, args=(conn1,), daemon=True
                    ).start()
                    self.send(conn2)
                except socket.timeout:
                    continue
                except KeyboardInterrupt:
                    self.running = False

    def run(self) -> None:
        threading.Thread(target=self.set_socket).start()
        while self.running:
            for event in pg.event.get():
                if event.type == pg.QUIT:
                    self.running = False
            self.dt = self.clock.tick(60) / 1000

        pg.quit()
        raise SystemExit

        for i in self.clients:
            i.close()


if __name__ == "__main__":
    main = Server(socket.gethostbyname(socket.gethostname()), 6767)
    main.run()
