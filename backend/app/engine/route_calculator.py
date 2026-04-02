import math
from dataclasses import dataclass, field
from typing import List, Optional, Dict
from app.engine.graph_builder import SwapGraph, Edge, build_graph
from app.engine.dijkstra import dijkstra
from app.engine.bellman_ford import bellman_ford


@dataclass
class HopDetail:
    from_token: str
    to_token: str
    exchange_name: str
    rate: float
    gas_fee_usd: float
    commission_pct: float
    slippage_pct: float
    output_amount: float


@dataclass
class RouteResult:
    algorithm: str                    # "dijkstra" | "bellman_ford"
    hops: List[HopDetail]
    input_token: str
    output_token: str
    input_amount: float
    output_amount: float
    total_gas_usd: float
    total_commission_pct: float
    total_slippage_pct: float
    total_fee_usd: float
    effective_rate: float             # output / input
    rank: int = 0
    savings_vs_worst_pct: float = 0.0
    savings_vs_average_pct: float = 0.0
    path_str: str = ""
    has_arbitrage_cycle: bool = False

    def to_dict(self) -> dict:
        return {
            "algorithm": self.algorithm,
            "path": self.path_str,
            "rank": self.rank,
            "input_token": self.input_token,
            "output_token": self.output_token,
            "input_amount": self.input_amount,
            "output_amount": round(self.output_amount, 8),
            "effective_rate": round(self.effective_rate, 8),
            "total_gas_usd": round(self.total_gas_usd, 4),
            "total_commission_pct": round(self.total_commission_pct * 100, 4),
            "total_slippage_pct": round(self.total_slippage_pct * 100, 4),
            "total_fee_usd": round(self.total_fee_usd, 4),
            "savings_vs_worst_pct": round(self.savings_vs_worst_pct, 2),
            "savings_vs_average_pct": round(self.savings_vs_average_pct, 2),
            "has_arbitrage_cycle": self.has_arbitrage_cycle,
            "hops": [
                {
                    "from": h.from_token,
                    "to": h.to_token,
                    "exchange": h.exchange_name,
                    "rate": round(h.rate, 8),
                    "gas_fee_usd": round(h.gas_fee_usd, 4),
                    "commission_pct": round(h.commission_pct * 100, 4),
                    "slippage_pct": round(h.slippage_pct * 100, 4),
                    "output_amount": round(h.output_amount, 8),
                }
                for h in self.hops
            ],
        }


def _compute_route(
    edges: List[Edge],
    input_amount: float,
    algorithm: str,
    has_cycle: bool = False,
) -> Optional[RouteResult]:
    if not edges:
        return None

    amount = input_amount
    hops = []
    total_gas = 0.0
    total_comm = 0.0
    total_slip = 0.0

    for edge in edges:
        out_amount = amount * edge.rate * (1 - edge.commission - edge.slippage)
        hops.append(HopDetail(
            from_token=edge.from_token,
            to_token=edge.to_token,
            exchange_name=edge.exchange_name,
            rate=edge.rate,
            gas_fee_usd=edge.gas_fee,
            commission_pct=edge.commission,
            slippage_pct=edge.slippage,
            output_amount=out_amount,
        ))
        total_gas += edge.gas_fee
        total_comm += edge.commission
        total_slip += edge.slippage
        amount = out_amount

    path_str = " → ".join([edges[0].from_token] + [e.to_token for e in edges])
    effective_rate = amount / input_amount if input_amount > 0 else 0

    return RouteResult(
        algorithm=algorithm,
        hops=hops,
        input_token=edges[0].from_token,
        output_token=edges[-1].to_token,
        input_amount=input_amount,
        output_amount=amount,
        total_gas_usd=total_gas,
        total_commission_pct=total_comm,
        total_slippage_pct=total_slip,
        total_fee_usd=total_gas + (input_amount * total_comm),
        effective_rate=effective_rate,
        path_str=path_str,
        has_arbitrage_cycle=has_cycle,
    )


def calculate_routes(
    graph: SwapGraph,
    source: str,
    target: str,
    input_amount: float,
    max_hops: int = 3,
) -> List[RouteResult]:
    """
    Run both Dijkstra and Bellman-Ford, collect all unique routes,
    rank them by output amount, and compute savings metrics.
    """
    routes: List[RouteResult] = []

    # --- Dijkstra: best single-source shortest path ---
    dijk = dijkstra(graph, source, target, max_hops)
    if dijk:
        edges, _ = dijk
        r = _compute_route(edges, input_amount, "dijkstra")
        if r:
            routes.append(r)

    # --- Bellman-Ford: finds multi-hop paths with negative weights ---
    bf = bellman_ford(graph, source, target, max_hops)
    if bf:
        edges, _, has_cycle = bf
        r = _compute_route(edges, input_amount, "bellman_ford", has_cycle)
        if r:
            routes.append(r)

    # --- Per-exchange direct routes (single hop only) ---
    for edge in graph.adjacency.get(source, []):
        if edge.to_token == target:
            r = _compute_route([edge], input_amount, f"direct_{edge.exchange_name}")
            if r:
                routes.append(r)

    # Deduplicate by path_str, keep best output per path
    seen: Dict[str, RouteResult] = {}
    for r in routes:
        key = r.path_str
        if key not in seen or r.output_amount > seen[key].output_amount:
            seen[key] = r

    unique_routes = sorted(seen.values(), key=lambda r: r.output_amount, reverse=True)

    if not unique_routes:
        return []

    best = unique_routes[0].output_amount
    worst = unique_routes[-1].output_amount
    avg = sum(r.output_amount for r in unique_routes) / len(unique_routes)

    for i, r in enumerate(unique_routes):
        r.rank = i + 1
        r.savings_vs_worst_pct = (
            ((r.output_amount - worst) / worst * 100) if worst > 0 else 0
        )
        r.savings_vs_average_pct = (
            ((r.output_amount - avg) / avg * 100) if avg > 0 else 0
        )

    return unique_routes
