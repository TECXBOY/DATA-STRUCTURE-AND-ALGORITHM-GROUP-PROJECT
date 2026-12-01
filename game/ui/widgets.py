import pygame

from ui import theme


class Button:
    def __init__(self, rect, label, action, enabled=True, detail=""):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.action = action
        self.enabled = enabled
        self.detail = detail

    def draw(self, surface, font_for_size):
        fill = theme.PANEL_LIGHT if self.enabled else theme.PANEL
        pygame.draw.rect(surface, fill, self.rect, border_radius=16)
        pygame.draw.rect(
            surface,
            theme.ACCENT_DARK if self.enabled else theme.LINE,
            self.rect,
            width=2,
            border_radius=16,
        )
        size = 22
        label_font = font_for_size(size)
        while size > 14 and label_font.size(self.label)[0] > self.rect.width - 28:
            size -= 1
            label_font = font_for_size(size)
        label = label_font.render(self.label, True, theme.TEXT if self.enabled else theme.MUTED)
        surface.blit(label, label.get_rect(midleft=(self.rect.x + 14, self.rect.centery - 9)))
        if self.detail:
            detail_font = font_for_size(15)
            detail = detail_font.render(self.detail, True, theme.ACCENT if self.enabled else theme.MUTED)
            surface.blit(detail, detail.get_rect(midleft=(self.rect.x + 14, self.rect.centery + 16)))


class Panel:
    @staticmethod
    def draw(surface, rect, fill=theme.PANEL, border=theme.LINE, radius=18):
        pygame.draw.rect(surface, fill, rect, border_radius=radius)
        pygame.draw.rect(surface, border, rect, width=2, border_radius=radius)


class Toast:
    def __init__(self):
        self.message = ""
        self.color = theme.TEXT
        self.remaining = 0.0

    def show(self, message, color=theme.TEXT, duration=2.2):
        self.message = message
        self.color = color
        self.remaining = duration

    def update(self, delta):
        self.remaining = max(0.0, self.remaining - delta)

    def draw(self, surface, font):
        if self.remaining <= 0:
            return
        image = font.render(self.message, True, self.color)
        rect = image.get_rect(midbottom=(270, 880)).inflate(36, 22)
        pygame.draw.rect(surface, theme.PANEL_LIGHT, rect, border_radius=14)
        pygame.draw.rect(surface, theme.LINE, rect, width=2, border_radius=14)
        surface.blit(image, image.get_rect(center=rect.center))


class StepPlayer:
    """Small shared timer and index for algorithm playback."""

    def __init__(self, on_step=None):
        self.items = []
        self.index = -1
        self.playing = False
        self.seconds_per_step = 0.8
        self.elapsed = 0.0
        self.on_step = on_step

    @property
    def current(self):
        if 0 <= self.index < len(self.items):
            return self.items[self.index]
        return None

    def load(self, items, on_step=None):
        self.items = list(items)
        self.index = -1
        self.playing = False
        self.elapsed = 0.0
        if on_step is not None:
            self.on_step = on_step

    def step(self):
        if not self.items:
            return False
        if self.index + 1 >= len(self.items):
            self.playing = False
            return False
        self.index += 1
        if self.on_step:
            self.on_step(self.current, self.index)
        if self.index + 1 == len(self.items):
            self.playing = False
        return True

    def toggle(self):
        if not self.items or self.index + 1 >= len(self.items):
            return
        self.playing = not self.playing

    def update(self, delta):
        if not self.playing:
            return
        self.elapsed += delta
        while self.elapsed >= self.seconds_per_step and self.playing:
            self.elapsed -= self.seconds_per_step
            self.step()

    def set_speed(self, seconds_per_step):
        self.seconds_per_step = max(0.15, min(2.0, seconds_per_step))


class ScrollText:
    def __init__(self, lines=None, offset=0):
        self.lines = list(lines or [])
        self.offset = offset

    def scroll(self, amount, visible_rows):
        self.offset = max(0, min(self.offset + amount, max(0, len(self.lines) - visible_rows)))
