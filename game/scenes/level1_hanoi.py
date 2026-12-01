import pygame

from core_adapter import hanoi_moves
from scenes.base import BaseScene
from ui import theme
from ui.widgets import Panel, StepPlayer


class HanoiScene(BaseScene):
    title = "Level 1 · Hanoi"
    peg_centers = (110, 270, 430)
    peg_names = "ABC"

    def __init__(self, app):
        super().__init__(app)
        self.disks = 3
        self.pegs = {}
        self.history = []
        self.selected = None
        self.solution_active = False
        self.solution_pegs = {}
        self.solution_moves = []
        self.solution_text = ""
        self.solution_log = []
        self.player = StepPlayer(self.apply_solution_step)
        self.reset_game()
        self.add_button((42, 752, 142, 56), "Undo", self.undo)
        self.add_button((199, 752, 142, 56), "Reset", self.reset_game)
        self.add_button((356, 752, 142, 56), "Show solution", self.start_solution)
        self.play_button = self.add_button((42, 818, 142, 56), "Play", self.player.toggle)
        self.step_button = self.add_button((199, 818, 142, 56), "Step", self.player.step)
        self.speed_button = self.add_button((356, 818, 142, 56), "Speed 0.8s", self.cycle_speed)
        self.add_button((42, 150, 54, 54), "−", lambda: self.set_disks(self.disks - 1))
        self.add_button((444, 150, 54, 54), "+", lambda: self.set_disks(self.disks + 1))

    def set_disks(self, count):
        if 3 <= count <= 6:
            self.disks = count
            self.reset_game()

    def reset_game(self):
        self.pegs = {"A": list(range(self.disks, 0, -1)), "B": [], "C": []}
        self.history = []
        self.selected = None
        self.solution_active = False
        self.solution_text = ""
        self.solution_log = []
        self.player.load([])

    def cycle_speed(self):
        speeds = (0.4, 0.8, 1.2)
        current = min(range(len(speeds)), key=lambda index: abs(speeds[index] - self.player.seconds_per_step))
        value = speeds[(current + 1) % len(speeds)]
        self.player.set_speed(value)
        self.speed_button.label = f"Speed {value:.1f}s"

    def start_solution(self):
        if self.solution_active:
            self.solution_active = False
            self.player.load([])
            return
        self.solution_moves = hanoi_moves(self.disks)
        self.solution_pegs = {"A": list(range(self.disks, 0, -1)), "B": [], "C": []}
        self.solution_text = "Solution ready · use Play or Step"
        self.solution_log = []
        self.solution_active = True
        self.player.load(self.solution_moves)

    def apply_solution_step(self, move, index):
        disk = self.solution_pegs[move["source"]].pop()
        if disk != move["disk"]:
            raise ValueError("Hanoi solver move did not match the displayed peg state")
        self.solution_pegs[move["target"]].append(disk)
        self.solution_text = (
            f"Move {move['number']}: disk {disk} from "
            f"{move['source']} to {move['target']}"
        )
        self.solution_log.append(self.solution_text)

    def undo(self):
        if self.solution_active or not self.history:
            return
        source, target, disk = self.history.pop()
        if self.pegs[target].pop() != disk:
            raise ValueError("Hanoi move history did not match the peg state")
        self.pegs[source].append(disk)
        self.selected = None

    def handle_tap(self, position):
        if self.solution_active or not 48 <= position[0] <= 492 or not 285 <= position[1] <= 650:
            return
        peg_index = min(range(3), key=lambda index: abs(position[0] - self.peg_centers[index]))
        if abs(position[0] - self.peg_centers[peg_index]) > 75:
            return
        peg = self.peg_names[peg_index]
        if self.selected is None:
            if self.pegs[peg]:
                self.selected = peg
            return
        if self.selected == peg:
            self.selected = None
            return
        disk = self.pegs[self.selected][-1]
        if self.pegs[peg] and self.pegs[peg][-1] < disk:
            self.app.play_sound("error")
            self.toast.show("A larger disk cannot cover a smaller one.", theme.DANGER)
            self.selected = None
            return
        source = self.selected
        self.pegs[source].pop()
        self.pegs[peg].append(disk)
        self.history.append((source, peg, disk))
        self.app.play_sound("tap")
        self.selected = None
        if self.pegs["C"] == list(range(self.disks, 0, -1)):
            self.app.mark_complete(1)
            moves = len(self.history)
            optimal = 2**self.disks - 1
            rating = "Perfect · optimal moves" if moves == optimal else "Vault opened"
            self.app.play_sound("success")
            self.toast.show(f"{rating} · {moves}/{optimal} moves", theme.SUCCESS, 3.2)

    def update(self, delta):
        super().update(delta)
        self.player.update(delta)
        self.play_button.label = "Pause" if self.player.playing else "Play"
        self.speed_button.label = f"Speed {self.player.seconds_per_step:.1f}s"
        self.step_button.enabled = bool(self.player.items)
        self.play_button.enabled = bool(self.player.items)

    def draw(self, surface):
        super().draw(surface)
        count_panel = pygame.Rect(118, 148, 304, 58)
        Panel.draw(surface, count_panel)
        count_label = self.app.font(19).render(
            f"{self.disks} disks", True, theme.TEXT
        )
        surface.blit(count_label, count_label.get_rect(center=count_panel.center))

        moves = len(self.history)
        optimal = 2**self.disks - 1
        move_text = self.app.font(20).render(
            f"Moves  {moves}   /   Optimal  {optimal}", True, theme.ACCENT
        )
        surface.blit(move_text, move_text.get_rect(center=(270, 242)))
        board = pygame.Rect(26, 270, 488, 390)
        Panel.draw(surface, board)
        state = self.solution_pegs if self.solution_active else self.pegs
        base_y = 614
        pygame.draw.line(surface, theme.MUTED, (60, base_y), (480, base_y), 6)
        for index, peg in enumerate(self.peg_names):
            x = self.peg_centers[index]
            pygame.draw.line(surface, theme.LINE, (x, 326), (x, base_y), 8)
            for level, disk in enumerate(state[peg]):
                width = 64 + disk * 35
                y = base_y - (level + 1) * 46
                selected = (not self.solution_active and peg == self.selected and level == len(state[peg]) - 1)
                color = theme.ACCENT if selected else (
                    (53 + disk * 16, 97 + disk * 12, 144 + disk * 8)
                )
                rect = pygame.Rect(x - width // 2, y, width, 36)
                pygame.draw.rect(surface, color, rect, border_radius=10)
                pygame.draw.rect(surface, theme.TEXT, rect, width=1, border_radius=10)
                number = self.app.font(17).render(str(disk), True, theme.TEXT)
                surface.blit(number, number.get_rect(center=rect.center))
            label = self.app.font(18).render(peg, True, theme.TEXT)
            surface.blit(label, label.get_rect(center=(x, 640)))
        log_panel = pygame.Rect(38, 668, 464, 72)
        Panel.draw(surface, log_panel, fill=theme.PANEL)
        if self.solution_active:
            log_lines = self.solution_log[-3:] or [self.solution_text]
        else:
            log_lines = [
                f"Move {index}: disk {disk} from {source} to {target}"
                for index, (source, target, disk) in enumerate(self.history[-3:], max(1, len(self.history) - 2))
            ] or ["Tap a peg, then tap its destination."]
        for line_index, line in enumerate(log_lines):
            image = self.app.font(14).render(line, True, theme.MUTED)
            surface.blit(image, (52, 672 + line_index * 21))

