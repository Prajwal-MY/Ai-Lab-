import math


def leaves(node):
    if isinstance(node, int):
        return [node]
    return [x for child in node for x in leaves(child)]


def alphabeta(node, alpha, beta, is_max, name):
    if isinstance(node, int):                      # leaf node
        return node

    value = -math.inf if is_max else math.inf

    for i, child in enumerate(node):
        score = alphabeta(child, alpha, beta, not is_max, f"{name}.{i + 1}")

        if is_max:
            value = max(value, score)
            alpha = max(alpha, value)
        else:
            value = min(value, score)
            beta = min(beta, value)

        if alpha >= beta:                          # cut-off
            for j in range(i + 1, len(node)):
                kind = "leaf" if isinstance(node[j], int) else "subtree with leaves"
                values = ", ".join(map(str, leaves(node[j])))
                print(f"Pruned {kind} {values} (child {j + 1} of "
                      f"{'MAX' if is_max else 'MIN'} node {name}) "
                      f"because alpha={alpha} >= beta={beta}")
            break

    if name.count(".") == 1:                       # children of the root
        print(f"{'MAX' if is_max else 'MIN'} node {name} has value {value}")
    return value


if __name__ == "__main__":
    # Depth 3: MAX -> MIN -> MAX -> leaves
    game_tree = [
        [[3, 5], [6, 9]],
        [[1, 2], [0, -1]],
    ]

    print("Input tree:", game_tree)
    result = alphabeta(game_tree, -math.inf, math.inf, True, "R")
    print("\nFinal value of MAX node:", result)
