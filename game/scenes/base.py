import pygame

from ui import theme
from ui.widgets import Button, Toast


class BaseScene:
    title = ""

    def __init__(self, app):
        self.app = app
        self.buttons = []
        self.toast = Toast()
        self._back_rect = pygame.Rect(22, 70, 78, 48)

    def add_button(self, rect, label, action, enabled=True, detail=""):
        button = Button(rect, label, action, enabled, detail)
        self.buttons.append(button)
        return button

    def update(self, delta):
        self.toast.update(delta)

    def handle_event(self, event):
        if event.type != pygame.MOUSEBUTTONUP or event.button != 1:
            return
        if self._back_rect.collidepoint(event.pos):
            self.app.play_sound("tap")
            self.handle_back()
            return
        for button in reversed(self.buttons):
            if button.enabled and button.rect.collidepoint(event.pos):
                self.app.play_sound("tap")
                button.action()
                return
        self.handle_tap(event.pos)

    def handle_tap(self, position):
        return

    def draw(self, surface):
        surface.fill(theme.BACKGROUND)
        self.draw_header(surface)
        for button in self.buttons:
            button.draw(surface, self.app.font)

    def draw_header(self, surface):
        pygame.draw.rect(surface, theme.PANEL, (0, 0, 540, 124))
        pygame.draw.line(surface, theme.LINE, (0, 124), (540, 124), 2)
        title = self.app.font(28).render(self.title, True, theme.TEXT)
        surface.blit(title, title.get_rect(center=(300, 91)))
        back_rect = self._back_rect
        pygame.draw.rect(surface, theme.PANEL_LIGHT, back_rect, border_radius=14)
        pygame.draw.rect(surface, theme.LINE, back_rect, width=2, border_radius=14)
        label = self.app.font(16).render("Back", True, theme.TEXT)
        surface.blit(label, label.get_rect(center=back_rect.center))
        self._back_rect = back_rect

    def handle_back(self):
        if len(self.app.manager.stack) > 1:
            self.app.manager.pop()
        else:
            self.app.request_exit()

