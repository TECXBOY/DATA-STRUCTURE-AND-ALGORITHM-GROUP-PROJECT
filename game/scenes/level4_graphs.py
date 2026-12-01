import pygame

from core_adapter import dijkstra_steps, graph_data, prim_result
from scenes.base import BaseScene
from ui import theme
from ui.widgets import Panel, StepPlayer


FIGURE_POSITIONS = {
    1: {
        "A": (60, 390), "B": (450, 225), "C": (470, 390), "D": (155, 285),
        "E": (310, 460), "F": (145, 460), "G": (230, 380), "H": (300, 275),
        "I": (385, 375), "J": (420, 490), "K": (255, 500), "L": (495, 500),
    },
    2: {
        "A": (65, 300), "B": (150, 245), "C": (245, 200), "D": (185, 365),
        "E": (285, 325), "F": (380, 250), "G": (300, 435), "H": (415, 385),
        "I": (100, 480), "J": (485, 485),
    },
}


class GraphScene(BaseScene):
    title = "Level 4 · Route Runner"

    def __init__(self, app):
        super().__init__(app)
        self.figure = 1
        self.mode = "route"
        self.target_index = 1
        self.show_matrix = False
        self.matrix_scroll = 0
        self.matrix_drag_start = None
        self.matrix_drag_offset = 0
        self._load_figure()
        self.player = StepPlayer(self.apply_playback_step)
        self.add_button((24, 145, 150, 52), "Figure 1", self.toggle_figure)
        self.mode_button = self.add_button((195, 145, 150, 52), "Prim mode", self.toggle_mode)
        self.target_button = self.add_button((366, 145, 150, 52), "Target: L", self.next_target)
        self.add_button((24, 565, 150, 54), "Reset route", self.reset_route)
        self.reveal_button = self.add_button((195, 565, 150, 54), "Reveal Dijkstra", self.reveal_dijkstra)
        self.matrix_button = self.add_button((366, 565, 150, 54), "Show matrix", self.toggle_matrix)
        self.play_button = self.add_button((24, 630, 150, 54), "Play", self.player.toggle)
        self.step_button = self.add_button((195, 630, 150, 54), "Step", self.player.step)
        self.speed_button = self.add_button((366, 630, 150, 54), "Speed 0.8s", self.cycle_speed)

    def _load_figure(self):
        self.data = graph_data(self.figure)
        self.labels = self.data["labels"]
        self.matrix = self.data["matrix"]
        self.positions = FIGURE_POSITIONS[self.figure]
        self.optimal_distances = self.data["distances"]
        self.optimal_paths = self.data["paths"]
        self.prim = prim_result(self.figure)
        self.route = ["A"]
        self.route_cost = 0
        self.route_result = ""
        self.user_edges = []
        self.prim_edges = []
        self.dijkstra_trace = []
        self.dijkstra_distances = {}
        self.settled = []
        self.matrix_scroll = 0
        self.graph_surface = pygame.Surface((540, 560), pygame.SRCALPHA)
        self.build_graph_surface()

    def build_graph_surface(self):
        for source, target, weight in self.data["edges"]:
            start = self.positions[source]
            end = self.positions[target]
            pygame.draw.line(self.graph_surface, theme.LINE, start, end, 2)
            midpoint = ((start[0] + end[0]) // 2, (start[1] + end[1]) // 2)
            label_rect = pygame.Rect(midpoint[0] - 14, midpoint[1] - 10, 28, 20)
            pygame.draw.rect(self.graph_surface, theme.BACKGROUND, label_rect, border_radius=6)
            weight_label = self.app.font(13).render(str(weight), True, theme.TEXT)
            self.graph_surface.blit(weight_label, weight_label.get_rect(center=midpoint))

    @property
    def target(self):
        if self.figure == 1:
            return "L"
        return self.labels[self.target_index]

    def reset_route(self):
        self.route = ["A"]
        self.route_cost = 0
        self.route_result = ""
        self.user_edges = []

    def toggle_figure(self):
        self.figure = 2 if self.figure == 1 else 1
        self.mode = "route"
        self.show_matrix = False
        self._load_figure()
        if self.figure == 2:
            self.target_index = self.labels.index("J")
        self.player.load([])

    def next_target(self):
        if self.figure == 2:
            self.target_index += 1
            if self.target_index >= len(self.labels):
                self.target_index = 1
            self.reset_route()

    def toggle_mode(self):
        self.mode = "prim" if self.mode == "route" else "route"
        self.player.load([])
        self.prim_edges = []
        self.dijkstra_distances = {}
        self.settled = []
        self.reset_route()
        if self.mode == "prim":
            self.prim = prim_result(self.figure)
            self.player.load(self.prim["edges"])

    def toggle_matrix(self):
        self.show_matrix = not self.show_matrix

    def reveal_dijkstra(self):
        if self.mode != "route":
            self.toast.show("Switch to route mode to reveal Dijkstra.", theme.WARNING)
            return
        self.dijkstra_trace = dijkstra_steps(self.figure)
        self.dijkstra_distances = {label: None for label in self.labels}
        self.dijkstra_distances["A"] = 0
        self.settled = []
        self.player.load(self.dijkstra_trace)

    def apply_playback_step(self, item, index):
        if self.mode == "prim":
            self.prim_edges.append(tuple(item))
            return
        self.settled.append(item["vertex"])
        for relaxation in item["relaxations"]:
            vertex = relaxation["edge"].split("->")[1]
            self.dijkstra_distances[vertex] = relaxation["distance"]

    def cycle_speed(self):
        speeds = (0.4, 0.8, 1.2)
        current = min(range(3), key=lambda index: abs(speeds[index] - self.player.seconds_per_step))
        value = speeds[(current + 1) % 3]
        self.player.set_speed(value)
        self.speed_button.label = f"Speed {value:.1f}s"

    def edge_weight(self, source, target):
        return self.matrix[self.labels.index(source)][self.labels.index(target)]

    def handle_event(self, event):
        if self.show_matrix:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and 180 <= event.pos[1] <= 545:
                self.matrix_drag_start = event.pos[1]
                self.matrix_drag_offset = self.matrix_scroll
                return
            if event.type == pygame.MOUSEMOTION and self.matrix_drag_start is not None:
                self.matrix_scroll = max(
                    0, min(80, self.matrix_drag_offset + event.pos[1] - self.matrix_drag_start)
                )
                return
            if event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self.matrix_drag_start is not None:
                was_dragged = abs(event.pos[1] - self.matrix_drag_start) > 5
                self.matrix_drag_start = None
                if was_dragged:
                    return
        super().handle_event(event)

    def handle_tap(self, position):
        if self.show_matrix or self.mode != "route" or self.route_result:
            return
        if not 200 <= position[1] <= 550:
            return
        vertex = min(
            self.labels,
            key=lambda label: (position[0] - self.positions[label][0]) ** 2
            + (position[1] - self.positions[label][1]) ** 2,
        )
        x, y = self.positions[vertex]
        if (position[0] - x) ** 2 + (position[1] - y) ** 2 > 30**2:
            return
        current = self.route[-1]
        if vertex == current or vertex in self.route:
            return
        weight = self.edge_weight(current, vertex)
        if not weight:
            self.app.play_sound("error")
            self.toast.show(f"{current} and {vertex} are not connected.", theme.DANGER)
            return
        self.route.append(vertex)
        self.route_cost += weight
        self.user_edges.append((current, vertex, weight))
        self.app.play_sound("tap")
        if vertex == self.target:
            optimum = self.optimal_distances[self.target]
            self.route_result = (
                "Shortest route!" if self.route_cost == optimum else
                f"Route cost {self.route_cost} · optimum {optimum}"
            )
            if self.route_cost == optimum:
                self.app.mark_complete(4)
                self.app.play_sound("success")
                self.toast.show("Optimal route · vault opened", theme.SUCCESS, 3)
            else:
                self.app.play_sound("error")
                self.toast.show(self.route_result, theme.WARNING, 3)

    def update(self, delta):
        super().update(delta)
        self.player.update(delta)
        self.mode_button.label = "Prim: ON" if self.mode == "prim" else "Prim mode"
        self.target_button.label = f"Target: {self.target}"
        self.target_button.enabled = self.figure == 2
        self.matrix_button.label = "Hide matrix" if self.show_matrix else "Show matrix"
        self.play_button.label = "Pause" if self.player.playing else "Play"
        self.play_button.enabled = bool(self.player.items)
        self.step_button.enabled = bool(self.player.items)
        self.speed_button.label = f"Speed {self.player.seconds_per_step:.1f}s"
        self.reveal_button.enabled = self.mode == "route"

    def draw(self, surface):
        super().draw(surface)
        if self.show_matrix:
            self.draw_matrix(surface)
        else:
            self.draw_graph(surface)
        self.draw_status(surface)

    def draw_graph(self, surface):
        surface.blit(self.graph_surface, (0, 0))
        for source, target, weight in self.user_edges:
            start = self.positions[source]
            end = self.positions[target]
            pygame.draw.line(surface, theme.ACCENT, start, end, 5)
        for source, target, weight in self.prim_edges:
            start = self.positions[source]
            end = self.positions[target]
            pygame.draw.line(surface, theme.SUCCESS, start, end, 5)
        visited = set(self.route)
        settled = set(self.settled)
        for label in self.labels:
            x, y = self.positions[label]
            if label in visited:
                fill = theme.ACCENT_DARK
            elif label in settled:
                fill = (35, 91, 77)
            else:
                fill = theme.PANEL_LIGHT
            pygame.draw.circle(surface, fill, (x, y), 24)
            pygame.draw.circle(surface, theme.TEXT, (x, y), 24, 2)
            text = self.app.font(15).render(label, True, theme.TEXT)
            surface.blit(text, text.get_rect(center=(x, y)))
            if self.dijkstra_distances:
                distance = self.dijkstra_distances.get(label)
                value = "∞" if distance is None else str(distance)
                label_image = self.app.font(12).render(value, True, theme.ACCENT)
                surface.blit(label_image, label_image.get_rect(center=(x, y - 31)))
        direction = (
            f"Figure {self.figure} · build A → {self.target}"
            if self.mode == "route" else f"Figure {self.figure} · Prim minimum spanning tree"
        )
        surface.blit(self.app.font(15).render(direction, True, theme.MUTED), (34, 536))

    def draw_matrix(self, surface):
        pygame.draw.rect(surface, theme.PANEL, (10, 190, 520, 360), border_radius=14)
        previous_clip = surface.get_clip()
        surface.set_clip(pygame.Rect(16, 195, 508, 350))
        start_x = 50
        cell_width = 38
        row_height = 28
        header_y = 204 + self.matrix_scroll
        for column, label in enumerate(self.labels):
            image = self.app.font(13).render(label, True, theme.ACCENT)
            surface.blit(image, image.get_rect(center=(start_x + column * cell_width, header_y)))
        for row, label in enumerate(self.labels):
            y = header_y + (row + 1) * row_height
            image = self.app.font(13).render(label, True, theme.ACCENT)
            surface.blit(image, image.get_rect(center=(18, y)))
            for column, weight in enumerate(self.matrix[row]):
                value = "·" if weight == 0 else str(weight)
                cell = self.app.font(12).render(value, True, theme.TEXT)
                surface.blit(cell, cell.get_rect(center=(start_x + column * cell_width, y)))
        surface.set_clip(previous_clip)
        caption = self.app.font(14).render(
            f"Figure {self.figure} adjacency matrix · drag to scroll", True, theme.MUTED
        )
        surface.blit(caption, caption.get_rect(center=(270, 178)))

    def draw_status(self, surface):
        Panel.draw(surface, pygame.Rect(28, 700, 484, 174))
        if self.mode == "prim":
            total = sum(edge[2] for edge in self.prim_edges)
            status = f"Prim · {len(self.prim_edges)} / {len(self.prim['edges'])} edges · weight {total}"
            detail = "Green edges are the project's Prim output."
            detail_rows = [detail]
        elif self.dijkstra_distances:
            current = self.settled[-1] if self.settled else "—"
            status = f"Dijkstra settled: {current}"
            distances = [
                f"{label}:{'∞' if self.dijkstra_distances.get(label) is None else self.dijkstra_distances[label]}"
                for label in self.labels
            ]
            detail_rows = [
                "Distances: " + "   ".join(distances[:6]),
                "            " + "   ".join(distances[6:]),
            ]
        elif self.route_result:
            status = f"{self.route_result} · cost {self.route_cost}"
            detail_rows = ["Route: " + " → ".join(self.route)]
        else:
            status = f"Route cost: {self.route_cost}   ·   target: {self.target}"
            detail_rows = ["Route: " + " → ".join(self.route)]
        surface.blit(self.app.font(17).render(status, True, theme.ACCENT), (44, 715))
        for index, detail in enumerate(detail_rows):
            surface.blit(
                self.app.font(13).render(detail, True, theme.TEXT),
                (44, 746 + index * 22),
            )
        optimum_y = 798 if len(detail_rows) > 1 else 778
        optimum = self.optimal_distances[self.target]
        optimal_path = " → ".join(self.optimal_paths[self.target])
        surface.blit(
            self.app.font(13).render(
                f"Dijkstra optimum: {optimum} · {optimal_path}", True, theme.MUTED
            ),
            (44, optimum_y),
        )
        if self.mode == "prim":
            surface.blit(
                self.app.font(13).render(
                    f"MST total: {self.prim['total']}", True, theme.MUTED
                ),
                (44, optimum_y + 30),
            )

