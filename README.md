# SwapLens — DEX Aggregator 🌊

SwapLens is a high-performance, real-time Decentralized Exchange (DEX) Aggregator that simulates live token swaps. It provides a state-of-the-art glassmorphic UI integrated with a powerful pathfinding algorithms (Dijkstra and Bellman-Ford) to find optimal trade routes and detect arbitrage opportunities across multiple decentralized exchanges.

## Architecture

* **Frontend:** React + Vite, styled seamlessly with Tailwind V4 for ultra-modern dynamic styling, alongside Recharts for 24h Volatility Visualization.
* **Backend:** FastAPI execution engine running under asynchronous Python. Utilizes SQLAlchemy 2.0 with the `greenlet` engine configuration.
* **Database:** MySQL 8.0, exploiting table partitioning to rapidly ingest and evaluate hundreds of rate snapshots per minute securely.
* **Core Pathfinding:** Automatically processes token pair rates on ingestion, constructs a live Edge Graph, and identifies optimal swapping executions through a multi-hop weighted analysis while highlighting potential loss constraints.

## Features
- ⚡ **Live Edge Graph Execution**: Calculates optimal trade routes using Dijkstra's shortest path computation.
- ⚡ **Arbitrage Detection**: Detects and identifies negative-cost loops in cryptocurrency markets via Bellman-Ford.
- ⚡ **Asynchronous Data Ingestion**: Background jobs routinely scrape, clean, and store exchange rates.
- ⚡ **Search History Memory**: Automatically caches prior historical execution routes with localized user isolation.

For setup and installation rules, please see [setup.md](setup.md).
