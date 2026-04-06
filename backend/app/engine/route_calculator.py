import math
import networkx as nx
from typing import List, Dict, Any, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.rate_snapshot_repo import rate_snapshot_repo
from app.models.rate_snapshot import RateSnapshot
from app.models.token_pair import TokenPair
from app.models.exchange import Exchange

class RouteCalculator:
    def __init__(self):
        pass

    async def get_best_routes(self, db: AsyncSession, from_token: str, to_token: str, amount: float) -> Dict[str, Any]:
        """
        Uses active rate snapshots to build a directed graph and calculates
        optimal paths using Dijkstra's and Bellman-Ford algorithms.
        """
        snapshots = await rate_snapshot_repo.get_latest_rates(db)
        
        # Load relationships (in a real app, we'd eager load these in the repo query)
        # For simplicity in this demo structure, we assume we have enough data to build the graph:
        from sqlalchemy.future import select
        from sqlalchemy.orm import selectinload
        
        # Optimized query with eager loading
        result = await db.execute(
            select(RateSnapshot)
            .options(selectinload(RateSnapshot.pair), selectinload(RateSnapshot.exchange))
            .filter(RateSnapshot.is_stale == False)
        )
        full_snapshots = result.scalars().all()

        G = nx.MultiDiGraph()
        
        for snap in full_snapshots:
            base = snap.pair.base_token
            quote = snap.pair.quote_token
            exchange = snap.exchange.name
            
            # Rate metrics
            rate = float(snap.rate)
            gas = float(snap.gas_fee)
            comm = float(snap.commission)
            slip = float(snap.slippage)
            
            # Simple conversion model:
            # We want to maximize the output. Graph algorithms typically minimize cost.
            # So, weight = -log(effective_rate) or similar.
            # effective_rate = rate * (1 - comm) * (1 - slip)
            if rate <= 0:
                continue
                
            effective_rate = rate * (1 - comm / 100) * (1 - slip / 100)
            
            if effective_rate <= 0:
                continue
                
            # Log transform to use shortest path algorithms for maximum product paths
            # Add small epsilon to avoid math domain errors
            weight = -math.log(effective_rate + 1e-10)
            
            # Directed edge from base -> quote
            G.add_edge(base, quote, 
                       key=f"{exchange}_{snap.id}_forward",
                       exchange=exchange,
                       rate=effective_rate,
                       raw_rate=rate,
                       gas_fee=gas,
                       weight=weight,
                       snapshot_id=snap.id,
                       direction='forward')
                       
            # Also add inverse route (quote -> base)
            inv_rate = 1.0 / effective_rate
            inv_weight = -math.log(inv_rate + 1e-10)
            
            G.add_edge(quote, base, 
                       key=f"{exchange}_{snap.id}_inverse",
                       exchange=exchange,
                       rate=inv_rate,
                       raw_rate=1.0/rate,
                       gas_fee=gas,
                       weight=inv_weight,
                       snapshot_id=snap.id,
                       direction='inverse')

        if from_token not in G or to_token not in G:
            return {"routes": [], "error": "Tokens not found in liquidity graph"}

        routes = []
        
        # 1. Dijkstra (Simple shortest path in log space)
        try:
            path = nx.shortest_path(G, source=from_token, target=to_token, weight='weight', method='dijkstra')
            route_info = self._calculate_path_yield(G, path, amount)
            route_info['algorithm'] = 'Dijkstra'
            routes.append(route_info)
        except (nx.NetworkXNoPath, ValueError, nx.NetworkXError):
            pass

        # 2. Bellman-Ford (can handle negative weights, good for arbitrage detection)
        try:
            path_bf = nx.shortest_path(G, source=from_token, target=to_token, weight='weight', method='bellman-ford')
            if path_bf and path_bf != routes[0].get('path_tokens', []) if routes else True:
                route_info = self._calculate_path_yield(G, path_bf, amount)
                route_info['algorithm'] = 'Bellman-Ford'
                routes.append(route_info)
        except (nx.NetworkXNoPath, nx.NetworkXUnbounded): # Unbounded means arbitrage cycle exists
            pass
            
        # 3. Exhaustive Multi-Hop (Guarantees route discovery avoiding negative cycles)
        try:
            simple_paths = list(nx.all_simple_paths(G, source=from_token, target=to_token, cutoff=3))
            for p in simple_paths: 
                if p not in [r.get('path_tokens', []) for r in routes]:
                    r_info = self._calculate_path_yield(G, p, amount)
                    r_info['algorithm'] = 'Multi-Hop Routing'
                    routes.append(r_info)
        except Exception:
            pass

        # Sort routes by final output amount (descending)
        routes.sort(key=lambda x: x['output_amount'], reverse=True)
        
        # Remove duplicates based on exact edge path
        unique_routes = []
        seen_paths = set()
        for r in routes:
            path_sig = tuple([hop['exchange'] for hop in r['hops']])
            if path_sig not in seen_paths:
                seen_paths.add(path_sig)
                unique_routes.append(r)

        if not unique_routes:
            return {"routes": [], "error": "No route found"}
            
        # Calculate Percentage Savings
        best_output = unique_routes[0]['output_amount']
        worst_output = unique_routes[-1]['output_amount']
        avg_output = sum(r['output_amount'] for r in unique_routes) / len(unique_routes)
        
        for r in unique_routes:
            r['savings_vs_worst_pct'] = ((r['output_amount'] - worst_output) / worst_output * 100) if worst_output > 0 else 0
            r['savings_vs_avg_pct'] = ((r['output_amount'] - avg_output) / avg_output * 100) if avg_output > 0 else 0

        return {
            "query": {"from": from_token, "to": to_token, "amount": amount},
            "routes": unique_routes
        }

    def _calculate_path_yield(self, G: nx.MultiDiGraph, path: List[str], initial_amount: float) -> dict:
        current_amount = initial_amount
        total_gas = 0.0
        hops = []
        
        for i in range(len(path) - 1):
            u = path[i]
            v = path[i+1]
            
            # Get the best edge between u and v
            edge_data = min(G[u][v].values(), key=lambda d: d['weight'])
            
            current_amount = current_amount * edge_data['rate']
            total_gas += edge_data['gas_fee']
            
            hops.append({
                "from_token": u,
                "to_token": v,
                "exchange": edge_data['exchange'],
                "effective_rate": edge_data['rate'],
                "raw_rate": edge_data['raw_rate'],
                "gas_fee": edge_data['gas_fee'],
                "direction": edge_data['direction']
            })
            
        # Net output deducts absolute gas cost (assuming gas is in quote currency for simplicity in this model)
        net_output = current_amount - total_gas
        
        return {
            "path_tokens": path,
            "hops": hops,
            "gross_output": current_amount,
            "total_gas_fee": total_gas,
            "output_amount": net_output
        }

route_calculator = RouteCalculator()
