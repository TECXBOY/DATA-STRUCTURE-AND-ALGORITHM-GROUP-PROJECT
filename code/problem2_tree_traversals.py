"""
Problem 2 - Tree traversals on the 31-node complete binary tree from the brief.

Node k has children 2k and 2k+1 (the figure numbers the nodes level by level),
so the tree is built straight from that rule and then checked against the picture:
1 -> (2,3), 2 -> (4,5), ... , 15 -> (30,31).
"""
from collections import deque


class Node:
    def __init__(self, value):
        self.value = value
        self.left = None
        self.right = None


def build_tree(last=31):
    nodes = {v: Node(v) for v in range(1, last + 1)}
    for v, node in nodes.items():
        if 2 * v <= last:
            node.left = nodes[2 * v]
        if 2 * v + 1 <= last:
            node.right = nodes[2 * v + 1]
    return nodes[1]


# ---- the four required traversals -----------------------------------------
def preorder(node, out):                   # Root, Left, Right
    if node:
        out.append(node.value)
        preorder(node.left, out)
        preorder(node.right, out)
    return out


def inorder(node, out):                    # Left, Root, Right
    if node:
        inorder(node.left, out)
        out.append(node.value)
        inorder(node.right, out)
    return out


def postorder(node, out):                  # Left, Right, Root
    if node:
        postorder(node.left, out)
        postorder(node.right, out)
        out.append(node.value)
    return out


def level_order(root):                     # breadth first, one level at a time
    out, queue = [], deque([root])
    while queue:
        node = queue.popleft()
        out.append(node.value)
        if node.left:
            queue.append(node.left)
        if node.right:
            queue.append(node.right)
    return out


# ---- extra: the same pre-order without recursion, using an explicit stack ---
def preorder_iterative(root):
    out, stack = [], [root]
    while stack:
        node = stack.pop()
        out.append(node.value)
        if node.right:                     # right goes in first so left comes out first
            stack.append(node.right)
        if node.left:
            stack.append(node.left)
    return out


def height(node):
    return 0 if node is None else 1 + max(height(node.left), height(node.right))


if __name__ == "__main__":
    root = build_tree()
    print(f"Tree built: 31 nodes, height {height(root)} levels\n")

    pre = preorder(root, [])
    ino = inorder(root, [])
    post = postorder(root, [])
    lvl = level_order(root)

    print("Pre-order   (Root-Left-Right):", *pre)
    print("In-order    (Left-Root-Right):", *ino)
    print("Post-order  (Left-Right-Root):", *post)
    print("Level-order (top to bottom)  :", *lvl)

    print("\nCheck: iterative pre-order matches recursive ->", preorder_iterative(root) == pre)
    print("Check: every traversal visits all 31 nodes   ->",
          all(sorted(t) == list(range(1, 32)) for t in (pre, ino, post, lvl)))
