"""Coin flip logic, kept separate from Telegram so it can be tested and reused."""

import random

EDGE_CHANCE = 0.01  # 1 in 100


def flip():
    """Return 'edge' (rarely), otherwise 'yes' or 'no' with equal chance."""
    if random.random() < EDGE_CHANCE:
        return "edge"
    return random.choice(("yes", "no"))


if __name__ == "__main__":
    counts = {"yes": 0, "no": 0, "edge": 0}
    for _ in range(10000):
        counts[flip()] += 1
    print(counts)