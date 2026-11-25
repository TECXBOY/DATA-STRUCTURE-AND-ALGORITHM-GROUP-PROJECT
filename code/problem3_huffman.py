"""
Problem 3 - Huffman coding for a:2  b:4  c:8  d:16  e:16

A min-heap always hands back the two lightest subtrees. A running counter
breaks ties by age (older first), which keeps the output the same every run.
Convention: the first subtree taken out becomes the 0-branch, the second the 1-branch.
"""
import heapq
from itertools import count


class HNode:
    def __init__(self, freq, symbol=None, left=None, right=None):
        self.freq, self.symbol, self.left, self.right = freq, symbol, left, right


def build_huffman(freqs, verbose=True):
    tie = count()
    heap = [(f, next(tie), HNode(f, s)) for s, f in freqs.items()]
    heapq.heapify(heap)
    step = 0
    while len(heap) > 1:
        f1, _, n1 = heapq.heappop(heap)
        f2, _, n2 = heapq.heappop(heap)
        parent = HNode(f1 + f2, None, n1, n2)
        heapq.heappush(heap, (parent.freq, next(tie), parent))
        step += 1
        if verbose:
            name = lambda n: n.symbol if n.symbol else f"[{n.freq}]"
            print(f"Step {step}: merge {name(n1)}({n1.freq}) + {name(n2)}({n2.freq})"
                  f" -> node of weight {parent.freq}")
    return heap[0][2]


def assign_codes(node, prefix="", table=None):
    if table is None:
        table = {}
    if node.symbol is not None:
        table[node.symbol] = prefix or "0"
    else:
        assign_codes(node.left, prefix + "0", table)
        assign_codes(node.right, prefix + "1", table)
    return table


def encode(text, table):
    return "".join(table[ch] for ch in text)


def decode(bits, root):
    out, node = [], root
    for b in bits:
        node = node.left if b == "0" else node.right
        if node.symbol is not None:
            out.append(node.symbol)
            node = root
    return "".join(out)


if __name__ == "__main__":
    freqs = {"a": 2, "b": 4, "c": 8, "d": 16, "e": 16}
    print("Frequencies:", freqs, "\n")

    root = build_huffman(freqs)
    codes = assign_codes(root)

    print("\nSymbol  Freq  Code    Length  Freq x Length")
    total = 0
    for s in sorted(freqs):
        bits = freqs[s] * len(codes[s])
        total += bits
        print(f"  {s}     {freqs[s]:>3}   {codes[s]:<6}  {len(codes[s]):>3}      {bits:>4}")
    n_symbols = sum(freqs.values())
    print(f"\nFile size           : {n_symbols} symbols")
    print(f"Huffman encoded     : {total} bits")
    print(f"Fixed 3-bit encoded : {n_symbols * 3} bits")
    print(f"Saving              : {n_symbols * 3 - total} bits "
          f"({(n_symbols * 3 - total) / (n_symbols * 3) * 100:.1f}%)")
    print(f"Average code length : {total / n_symbols:.4f} bits/symbol")

    # round-trip test on a real 46-symbol file that has exactly those frequencies
    message = "".join(s * f for s, f in freqs.items())
    bits = encode(message, codes)
    print(f"\nRound trip: encoded string is {len(bits)} bits long, "
          f"decodes back correctly -> {decode(bits, root) == message}")
