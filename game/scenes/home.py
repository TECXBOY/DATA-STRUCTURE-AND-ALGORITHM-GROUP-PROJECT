import pygame

from scenes.base import BaseScene
from ui import theme


class HomeScene(BaseScene):
    title = "Hanoi Vault"

    def __init__(self, app):
        super().__init__(app)
        self.level_buttons = {
            1: self.add_button(
                (40, 214, 460, 92), "Level 1  ·  Hanoi",
                lambda: self.open_level(1), True, self.status(1),
            )
        }
        for level, label, y in (
            (2, "Level 2  ·  Tree Scout", 322),
            (3, "Level 3  ·  Huffman Forge", 430),
            (4, "Level 4  ·  Route Runner", 538),
        ):
            unlocked = level <= app.unlocked_level
            self.level_buttons[level] = self.add_button(
                (40, y, 460, 92),
                label,
                lambda level=level: self.open_level(level),
                unlocked,
                self.status(level),
            )
        self.add_button((40, 674, 220, 76), "Official Cases", self.open_official)
        self.add_button((280, 674, 220, 76), "About / Team", self.open_about)

    def update(self, delta):
        super().update(delta)
        for level, button in self.level_buttons.items():
            button.enabled = level <= self.app.unlocked_level
            button.detail = self.status(level)

    def status(self, level):
        if level in self.app.completed_levels:
            return "COMPLETED"
        if level <= self.app.unlocked_level:
            return "UNLOCKED"
        return "LOCKED"

    def open_level(self, level):
        if level > self.app.unlocked_level:
            return
        modules = {
            1: ("scenes.level1_hanoi", "HanoiScene"),
            2: ("scenes.level2_trees", "TreeScene"),
            3: ("scenes.level3_huffman", "HuffmanScene"),
            4: ("scenes.level4_graphs", "GraphScene"),
        }
        module_name, class_name = modules[level]
        module = __import__(module_name, fromlist=[class_name])
        self.app.manager.push(getattr(module, class_name)(self.app))

    def open_official(self):
        module = __import__("scenes.official_cases", fromlist=["OfficialCasesScene"])
        self.app.manager.push(module.OfficialCasesScene(self.app))

    def open_about(self):
        module = __import__("scenes.about", fromlist=["AboutScene"])
        self.app.manager.push(module.AboutScene(self.app))

    def draw(self, surface):
        super().draw(surface)
        label = self.app.font(18).render(
            "Four algorithm challenges. One vault.", True, theme.MUTED
        )
        surface.blit(label, label.get_rect(center=(270, 160)))
        pygame.draw.circle(surface, theme.ACCENT, (484, 100), 5)

