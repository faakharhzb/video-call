import socket
import threading
import pickle
import time
import pygame as pg
from pygame import camera


class Client:
    def __init__(self, host: str, port: int) -> None:
        self.host = host
        self.port = port

        pg.init()
        camera.init()

        self.window = pg.Window()
        self.screen = self.window.get_surface()
        self.clock = pg.time.Clock()
        try:
            self.camera = camera.Camera(camera.list_cameras()[0])
        except:
            pass

        self.camera.start()

        self.images = {}

        self.dt = 1
        self.running = True
        self.role = ""

        self.frame = pg.Surface((640, 480))

    def get_frame(self) -> None:
        self.frame = self.camera.get_image()

    def set_socket(self) -> None:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, True)
            s.connect((self.host, self.port))
            self.role = s.recv(4096).decode()
            print(self.role)
            s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, True)
            s.settimeout(1)
            print("connected", s)
            while self.running:
                try:
                    if self.role == "sender":
                        self.send(s)
                    elif self.role == "reciever":
                        self.get(s)
                    time.sleep(0.01)
                except KeyboardInterrupt:
                    self.running = False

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

    def send(self, s: socket.socket) -> None:
        try:
            data = pg.image.tobytes(self.frame, "RGB")
            size = len(data).to_bytes(4, byteorder="big")
            print(len(data))

            s.sendall(size)
            s.sendall(data)
        except socket.timeout:
            pass

    def run(self) -> None:
        threading.Thread(target=self.set_socket).start()

        while self.running:
            self.screen.fill("white")

            for event in pg.event.get():
                if event.type == pg.QUIT:
                    self.running = False

            try:
                self.get_frame()
            except:
                pass

            self.screen.blit(self.frame)

            self.dt = self.clock.tick(60) / 1000
            self.window.flip()

        pg.quit()
        raise SystemExit


if __name__ == "__main__":
    main = Client(socket.gethostbyname(socket.gethostname()), 6767)
    main.run()
