import math
import numpy as np
SR = 44100


def whoosh(dur=0.9):
    n = int(dur * SR)
    x = np.random.default_rng(5).normal(0, 1, n)
    y = np.zeros(n); acc = 0.0
    for i in range(n):
        a = 0.02 + 0.25 * math.sin(math.pi * i / n)
        acc += a * (x[i] - acc); y[i] = acc
    env = np.sin(np.pi * np.linspace(0, 1, n)) ** 2
    y = y * env
    return y / (np.max(np.abs(y)) + 1e-9)
