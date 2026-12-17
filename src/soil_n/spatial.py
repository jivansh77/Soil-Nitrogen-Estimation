"""Moran's I on k-nearest neighbours (paper: k=8, 999 permutations)."""

from __future__ import annotations

import numpy as np
from scipy.spatial import cKDTree


def _row_standardised_knn_weights(coords: np.ndarray, k: int) -> np.ndarray:
    tree = cKDTree(coords)
    _, idx = tree.query(coords, k=k + 1)
    n = len(coords)
    W = np.zeros((n, n), dtype=float)
    for i, neighbours in enumerate(idx):
        for j in neighbours:
            if j != i:
                W[i, j] = 1.0
    row_sum = W.sum(axis=1, keepdims=True)
    row_sum[row_sum == 0] = 1.0
    return W / row_sum


def morans_i(
    coords: np.ndarray,
    values: np.ndarray,
    k: int = 8,
    permutations: int = 199,
    seed: int = 42,
) -> dict[str, float]:
    """Global Moran's I. Default permutations are lighter than the paper's 999 for the demo."""
    coords = np.asarray(coords, dtype=float)
    x = np.asarray(values, dtype=float)
    if coords.shape[0] != x.shape[0]:
        raise ValueError("coords and values must have the same length")

    W = _row_standardised_knn_weights(coords, k=k)
    n = len(x)
    x_c = x - x.mean()
    denom = float(np.dot(x_c, x_c))
    if denom == 0:
        return {"I": 0.0, "p": 1.0}

    observed = float((n / W.sum()) * (x_c @ W @ x_c) / denom)

    rng = np.random.default_rng(seed)
    count = 0
    for _ in range(permutations):
        perm = rng.permutation(x_c)
        I_perm = float((n / W.sum()) * (perm @ W @ perm) / denom)
        if abs(I_perm) >= abs(observed):
            count += 1
    p = (count + 1) / (permutations + 1)
    return {"I": observed, "p": float(p)}
