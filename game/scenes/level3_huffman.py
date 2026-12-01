import pygame

from core_adapter import huffman_data
from scenes.base import BaseScene
from ui import theme
from ui.widgets import Panel, StepPlayer


SYMBOL_X = {"a": 60, "b": 165, "c": 270, "d": 375, "e": 480}


class HuffmanScene(BaseScene):
    title = "Level 3 · Huffman Forge"

    def __init__(self, app):
        super().__init__(app)
        self.data = huffman_data()
        self.auto_building = False
        self.nodes = {}
        self.active = []
        self.selected = []
        self.merge_count = 0
        self.hint = "Select the two lowest-weight nodes to merge."
        self.player = StepPlayer(self.apply_auto_step)
        self.reset_game()
        self.add_button((24, 578, 150, 56), "Clear picks", self.clear_selection)
        self.add_button((195, 578, 150, 56), "Reset", self.reset_game)
        self.add_button((366, 578, 150, 56), "Auto-build", self.auto_build)
        self.play_button = self.add_button((24, 645, 150, 56), "Play", self.player.toggle)
        self.step_button = self.add_button((195, 645, 150, 56), "Step", self.player.step)
        self.speed_button = self.add_button((366, 645, 150, 56), "Speed 0.8s", self.cycle_speed)

    def reset_game(self):
        self.nodes = {}
        self.active = []
        for symbol, weight in self.data["frequencies"].items():
            key = f"leaf:{symbol}"
            self.nodes[key] = {
                "key": key,
                "symbol": symbol,
                "weight": weight,
                "left": None,
                "right": None,
                "slots": {symbol},
                "height": 0,
            }
            self.active.append(key)
        self.selected = []
        self.merge_count = 0
        self.hint = "Select the two lowest-weight nodes to merge."
        self.auto_building = False
        self.player.load([])

    def clear_selection(self):
        self.selected = []

    def lowest_weights(self):
        return sorted(node["weight"] for node in (self.nodes[key] for key in self.active))[:2]

    def merge(self, first_key, second_key, result_key=None):
        if first_key not in self.active or second_key not in self.active:
            raise ValueError("Huffman merge must use two active nodes")
        first = self.nodes[first_key]
        second = self.nodes[second_key]
        if result_key is None:
            result_key = f"player:{self.merge_count + 1}"
        merged = {
            "key": result_key,
            "symbol": None,
            "weight": first["weight"] + second["weight"],
            "left": first_key,
            "right": second_key,
            "slots": first["slots"] | second["slots"],
            "height": max(first["height"], second["height"]) + 1,
        }
        self.nodes[result_key] = merged
        self.active.remove(first_key)
        self.active.remove(second_key)
        self.active.append(result_key)
        self.merge_count += 1
        self.selected = []
        if len(self.active) == 1:
            self.hint = "Tree complete · reference codes below."
            self.app.mark_complete(3)
        return merged

    def auto_build(self):
        self.reset_game()
        self.auto_building = True
        self.hint = "Submitted algorithm · step through its Huffman merges."
        self.player.load(self.data["merges"])

    def apply_auto_step(self, merge, index):
        self.merge(merge["left_key"], merge["right_key"], merge["key"])
        self.hint = (
            f"Merge {merge['left']} ({merge['left_weight']}) + "
            f"{merge['right']} ({merge['right_weight']}) = {merge['weight']}"
        )

    def cycle_speed(self):
        speeds = (0.4, 0.8, 1.2)
        current = min(range(3), key=lambda index: abs(speeds[index] - self.player.seconds_per_step))
        value = speeds[(current + 1) % 3]
        self.player.set_speed(value)
        self.speed_button.label = f"Speed {value:.1f}s"

    def handle_tap(self, position):
        if self.auto_building or position[1] < 195 or position[1] > 558:
            return
        for key in self.active:
            x, y = self.node_position(key)
            if abs(position[0] - x) <= 38 and abs(position[1] - y) <= 30:
                if key in self.selected:
                    self.selected.remove(key)
                    return
                self.selected.append(key)
                if len(self.selected) == 2:
                    self.try_merge()
                return

    def try_merge(self):
        first_key, second_key = self.selected
        chosen = sorted((self.nodes[first_key]["weight"], self.nodes[second_key]["weight"]))
        required = self.lowest_weights()
        if chosen != required:
            self.selected = []
            self.hint = f"Hint: choose weights {required[0]} and {required[1]}."
            self.app.play_sound("error")
            self.toast.show(self.hint, theme.WARNING)
            return
        total = sum(chosen)
        self.merge(first_key, second_key)
        self.hint = f"Correct merge · {chosen[0]} + {chosen[1]} = {total}"
        self.app.play_sound("tap")
        if len(self.active) == 1:
            self.app.play_sound("success")
            self.toast.show("Huffman tree complete · vault opened", theme.SUCCESS, 3)

    def node_position(self, key):
        node = self.nodes[key]
        x = sum(SYMBOL_X[symbol] for symbol in node["slots"]) / len(node["slots"])
        y = 520 - node["height"] * 72
        return round(x), y

    def update(self, delta):
        super().update(delta)
        self.player.update(delta)
        self.play_button.label = "Pause" if self.player.playing else "Play"
        self.play_button.enabled = bool(self.player.items)
        self.step_button.enabled = bool(self.player.items)
        self.speed_button.label = f"Speed {self.player.seconds_per_step:.1f}s"

    def draw(self, surface):
        super().draw(surface)
        Panel.draw(surface, pygame.Rect(28, 145, 484, 54))
        status = f"Merge {self.merge_count} / 4   ·   {self.hint}"
        surface.blit(self.app.font(15).render(status, True, theme.ACCENT), (42, 162))

        for node in self.nodes.values():
            if node["left"] is None:
                continue
            start = self.node_position(node["key"])
            for child_key in (node["left"], node["right"]):
                end = self.node_position(child_key)
                pygame.draw.line(surface, theme.LINE, start, end, 3)
        for key, node in self.nodes.items():
            x, y = self.node_position(key)
            rect = pygame.Rect(x - 34, y - 25, 68, 50)
            fill = theme.ACCENT_DARK if key in self.selected else theme.PANEL_LIGHT
            if key in self.active and key not in self.selected:
                fill = (43, 61, 82)
            pygame.draw.rect(surface, fill, rect, border_radius=14)
            pygame.draw.rect(surface, theme.ACCENT if key in self.selected else theme.LINE, rect, 2, border_radius=14)
            label_text = node["symbol"] if node["symbol"] else f"[{node['weight']}]"
            label = self.app.font(18).render(label_text, True, theme.TEXT)
            surface.blit(label, label.get_rect(center=(x, y - 5)))
            weight = self.app.font(12).render(str(node["weight"]), True, theme.MUTED)
            surface.blit(weight, weight.get_rect(center=(x, y + 15)))

        Panel.draw(surface, pygame.Rect(28, 720, 484, 154))
        if self.merge_count == 4:
            header = (
                f"Algorithm output · {self.data['encoded_bits']} bits  ·  "
                f"fixed {self.data['fixed_bits']}  ·  save {self.data['saving_bits']}"
            )
            surface.blit(self.app.font(15).render(header, True, theme.ACCENT), (42, 731))
            for index, symbol in enumerate(sorted(self.data["codes"])):
                text = (
                    f"{symbol}  freq {self.data['frequencies'][symbol]}  "
                    f"code {self.data['codes'][symbol]}"
                )
                surface.blit(
                    self.app.font(15).render(text, True, theme.TEXT),
                    (48, 754 + index * 22),
                )
        else:
            text = self.app.font(15).render(
                "Choose the current two smallest weights. Tied weights are both valid.",
                True,
                theme.MUTED,
            )
            surface.blit(text, text.get_rect(center=(270, 780)))

