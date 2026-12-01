import pygame

from scenes.base import BaseScene
from ui import theme
from ui.widgets import Panel


class AboutScene(BaseScene):
    title = "About / Team"

    def __init__(self, app):
        super().__init__(app)

    def draw(self, surface):
        super().draw(surface)
        panel = pygame.Rect(30, 170, 480, 400)
        Panel.draw(surface, panel)
        lines = [
            ("DCOMP320 · Semester 005", 22, theme.ACCENT),
            ("Limkokwing University of Creative Technology", 18, theme.TEXT),
            ("Sierra Leone", 18, theme.TEXT),
            ("", 16, theme.MUTED),
            ("Project team", 20, theme.ACCENT),
            ("Mohamed Lamin Koroma (lead)", 17, theme.TEXT),
            ("Alpheous M. Conteh", 17, theme.TEXT),
            ("Mustapha Bayoh", 17, theme.TEXT),
            ("Fatima Osman Jalloh", 17, theme.TEXT),
            ("Haja Isatu Kalokoh", 17, theme.TEXT),
        ]
        y = 206
        for text, size, color in lines:
            image = self.app.font(size).render(text, True, color)
            surface.blit(image, (56, y))
            y += 38
        note = self.app.font(17).render(
            "Algorithms are reused from the submitted project.", True, theme.MUTED
        )
        surface.blit(note, note.get_rect(center=(270, 628)))

