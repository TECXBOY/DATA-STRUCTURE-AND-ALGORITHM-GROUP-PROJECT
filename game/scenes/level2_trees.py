import pygame

from core_adapter import tree_traversals
from scenes.base import BaseScene
from ui import theme
from ui.widgets import Panel, StepPlayer


NODE_POSITIONS = {
    1: (270, 148),
    2: (150, 211), 3: (390, 211),
    4: (90, 274), 5: (210, 274), 6: (330, 274), 7: (450, 274),
    8: (60, 337), 9: (120, 337), 10: (180, 337), 11: (240, 337),
    12: (300, 337), 13: (360, 337), 14: (420, 337), 15: (480, 337),
    16: (30, 397), 17: (90, 397), 18: (90, 457), 19: (150, 457),
    20: (150, 397), 21: (210, 397), 22: (210, 457), 23: (270, 457),
    24: (270, 397), 25: (330, 397), 26: (330, 457), 27: (390, 457),
    28: (390, 397), 29: (450, 397), 30: (450, 457), 31: (510, 457),
}
TRAVERSALS = (("pre", "Pre"), ("in", "In"), ("post", "Post"), ("level", "Level"))


class TreeScene(BaseScene):
    title = "Level 2 · Tree Scout"
    radius = 24

    def __init__(self, app):
        super().__init__(app)
        self.traversals = tree_traversals()
        self.tree_surface = pygame.Surface((540, 540), pygame.SRCALPHA)
        self.build_tree_surface()
        self.mode = "pre"
        self.guesses = []
        self.checked = False
        self.correct = False
        self.wrong_index = None
        self.replay_nodes = []
        self.scroll_y = 0
        self.drag_origin = None
        self.drag_start = 0
        self.dragged = False
        self.player = StepPlayer(self.apply_replay_step)
        self.mode_buttons = {}
        for index, (mode, label) in enumerate(TRAVERSALS):
            rect = (20 + index * 125, 515, 118, 52)
            self.mode_buttons[mode] = self.add_button(
                rect, label, lambda mode=mode: self.set_mode(mode)
            )
        self.add_button((24, 580, 150, 54), "Check", self.check)
        self.add_button((195, 580, 150, 54), "Undo", self.undo)
        self.add_button((366, 580, 150, 54), "Replay", self.start_replay)
        self.play_button = self.add_button((24, 645, 150, 54), "Play", self.player.toggle)
        self.step_button = self.add_button((195, 645, 150, 54), "Step", self.player.step)
        self.speed_button = self.add_button((366, 645, 150, 54), "Speed 0.8s", self.cycle_speed)

    def set_mode(self, mode):
        if self.mode != mode:
            self.mode = mode
        self.guesses = []
        self.checked = False
        self.correct = False
        self.wrong_index = None
        self.replay_nodes = []
        self.player.load([])

    def undo(self):
        if self.guesses:
            self.guesses.pop()
            self.checked = False
            self.correct = False
            self.wrong_index = None

    def check(self):
        expected = self.traversals[self.mode]
        self.checked = True
        self.correct = self.guesses == expected
        self.wrong_index = next(
            (index for index, (guess, answer) in enumerate(zip(self.guesses, expected))
             if guess != answer),
            min(len(self.guesses), len(expected)) if len(self.guesses) != len(expected) else None,
        )
        if self.correct:
            self.app.mark_complete(2)
            self.app.play_sound("success")
            self.toast.show(f"{self.mode.title()}-order correct · vault opened", theme.SUCCESS, 3)
        else:
            self.app.play_sound("error")
            self.toast.show("Not quite · check the first incorrect position.", theme.DANGER)

    def start_replay(self):
        self.guesses = []
        self.checked = False
        self.correct = False
        self.wrong_index = None
        self.replay_nodes = []
        self.player.load(self.traversals[self.mode])

    def apply_replay_step(self, node, index):
        self.replay_nodes.append(node)

    def cycle_speed(self):
        speeds = (0.4, 0.8, 1.2)
        current = min(range(3), key=lambda index: abs(speeds[index] - self.player.seconds_per_step))
        value = speeds[(current + 1) % 3]
        self.player.set_speed(value)
        self.speed_button.label = f"Speed {value:.1f}s"

    def update(self, delta):
        super().update(delta)
        self.player.update(delta)
        self.play_button.label = "Pause" if self.player.playing else "Play"
        self.play_button.enabled = bool(self.player.items)
        self.step_button.enabled = bool(self.player.items)
        self.speed_button.label = f"Speed {self.player.seconds_per_step:.1f}s"
        for mode, button in self.mode_buttons.items():
            button.label = mode.title() + (" ✓" if mode == self.mode else "")

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if 128 <= event.pos[1] <= 505:
                self.drag_origin = event.pos[1]
                self.drag_start = self.scroll_y
                self.dragged = False
                return
        if event.type == pygame.MOUSEMOTION and self.drag_origin is not None:
            movement = event.pos[1] - self.drag_origin
            if abs(movement) > 5:
                self.dragged = True
                self.scroll_y = max(-80, min(80, self.drag_start + movement))
            return
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self.drag_origin is not None:
            was_dragged = self.dragged
            self.drag_origin = None
            self.dragged = False
            if was_dragged:
                return
        super().handle_event(event)

    def handle_tap(self, position):
        if self.player.playing or self.dragged:
            return
        x, y = position[0], position[1] - self.scroll_y
        for node, center in NODE_POSITIONS.items():
            if (x - center[0]) ** 2 + (y - center[1]) ** 2 <= self.radius ** 2:
                if node not in self.guesses and len(self.guesses) < 31:
                    self.guesses.append(node)
                    self.app.play_sound("tap")
                    self.checked = False
                    self.correct = False
                    self.wrong_index = None
                    if len(self.guesses) == 31:
                        self.check()
                return

    def build_tree_surface(self):
        for node in range(2, 32):
            parent = node // 2
            start = NODE_POSITIONS[parent]
            end = NODE_POSITIONS[node]
            pygame.draw.line(self.tree_surface, theme.LINE, start, end, 3)
        for node, center in NODE_POSITIONS.items():
            pygame.draw.circle(self.tree_surface, theme.PANEL_LIGHT, center, self.radius)
            pygame.draw.circle(self.tree_surface, theme.TEXT, center, self.radius, 2)
            label = self.app.font(15).render(str(node), True, theme.TEXT)
            self.tree_surface.blit(label, label.get_rect(center=center))

    def draw(self, surface):
        super().draw(surface)
        surface.blit(
            self.app.font(15).render("Choose a traversal, then tap nodes in order.", True, theme.MUTED),
            (42, 130),
        )
        previous_clip = surface.get_clip()
        surface.set_clip(pygame.Rect(0, 128, 540, 382))
        surface.blit(self.tree_surface, (0, self.scroll_y))
        active_replay = self.replay_nodes[-1] if self.replay_nodes else None
        wrong_node = None
        if self.checked and self.wrong_index is not None:
            if self.wrong_index < len(self.guesses):
                wrong_node = self.guesses[self.wrong_index]
            elif self.wrong_index < len(self.traversals[self.mode]):
                wrong_node = self.traversals[self.mode][self.wrong_index]
        for node in set(self.guesses) | set(self.replay_nodes) | (
            set(NODE_POSITIONS) if self.checked and self.correct else set()
        ):
            position = NODE_POSITIONS[node]
            center = (position[0], position[1] + self.scroll_y)
            if not 130 <= center[1] <= 505:
                continue
            guess_index = self.guesses.index(node) if node in self.guesses else None
            replayed = node in self.replay_nodes
            fill = theme.ACCENT_DARK if replayed else theme.PANEL_LIGHT
            if self.checked and node == wrong_node:
                fill = theme.DANGER
            if self.checked and self.correct:
                fill = theme.SUCCESS
            pygame.draw.circle(surface, fill, center, self.radius)
            pygame.draw.circle(
                surface,
                theme.ACCENT if node == active_replay else theme.TEXT,
                center,
                self.radius,
                2,
            )
            label = self.app.font(15).render(str(node), True, theme.TEXT)
            surface.blit(label, label.get_rect(center=center))
            if guess_index is not None:
                badge_center = (center[0] + 18, center[1] - 18)
                pygame.draw.circle(surface, theme.WARNING, badge_center, 12)
                badge = self.app.font(12).render(str(guess_index + 1), True, theme.BACKGROUND)
                surface.blit(badge, badge.get_rect(center=badge_center))
        surface.set_clip(previous_clip)

        Panel.draw(surface, pygame.Rect(28, 710, 484, 162))
        expected = self.traversals[self.mode]
        if self.checked and self.correct:
            result = "Correct · all 31 nodes match"
        elif self.checked and self.wrong_index is not None:
            result = f"First mismatch at position {self.wrong_index + 1}"
            if self.wrong_index < len(expected):
                result += f" · expected {expected[self.wrong_index]}"
        elif self.checked:
            result = "Incomplete traversal"
        else:
            result = f"{self.mode.title()} order · {len(self.guesses)} / 31 selected"
        surface.blit(self.app.font(16).render(result, True, theme.ACCENT), (44, 722))
        shown = self.guesses if self.guesses else self.replay_nodes
        prefix = "Your order: " if self.guesses else "Replay: "
        values = " ".join(map(str, shown))
        chunks = [values[index:index + 53] for index in range(0, len(values), 53)] or ["—"]
        for row, chunk in enumerate(chunks[:4]):
            surface.blit(
                self.app.font(13).render(prefix if row == 0 else "           " + chunk, True, theme.TEXT),
                (44, 749 + row * 24),
            )
            if row == 0:
                surface.blit(
                    self.app.font(13).render(chunk, True, theme.TEXT),
                    (126, 749),
                )

