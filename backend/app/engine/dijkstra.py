import heapq
import math
from typing import Dict, List, Optional, Tuple
from app.engine.graph_builder import SwapGraph, Edge


def dijkstra(
    graph: SwapGraph,
    source: str,
    target: str,
    max_hops: int = 3,
) -> Optional[Tuple[List[Edge], float]]:
    """
    Dijkstra's algorithm on the SwapGraph.
    State: (accumulated_weight, token, path_edges, hop_count)
    Returns the path with minimum weight (= maximum effective output).
    """
    if source not in graph.adjacency:
        return None

    # Priority queue: (weight, token, path)
    heap: List[Tuple[float, str, List[Edge]]] = [(0.0, source, [])]
    visited: Dict[str, float] = {}

    while heap:
        weight, token, path = heapq.heappop(heap)

        if len(path) > max_hops:
            continue

        if token in visited and visited[token] <= weight:
            continue
        visited[token] = weight

        if token == target:
            return path, weight

        for edge in graph.adjacency.get(token, []):
            if edge.to_token in visited:
                continue
            new_weight = weight + edge.weight
            if not math.isinf(new_weight):
                heapq.heappush(heap, (new_weight, edge.to_token, path + [edge]))

    return None
