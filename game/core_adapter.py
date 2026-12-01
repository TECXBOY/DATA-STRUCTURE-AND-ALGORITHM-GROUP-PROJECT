"""Plain-data access to the submitted algorithms; this module does not import Pygame."""

from __future__ import annotations

import contextlib
import io
import re
import sys
from pathlib import Path
from typing import Any


GAME_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(GAME_DIR / "code"))

import problem1_hanoi
import problem2_tree_traversals
import problem3_huffman
import problem4_graphs


def _run_hanoi(disks: int) -> dict[str, Any]:
    pegs = {name: problem1_hanoi.Stack() for name in "ABC"}
    for disk in range(disks, 0, -1):
        pegs["A"].push(disk)
    start_state = problem1_hanoi.show_state(pegs)
    moves: list[tuple[int, int, str, str]] = []
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        problem1_hanoi.hanoi(disks, "A", "C", "B", pegs, moves)
    return {
        "moves": [
            {"number": number, "disk": disk, "source": source, "target": target}
            for number, disk, source, target in moves
        ],
        "start_state": start_state,
        "move_lines": output.getvalue().splitlines(),
        "solved": pegs["C"].as_list() == list(range(disks, 0, -1)),
    }


def hanoi_moves(disks: int) -> list[dict[str, Any]]:
    return _run_hanoi(disks)["moves"]


def tree_traversals() -> dict[str, list[int]]:
    root = problem2_tree_traversals.build_tree()
    return {
        "pre": problem2_tree_traversals.preorder(root, []),
        "in": problem2_tree_traversals.inorder(root, []),
        "post": problem2_tree_traversals.postorder(root, []),
        "level": problem2_tree_traversals.level_order(root),
    }


def huffman_data() -> dict[str, Any]:
    frequencies = {"a": 2, "b": 4, "c": 8, "d": 16, "e": 16}
    root = problem3_huffman.build_huffman(frequencies, verbose=False)
    codes = problem3_huffman.assign_codes(root)
    merges: list[dict[str, Any]] = []

    def collect_merges(node: Any) -> str:
        if node.symbol is not None:
            return f"leaf:{node.symbol}"
        left_key = collect_merges(node.left)
        right_key = collect_merges(node.right)
        key = f"node:{len(merges) + 1}"
        merges.append({
            "key": key,
            "left_key": left_key,
            "right_key": right_key,
            "left": node.left.symbol if node.left.symbol is not None else f"[{node.left.freq}]",
            "left_weight": node.left.freq,
            "right": node.right.symbol if node.right.symbol is not None else f"[{node.right.freq}]",
            "right_weight": node.right.freq,
            "weight": node.freq,
        })
        return key

    collect_merges(root)
    encoded_bits = sum(frequencies[symbol] * len(code) for symbol, code in codes.items())
    symbol_count = sum(frequencies.values())
    return {
        "frequencies": frequencies,
        "codes": codes,
        "merges": merges,
        "encoded_bits": encoded_bits,
        "fixed_bits": symbol_count * 3,
        "saving_bits": symbol_count * 3 - encoded_bits,
    }


def graph_data(figure: int) -> dict[str, Any]:
    if figure == 1:
        labels, edges = problem4_graphs.FIG1_LABELS, problem4_graphs.FIG1_EDGES
    elif figure == 2:
        labels, edges = problem4_graphs.FIG2_LABELS, problem4_graphs.FIG2_EDGES
    else:
        raise ValueError("figure must be 1 or 2")
    matrix = problem4_graphs.matrix_from_edges(labels, edges)
    distances, previous = problem4_graphs.dijkstra(labels, matrix, "A")
    distance_map = {
        label: (None if distance == problem4_graphs.INF else distance)
        for label, distance in zip(labels, distances)
    }
    paths = {
        label: problem4_graphs.path_to(labels, previous, label)
        for label in labels
        if distance_map[label] is not None
    }
    return {
        "figure": figure,
        "labels": list(labels),
        "edges": [tuple(edge) for edge in edges],
        "matrix": [list(row) for row in matrix],
        "distances": distance_map,
        "paths": paths,
    }


def dijkstra_steps(figure: int) -> list[dict[str, Any]]:
    data = graph_data(figure)
    matrix = data["matrix"]
    labels = data["labels"]
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        problem4_graphs.dijkstra(labels, matrix, "A", verbose=True)
    steps: list[dict[str, Any]] = []
    current: dict[str, Any] | None = None
    for line in output.getvalue().splitlines():
        stripped = line.strip()
        if stripped.startswith("Step "):
            if current is not None:
                steps.append(current)
            parts = stripped.replace(":", "").split()
            current = {
                "number": int(parts[1]),
                "vertex": parts[3],
                "distance": int(parts[5].rstrip(")")),
                "relaxations": [],
            }
        elif stripped.startswith("relax ") and current is not None:
            match = re.match(
                r"relax ([A-Z]->[A-Z]): \d+\+(\d+)=(\d+) < (inf|\d+)",
                stripped,
            )
            if match is None:
                raise ValueError(f"unrecognized Dijkstra trace line: {stripped}")
            route, weight, distance, previous_distance = match.groups()
            current["relaxations"].append({
                "edge": route,
                "distance": int(distance),
                "weight": int(weight),
                "previous_distance": (
                    None if previous_distance == "inf" else int(previous_distance)
                ),
            })
    if current is not None:
        steps.append(current)
    return steps


def prim_result(figure: int) -> dict[str, Any]:
    data = graph_data(figure)
    edges, total = problem4_graphs.prim(data["labels"], data["matrix"], "A")
    return {"edges": [tuple(edge) for edge in edges], "total": total}


def official_cases() -> dict[str, Any]:
    return {
        "hanoi": hanoi_moves(3),
        "traversals": tree_traversals(),
        "huffman": huffman_data(),
        "graphs": {figure: graph_data(figure) for figure in (1, 2)},
    }


def official_output_lines(disks: int = 3) -> list[str]:
    hanoi = _run_hanoi(disks)
    hanoi_lines = [
        f"Tower of Hanoi with {disks} disk(s): A (source) -> C (target), B is the spare",
        "",
        f"Start{' ' * 29}[{hanoi['start_state']}]",
        *hanoi["move_lines"],
        "",
        f"Total moves  : {len(hanoi['moves'])}",
        f"Minimum 2^n-1: {2 ** disks - 1}",
        f"Solved correctly: {hanoi['solved']}",
    ]

    root = problem2_tree_traversals.build_tree()
    traversals = tree_traversals()
    tree_lines = [
        f"Tree built: 31 nodes, height {problem2_tree_traversals.height(root)} levels",
        "",
        "Pre-order   (Root-Left-Right): " + " ".join(map(str, traversals["pre"])),
        "In-order    (Left-Root-Right): " + " ".join(map(str, traversals["in"])),
        "Post-order  (Left-Right-Root): " + " ".join(map(str, traversals["post"])),
        "Level-order (top to bottom)  : " + " ".join(map(str, traversals["level"])),
        "",
        "Check: iterative pre-order matches recursive -> "
        + str(problem2_tree_traversals.preorder_iterative(root) == traversals["pre"]),
        "Check: every traversal visits all 31 nodes   -> "
        + str(all(sorted(order) == list(range(1, 32)) for order in traversals.values())),
    ]

    huffman = huffman_data()
    frequencies = huffman["frequencies"]
    merge_output = io.StringIO()
    with contextlib.redirect_stdout(merge_output):
        problem3_huffman.build_huffman(frequencies, verbose=True)
    symbol_count = sum(frequencies.values())
    code_lines = [
        "Symbol  Freq  Code    Length  Freq x Length",
        *[
            f"  {symbol}     {frequencies[symbol]:>3}   {huffman['codes'][symbol]:<6}  "
            f"{len(huffman['codes'][symbol]):>3}      "
            f"{frequencies[symbol] * len(huffman['codes'][symbol]):>4}"
            for symbol in sorted(frequencies)
        ],
    ]
    huffman_lines = [
        f"Frequencies: {frequencies}",
        "",
        *merge_output.getvalue().splitlines(),
        "",
        *code_lines,
        "",
        f"File size           : {symbol_count} symbols",
        f"Huffman encoded     : {huffman['encoded_bits']} bits",
        f"Fixed 3-bit encoded : {huffman['fixed_bits']} bits",
        f"Saving              : {huffman['saving_bits']} bits "
        f"({huffman['saving_bits'] / huffman['fixed_bits'] * 100:.1f}%)",
        f"Average code length : {huffman['encoded_bits'] / symbol_count:.4f} bits/symbol",
        "",
    ]

    graph_lines = []
    for figure in (1, 2):
        title = f"FIGURE {figure}"
        data = graph_data(figure)
        edges = problem4_graphs.FIG1_EDGES if figure == 1 else problem4_graphs.FIG2_EDGES
        graph_output = io.StringIO()
        with contextlib.redirect_stdout(graph_output):
            problem4_graphs.report(
                title,
                data["labels"],
                edges,
                target="L" if figure == 1 else None,
            )
        graph_lines.extend(graph_output.getvalue().splitlines())
    return hanoi_lines + [""] + tree_lines + [""] + huffman_lines + graph_lines
