import textwrap

import pygame

from core_adapter import official_output_lines
from scenes.base import BaseScene
from ui import theme
from ui.widgets import Panel, ScrollText


class OfficialCasesScene(BaseScene):
    title = "Official Cases"

    def __init__(self, app):
        super().__init__(app)
        self.disks = 3
        self.document = ScrollText()
        self.drag_origin = None
        self.drag_offset = 0
        self.reload()
        self.add_button((24, 145, 70, 52), "n −", lambda: self.set_disks(self.disks - 1))
        self.count_button = self.add_button((102, 145, 96, 52), "n = 3", lambda: None, False)
        self.add_button((206, 145, 70, 52), "n +", lambda: self.set_disks(self.disks + 1))
        self.add_button((294, 145, 96, 52), "Scroll up", lambda: self.scroll(-8))
        self.add_button((398, 145, 118, 52), "Scroll down", lambda: self.scroll(8))

    def set_disks(self, count):
        if 3 <= count <= 6 and count != self.disks:
            self.disks = count
            self.reload()

    def reload(self):
        self.document.lines = []
        for line in official_output_lines(self.disks):
            self.document.lines.extend(
                textwrap.wrap(
                    line,
                    width=74,
                    replace_whitespace=False,
                    drop_whitespace=False,
                    break_long_words=True,
                    break_on_hyphens=False,
                ) or [""]
            )
        self.document.offset = 0

    def scroll(self, amount):
        self.document.scroll(amount, 30)

    def handle_event(self, event):
        if event.type == pygame.MOUSEWHEEL:
            self.scroll(-event.y * 3)
            return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if 210 <= event.pos[1] <= 875:
                self.drag_origin = event.pos[1]
                self.drag_offset = self.document.offset
                return
        if event.type == pygame.MOUSEMOTION and self.drag_origin is not None:
            rows = int((self.drag_origin - event.pos[1]) / 22)
            self.document.offset = max(
                0,
                min(self.drag_offset + rows, max(0, len(self.document.lines) - 30)),
            )
            return
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self.drag_origin is not None:
            dragged = abs(event.pos[1] - self.drag_origin) > 5
            self.drag_origin = None
            if dragged:
                return
        super().handle_event(event)

    def update(self, delta):
        super().update(delta)
        self.count_button.label = f"n = {self.disks}"
        self.document.offset = max(
            0, min(self.document.offset, max(0, len(self.document.lines) - 30))
        )

    def draw(self, surface):
        super().draw(surface)
        output_rect = pygame.Rect(24, 210, 492, 666)
        Panel.draw(surface, output_rect)
        previous_clip = surface.get_clip()
        surface.set_clip(output_rect.inflate(-20, -18))
        font = self.app.font(12)
        visible_rows = 30
        for row, line in enumerate(
            self.document.lines[self.document.offset:self.document.offset + visible_rows]
        ):
            color = theme.ACCENT if line.startswith(
                ("Tower of Hanoi", "Tree built:", "Frequencies:", "====")
            ) else theme.TEXT
            surface.blit(font.render(line, True, color), (36, 220 + row * 21))
        surface.set_clip(previous_clip)

