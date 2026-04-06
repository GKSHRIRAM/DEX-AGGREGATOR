import { useMemo } from 'react';

const NODE_RADIUS = 25;
const WIDTH = 600;
const HEIGHT = 400;

export default function LiquidityGraph({ rates, highlightedPath = [] }) {
  // 1. Extract distinct tokens from rates
  const tokens = useMemo(() => {
    const set = new Set();
    rates.forEach(r => {
      const [base, quote] = r.pair.split('/');
      set.add(base);
      set.add(quote);
    });
    return Array.from(set);
  }, [rates]);

  // 2. Position nodes in a circle
  const nodePositions = useMemo(() => {
    const pos = {};
    const radius = Math.min(WIDTH, HEIGHT) / 2 - 50;
    const centerX = WIDTH / 2;
    const centerY = HEIGHT / 2;
    
    tokens.forEach((t, i) => {
      const angle = (i / tokens.length) * 2 * Math.PI - Math.PI / 2;
      pos[t] = {
        x: centerX + radius * Math.cos(angle),
        y: centerY + radius * Math.sin(angle)
      };
    });
    return pos;
  }, [tokens]);

  // 3. Extract unique edges (pairs)
  const edges = useMemo(() => {
    const seen = new Set();
    const result = [];
    rates.forEach(r => {
      const [u, v] = r.pair.split('/');
      const key = [u, v].sort().join('-');
      if (!seen.has(key)) {
        seen.add(key);
        result.push({ u, v, rate: r.rate });
      }
    });
    return result;
  }, [rates]);

  // 4. Identify highlighted edges
  const isHighlighted = (u, v) => {
    for (let i = 0; i < highlightedPath.length - 1; i++) {
        if ((highlightedPath[i] === u && highlightedPath[i+1] === v) ||
            (highlightedPath[i] === v && highlightedPath[i+1] === u)) {
            return true;
        }
    }
    return false;
  };

  return (
    <div className="w-full bg-dark p-6 rounded-3xl border border-primary/20 shadow-[0_0_50px_rgba(69,162,158,0.1)] overflow-hidden">
      <div className="mb-4 flex justify-between items-center px-2">
        <h3 className="text-sm font-bold uppercase tracking-widest text-textMuted flex items-center gap-2">
          <div className="w-2 h-2 rounded-full bg-secondary"></div> Topological Liquidity Mesh
        </h3>
        <div className="flex gap-4 text-[10px] text-textMuted font-mono">
            <span className="flex items-center gap-1"><div className="w-2 h-0.5 bg-secondary"></div> Liquidity Pool</span>
            <span className="flex items-center gap-1"><div className="w-2 h-0.5 bg-primary shadow-[0_0_5px_#45a29e]"></div> Best Route</span>
        </div>
      </div>
      
      <svg viewBox={`0 0 ${WIDTH} ${HEIGHT}`} className="w-full h-auto">
        {/* Draw Background Edges (All Pools) */}
        {edges.map((e, i) => {
          const p1 = nodePositions[e.u];
          const p2 = nodePositions[e.v];
          if (!p1 || !p2) return null;
          
          return (
            <line 
              key={`bg-edge-${i}`}
              x1={p1.x} y1={p1.y} x2={p2.x} y2={p2.y} 
              stroke="#c5c6c710" 
              strokeWidth="1"
            />
          );
        })}

        {/* Draw Active Route Edges (Highlighted with Correct Direction) */}
        {highlightedPath.map((token, i) => {
          if (i === highlightedPath.length - 1) return null;
          const fromToken = token;
          const toToken = highlightedPath[i + 1];
          const p1 = nodePositions[fromToken];
          const p2 = nodePositions[toToken];
          if (!p1 || !p2) return null;

          return (
            <g key={`active-edge-${i}`}>
              <line 
                x1={p1.x} y1={p1.y} x2={p2.x} y2={p2.y} 
                stroke="#66fcf1" 
                strokeWidth="3"
                className="drop-shadow-[0_0_8px_#66fcf1]"
              />
              <circle r="4" fill="#66fcf1">
                <animateMotion 
                  dur="1.5s" 
                  repeatCount="indefinite" 
                  path={`M ${p1.x} ${p1.y} L ${p2.x} ${p2.y}`} 
                />
              </circle>
            </g>
          );
        })}

        {/* Draw Nodes */}
        {Object.entries(nodePositions).map(([token, pos]) => (
          <g key={token} transform={`translate(${pos.x}, ${pos.y})`}>
            <circle 
              r={NODE_RADIUS} 
              fill="#1f2833" 
              stroke={highlightedPath.includes(token) ? "#66fcf1" : "#45a29e"} 
              strokeWidth="2" 
              className={highlightedPath.includes(token) ? "drop-shadow-[0_0_10px_#66fcf160]" : "drop-shadow-[0_0_10px_rgba(69,162,158,0.3)]"}
            />
            <text 
              textAnchor="middle" 
              dy=".3em" 
              fill={highlightedPath.includes(token) ? "#66fcf1" : "#c5c6c780"} 
              fontSize="10" 
              fontWeight="bold"
              className="pointer-events-none"
            >
              {token}
            </text>
          </g>
        ))}
      </svg>
      
      <div className="mt-4 p-4 bg-background/50 rounded-xl border border-white/5 text-[10px] text-textMuted leading-relaxed">
        <strong>Algorithm Visualization:</strong> Lines represent directed liquidity edges between token nodes. 
        The highlighted path indicates the sequence of hops discovered by the <strong>Bellman-Ford</strong> 
        algorithm that maximizes the negative log-space sum (DEX path product).
      </div>
    </div>
  );
}
