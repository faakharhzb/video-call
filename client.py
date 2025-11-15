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

        self.frame = None
        self.frame2 = None

    def get_frame(self) -> None:
        self.frame = self.camera.get_image()

    def set_socket(self) -> None:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, True)
            s.connect((self.host, self.port))
            s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, True)
            s.settimeout(1)
            print("connected", s)
            while True:
                self.send(s)
                self.get(s)
                time.sleep(0.01)

    def get(self, s: socket.socket) -> None:
        try:
            data = s.recv(4096)
            if len(data):
                data = pickle.loads(data)

                if isinstance(self, "camera"):
                    self.frame2 = pg.surfarray.make_surface(data)
                else:
                    self.frame = pg.surfarray.make_surface(data)

        except socket.timeout:
            pass

    def send(self, s: socket.socket) -> None:
        try:
            data = pickle.dumps(pg.surfarray.array3d(self.frame))
            s.send(data)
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
            if self.frame2 is not None:
                self.screen.blit(self.frame2, (320, 0))

            self.dt = self.clock.tick(60) / 1000
            self.window.flip()

        pg.quit()
        raise SystemExit


if __name__ == "__main__":
    main = Client(socket.gethostbyname(socket.gethostname()), 6767)
    main.run()
