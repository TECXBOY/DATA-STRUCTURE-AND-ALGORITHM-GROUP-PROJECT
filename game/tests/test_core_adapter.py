import unittest

from game import core_adapter


class CoreAdapterTests(unittest.TestCase):
    def test_hanoi_move_counts(self):
        for disks in range(3, 7):
            with self.subTest(disks=disks):
                moves = core_adapter.hanoi_moves(disks)
                self.assertEqual(len(moves), 2**disks - 1)
                self.assertEqual(moves[0]["number"], 1)
                self.assertEqual(moves[-1]["target"], "C")

    def test_tree_traversals_match_assignment(self):
        expected = {
            "pre": [1,2,4,8,16,17,9,18,19,5,10,20,21,11,22,23,3,6,12,24,25,13,26,27,7,14,28,29,15,30,31],
            "in": [16,8,17,4,18,9,19,2,20,10,21,5,22,11,23,1,24,12,25,6,26,13,27,3,28,14,29,7,30,15,31],
            "post": [16,17,8,18,19,9,4,20,21,10,22,23,11,5,2,24,25,12,26,27,13,6,28,29,14,30,31,15,7,3,1],
            "level": list(range(1, 32)),
        }
        self.assertEqual(core_adapter.tree_traversals(), expected)

    def test_huffman_totals_and_lengths(self):
        result = core_adapter.huffman_data()
        self.assertEqual(result["encoded_bits"], 96)
        self.assertEqual(result["fixed_bits"], 138)
        self.assertEqual(sorted(map(len, result["codes"].values())), [1, 2, 3, 4, 4])
        active = {f"leaf:{symbol}" for symbol in result["frequencies"]}
        for merge in result["merges"]:
            self.assertIn(merge["left_key"], active)
            self.assertIn(merge["right_key"], active)
            active.remove(merge["left_key"])
            active.remove(merge["right_key"])
            active.add(merge["key"])
        self.assertEqual(len(active), 1)

    def test_graph_distances_and_figure_one_path(self):
        first = core_adapter.graph_data(1)
        second = core_adapter.graph_data(2)
        self.assertEqual(len(first["edges"]), 19)
        self.assertEqual(len(second["edges"]), 19)
        self.assertEqual(
            {key: first["distances"][key] for key in "BCDEFGHIJKL"},
            dict(zip("BCDEFGHIJKL", [12, 14, 4, 17, 8, 7, 13, 16, 19, 10, 20])),
        )
        self.assertEqual(first["paths"]["L"], ["A", "D", "H", "E", "J", "L"])
        self.assertEqual(
            {key: second["distances"][key] for key in "BCDEFGHIJ"},
            dict(zip("BCDEFGHIJ", [2, 5, 7, 11, 23, 11, 18, 9, 10])),
        )
        for figure, data in ((1, first), (2, second)):
            distances = {"A": 0}
            for step in core_adapter.dijkstra_steps(figure):
                for relaxation in step["relaxations"]:
                    vertex = relaxation["edge"].split("->")[1]
                    distances[vertex] = relaxation["distance"]
            self.assertEqual(distances, {
                vertex: value for vertex, value in data["distances"].items()
                if value is not None
            })
            tree = core_adapter.prim_result(figure)
            self.assertEqual(len(tree["edges"]), len(data["labels"]) - 1)
            self.assertEqual(sum(edge[2] for edge in tree["edges"]), tree["total"])

    def test_invalid_figure_is_rejected(self):
        with self.assertRaises(ValueError):
            core_adapter.graph_data(3)

    def test_official_output_uses_original_script_results(self):
        lines = core_adapter.official_output_lines(3)
        self.assertIn("Move   7: disk 1 from A to C      [A:[]   B:[]   C:[3, 2, 1]]", lines)
        self.assertIn("Huffman encoded     : 96 bits", lines)
        self.assertIn("Lowest-cost path A to L: A -> D -> H -> E -> J -> L", lines)
        self.assertIn("Total cost: 4 + 9 + 4 + 2 + 1 = 20", lines)


if __name__ == "__main__":
    unittest.main()
