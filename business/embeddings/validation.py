from __future__ import annotations

import math


def validate_embedding(vector: list[float], *, expected_dim: int, name: str) -> list[float]:
    if not isinstance(vector, list):
        raise ValueError(f"{name} debe ser una lista")
    if len(vector) != expected_dim:
        raise ValueError(f"{name} debe tener dimensión {expected_dim}, recibió {len(vector)}")
    normalized: list[float] = []
    for idx, value in enumerate(vector):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"{name}[{idx}] debe ser numérico")
        value_f = float(value)
        if not math.isfinite(value_f):
            raise ValueError(f"{name}[{idx}] debe ser finito")
        normalized.append(value_f)
    return normalized


def validate_embeddings(vectors: list[list[float]], *, expected_dim: int, name: str) -> list[list[float]]:
    if not isinstance(vectors, list):
        raise ValueError(f"{name} debe ser una lista de vectores")
    return [validate_embedding(v, expected_dim=expected_dim, name=f"{name}[{i}]") for i, v in enumerate(vectors)]
