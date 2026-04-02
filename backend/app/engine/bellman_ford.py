import math
from typing import Dict, List, Optional, Tuple
from app.engine.graph_builder import SwapGraph, Edge


def bellman_ford(
    graph: SwapGraph,
    source: str,
    target: str,
    max_hops: int = 4,
) -> Optional[Tuple[List[Edge], float, bool]]:
    """
    Bellman-Ford on the SwapGraph.
    Handles arbitrary weights; also detects negative cycles (arbitrage loops).
    Returns (path, weight, has_negative_cycle).
    """
    INF = float("inf")
    tokens = graph.tokens

    # dist[token] = (accumulated_weight, path)
    dist: Dict[str, float] = {t: INF for t in tokens}
    prev: Dict[str, Optional[Edge]] = {t: None for t in tokens}
    dist[source] = 0.0

    has_negative_cycle = False

    # Relax edges (|V| - 1) times
    for iteration in range(len(tokens) - 1):
        updated = False
        for edge in graph.edges:
            u = edge.from_token
            v = edge.to_token
            w = edge.weight
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                prev[v] = edge
                updated = True
        if not updated:
            break

    # Check for negative cycles (|V|-th relaxation)
    for edge in graph.edges:
        u = edge.from_token
        v = edge.to_token
        if dist[u] + edge.weight < dist[v]:
            has_negative_cycle = True
            break

    if dist.get(target, INF) == INF:
        return None

    # Reconstruct path
    path: List[Edge] = []
    current = target
    visited_in_path = set()
    while prev.get(current) is not None:
        if current in visited_in_path:
            break  # cycle guard
        visited_in_path.add(current)
        edge = prev[current]
        path.append(edge)
        current = edge.from_token

    path.reverse()

    if len(path) > max_hops:
        path = path[:max_hops]  # enforce hop limit

    return path, dist.get(target, INF), has_negative_cycle
