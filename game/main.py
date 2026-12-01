import asyncio
from pathlib import Path

import pygame

from scenes.home import HomeScene
from ui import theme
from ui.sound import SoundHooks


WIDTH, HEIGHT = 540, 960
ASSET_DIR = Path(__file__).resolve().parent / "assets"


class SceneManager:
    def __init__(self, app):
        self.app = app
        self.stack = []

    @property
    def current(self):
        return self.stack[-1]

    def push(self, scene):
        self.stack.append(scene)

    def pop(self):
        if len(self.stack) > 1:
            self.stack.pop()


class GameApp:
    def __init__(self, display):
        self.display = display
        self.canvas = pygame.Surface((WIDTH, HEIGHT))
        self.manager = SceneManager(self)
        self.fonts = {}
        self.running = True
        self.unlocked_level = 1
        self.completed_levels = set()
        self.sound = SoundHooks()
        self.manager.push(HomeScene(self))

    def font(self, size):
        if size not in self.fonts:
            self.fonts[size] = pygame.font.Font(str(ASSET_DIR / "IBMPlexSans.ttf"), size)
        return self.fonts[size]

    def mark_complete(self, level):
        self.completed_levels.add(level)
        self.unlocked_level = max(self.unlocked_level, min(4, level + 1))

    def request_exit(self):
        self.running = False

    def play_sound(self, name):
        self.sound.play(name)

    def logical_position(self, position):
        width, height = self.display.get_size()
        scale = min(width / WIDTH, height / HEIGHT)
        offset_x = (width - WIDTH * scale) / 2
        offset_y = (height - HEIGHT * scale) / 2
        x = (position[0] - offset_x) / scale
        y = (position[1] - offset_y) / scale
        if x < 0 or y < 0 or x >= WIDTH or y >= HEIGHT:
            return None
        return int(x), int(y)

    def normalize_event(self, event):
        if event.type in (pygame.FINGERDOWN, pygame.FINGERUP, pygame.FINGERMOTION):
            width, height = self.display.get_size()
            position = (event.x * width, event.y * height)
            logical = self.logical_position(position)
            if logical is None:
                return None
            event_type = {
                pygame.FINGERDOWN: pygame.MOUSEBUTTONDOWN,
                pygame.FINGERUP: pygame.MOUSEBUTTONUP,
                pygame.FINGERMOTION: pygame.MOUSEMOTION,
            }[event.type]
            pressed = event.type != pygame.FINGERUP
            button = 1 if pressed else 0
            return pygame.event.Event(
                event_type,
                {"pos": logical, "button": button, "buttons": (pressed, False, False)},
            )
        if event.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP, pygame.MOUSEMOTION):
            if getattr(event, "touch", False):
                return None
        if hasattr(event, "pos"):
            logical = self.logical_position(event.pos)
            if logical is None:
                return None
            values = dict(event.dict)
            values["pos"] = logical
            return pygame.event.Event(event.type, values)
        return event

    def draw(self):
        scene = self.manager.current
        scene.draw(self.canvas)
        scene.toast.draw(self.canvas, self.font(18))
        display_width, display_height = self.display.get_size()
        self.display.fill(theme.BACKGROUND)
        scale = min(display_width / WIDTH, display_height / HEIGHT)
        scaled_size = (int(WIDTH * scale), int(HEIGHT * scale))
        scaled = pygame.transform.scale(self.canvas, scaled_size)
        destination = (
            (display_width - scaled_size[0]) // 2,
            (display_height - scaled_size[1]) // 2,
        )
        self.display.blit(scaled, destination)
        pygame.display.flip()

    def update(self, delta):
        self.manager.current.update(delta)


async def main():
    pygame.init()
    display = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
    pygame.display.set_caption("Hanoi Vault")
    app = GameApp(display)
    loop = asyncio.get_running_loop()
    previous = loop.time()
    next_frame = previous
    try:
        while app.running:
            now = loop.time()
            delta = min(now - previous, 0.05)
            previous = now
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    app.running = False
                    break
                normalized = app.normalize_event(event)
                if normalized is not None:
                    app.manager.current.handle_event(normalized)
            if not app.running:
                break
            app.update(delta)
            app.draw()
            await asyncio.sleep(0)
            next_frame += 1 / 60
            delay = next_frame - loop.time()
            if delay > 0:
                await asyncio.sleep(delay)
            else:
                next_frame = loop.time()
    finally:
        pygame.quit()


if __name__ == "__main__":
    asyncio.run(main())
