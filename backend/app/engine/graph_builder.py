import math
from dataclasses import dataclass, field
from typing import List, Dict, Tuple
from app.models.rate_snapshot import RateSnapshot


@dataclass
class Edge:
    """A directed edge in the token swap graph."""
    from_token: str
    to_token: str
    exchange_name: str
    exchange_id: int
    rate: float           # Raw exchange rate
    gas_fee: float        # USD cost
    commission: float     # Decimal fraction
    slippage: float       # Decimal fraction
    snapshot_id: int

    @property
    def weight(self) -> float:
        """
        Negative log of effective rate.
        Minimising this weight == maximising effective output.
        Adding edges: w1 + w2 = -log(r1 * r2 * (1-f1) * (1-f2))
        """
        effective = self.rate * (1.0 - self.commission - self.slippage)
        if effective <= 0:
            return float("inf")
        return -math.log(effective)

    @property
    def fee_pct(self) -> float:
        return self.commission + self.slippage


@dataclass
class SwapGraph:
    """Weighted directed graph of token exchange paths."""
    edges: List[Edge] = field(default_factory=list)
    # adjacency: token -> list of outgoing edges
    adjacency: Dict[str, List[Edge]] = field(default_factory=dict)
    tokens: List[str] = field(default_factory=list)

    def add_edge(self, edge: Edge) -> None:
        self.edges.append(edge)
        if edge.from_token not in self.adjacency:
            self.adjacency[edge.from_token] = []
        self.adjacency[edge.from_token].append(edge)
        if edge.from_token not in self.tokens:
            self.tokens.append(edge.from_token)
        if edge.to_token not in self.tokens:
            self.tokens.append(edge.to_token)


def build_graph(snapshots: List[RateSnapshot], exchange_name_map: Dict[int, str]) -> SwapGraph:
    """
    Build a SwapGraph from a list of fresh rate snapshots.
    Each snapshot becomes a directed edge; the reverse direction is also inferred.
    """
    graph = SwapGraph()

    for snap in snapshots:
        if snap.is_stale or float(snap.rate) <= 0:
            continue

        base = snap.token_pair.base_token
        quote = snap.token_pair.quote_token
        exch_name = exchange_name_map.get(snap.exchange_id, f"exchange_{snap.exchange_id}")

        # Forward edge: base → quote
        graph.add_edge(Edge(
            from_token=base,
            to_token=quote,
            exchange_name=exch_name,
            exchange_id=snap.exchange_id,
            rate=float(snap.rate),
            gas_fee=float(snap.gas_fee),
            commission=float(snap.commission),
            slippage=float(snap.slippage),
            snapshot_id=snap.id,
        ))

        # Reverse edge: quote → base (inverse rate)
        inv_rate = 1.0 / float(snap.rate) if float(snap.rate) > 0 else 0
        if inv_rate > 0:
            graph.add_edge(Edge(
                from_token=quote,
                to_token=base,
                exchange_name=exch_name,
                exchange_id=snap.exchange_id,
                rate=inv_rate,
                gas_fee=float(snap.gas_fee),
                commission=float(snap.commission),
                slippage=float(snap.slippage),
                snapshot_id=snap.id,
            ))

    return graph
