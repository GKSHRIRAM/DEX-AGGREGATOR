import { useState } from 'react';
import { useQuery, useMutation } from '@tanstack/react-query';
import { ArrowDown, Flame, Zap, ShieldCheck, Route, Info, Table2, Network, BarChart3, ChevronDown, ChevronUp } from 'lucide-react';
import api from '../lib/api';
import StalenessBadge from '../components/common/StalenessBadge';
import LiquidityGraph from '../components/graph/LiquidityGraph';

export default function SwapQuery() {
  const [baseToken, setBaseToken] = useState('ETH');
  const [quoteToken, setQuoteToken] = useState('USDT');
  const [amount, setAmount] = useState('1');
  const [result, setResult] = useState(null);
  const [showGraph, setShowGraph] = useState(false);
  const [showCompare, setShowCompare] = useState(true);

  // Supported tokens (mocked for selector based on seed)
  const tokens = ['ETH', 'WBTC', 'USDT', 'USDC', 'DOGE', 'LINK', 'UNI'];

  const { data: comparisonData, isLoading: loadingCompare } = useQuery({
    queryKey: ['all-market-rates'],
    queryFn: () => api.get('/rates/all').then(r => r.data),
    refetchInterval: 15000,
  });

  // Filter for the comparison matrix (REQ-4.3) locally
  const filteredRates = comparisonData?.rates?.filter(r => {
    const [b, q] = r.pair.split('/');
    return b === baseToken && q === quoteToken;
  }) || [];

  const quoteMutation = useMutation({
    mutationFn: (data) => api.post('/swap/quote', data).then(r => r.data),
    onSuccess: (data) => setResult(data),
    onError: (err) => setResult({ error: err.response?.data?.detail || 'Failed to compute route' }),
  });

  const handleQuote = () => {
    if (!amount || parseFloat(amount) <= 0) return;
    if (baseToken === quoteToken) return;
    
    quoteMutation.mutate({
      from_token: baseToken,
      to_token: quoteToken,
      amount: parseFloat(amount),
    });
  };

  return (
    <div className="flex-1 flex flex-col md:flex-row gap-8 animate-[fadeIn_0.5s_ease-in-out]">
      {/* Swap Panel */}
      <div className="w-full md:w-1/3 flex flex-col gap-4">
        <div className="glass-card p-6">
          <h2 className="text-xl font-bold mb-6 flex items-center gap-2">
            <Zap className="text-secondary" /> Swap Aggregator
          </h2>
          
          <div className="space-y-4">
            {/* Pay View */}
            <div className="bg-background/80 p-4 rounded-xl border border-secondary/20">
              <label className="text-xs text-textMuted font-medium block mb-2">You Pay</label>
              <div className="flex items-center justify-between">
                <input
                  type="number"
                  value={amount}
                  onChange={(e) => { setAmount(e.target.value); setResult(null); }}
                  className="bg-transparent text-2xl font-bold w-2/3 outline-none text-white"
                  placeholder="0.0"
                />
                <select
                  value={baseToken}
                  onChange={(e) => { setBaseToken(e.target.value); setResult(null); }}
                  className="bg-surface border border-secondary/30 rounded-lg px-3 py-1.5 font-bold text-white outline-none cursor-pointer"
                >
                  {tokens.map(t => <option key={t} value={t}>{t}</option>)}
                </select>
              </div>
            </div>

            {/* Reverse */}
            <div className="flex justify-center -my-6 relative z-10">
              <button 
                onClick={() => { setBaseToken(quoteToken); setQuoteToken(baseToken); setResult(null); }}
                className="bg-surface border border-secondary/30 p-2 rounded-xl text-secondary hover:bg-secondary/20 transition-colors"
              >
                <ArrowDown size={20} />
              </button>
            </div>

            {/* Receive View */}
            <div className="bg-background/80 p-4 rounded-xl border border-secondary/20">
              <label className="text-xs text-textMuted font-medium block mb-2">You Receive (Estimated)</label>
              <div className="flex items-center justify-between">
                <div className="text-2xl font-bold w-2/3 text-white truncate">
                  {result?.routes?.[0]?.output_amount ? result.routes[0].output_amount.toFixed(6) : '0.00'}
                </div>
                <select
                  value={quoteToken}
                  onChange={(e) => { setQuoteToken(e.target.value); setResult(null); }}
                  className="bg-surface border border-primary/30 rounded-lg px-3 py-1.5 font-bold text-white outline-none cursor-pointer"
                >
                  {tokens.map(t => <option key={t} value={t}>{t}</option>)}
                </select>
              </div>
            </div>

            <button
              onClick={handleQuote}
              disabled={quoteMutation.isPending || baseToken === quoteToken}
              className="btn-primary w-full mt-4 flex justify-center items-center gap-2"
            >
              {quoteMutation.isPending ? 'Computing Routes...' : 'Calculate Best Route'}
            </button>
          </div>
        </div>

        {/* Global Stats Mock */}
        <div className="glass-card p-5 border-t-4 border-t-primary">
          <div className="flex items-center gap-2 text-sm font-medium mb-3 text-textMain"><ShieldCheck size={18} className="text-primary"/> Aggregation Active</div>
          <div className="space-y-2 text-xs text-textMuted">
            <div className="flex justify-between"><span>Liquidity Sources</span> <span className="text-white">5 DEXes</span></div>
            <div className="flex justify-between"><span>Algorithm</span> <span className="text-white">Dijkstra / Bellman-Ford</span></div>
            <div className="flex justify-between"><span>Avg Routing Latency</span> <span className="text-success">&lt; 200ms</span></div>
          </div>
        </div>
      </div>

      {/* Results Panel */}
      <div className="w-full md:w-2/3">
        {result?.error ? (
          <div className="glass-card p-8 border-error/30 text-center">
             <Info className="mx-auto text-error mb-4" size={40} />
             <h3 className="text-xl font-bold text-error mb-2">Routing Error</h3>
             <p className="text-textMuted">{result.error}</p>
          </div>
        ) : result?.routes ? (
          <div className="space-y-4">
            <h3 className="text-xl font-bold flex items-center gap-2">
              <Route className="text-secondary" /> Optimized Routing Paths
            </h3>
            
            {result.routes.map((r, i) => (
              <div key={i} className={`glass-card p-6 border ${i === 0 ? 'border-primary shadow-[0_0_20px_rgba(69,162,158,0.15)] relative overflow-hidden' : 'border-secondary/10'}`}>
                {i === 0 && (
                  <div className="absolute top-0 right-0 bg-primary text-[#0b0c10] px-4 py-1 text-xs font-bold rounded-bl-xl flex items-center gap-1">
                    <Flame size={14} /> Best Yield 
                  </div>
                )}
                
                <div className="flex justify-between items-start mb-6">
                  <div>
                    <div className="text-3xl font-bold text-white mb-1">
                      {r.output_amount.toFixed(6)} <span className="text-base text-secondary">{quoteToken}</span>
                    </div>
                    <div className="text-sm text-textMuted">
                      Net Output via {r.algorithm} • Total Gas: ${r.total_gas_fee.toFixed(2)}
                    </div>
                  </div>
                                    {i === 0 ? (
                    <div className="text-right flex flex-col items-end gap-2">
                       <div className="text-success text-sm font-bold bg-success/10 px-3 py-1 rounded-lg border border-success/20">
                          +{r.savings_vs_worst_pct.toFixed(2)}% vs Worst
                       </div>
                       <div className="text-textMuted text-xs">
                          +{r.savings_vs_avg_pct.toFixed(2)}% vs Market Avg
                       </div>
                    </div>
                  ) : null}
                </div>

                {/* Routing Visualization */}
                <div className="bg-background rounded-xl p-4 border border-white/5 relative">
                   <div className="flex items-center gap-1 overflow-x-auto pb-2 scrollbar-thin">
                     {r.hops.map((hop, j) => (
                       <div key={j} className="flex items-center shrink-0">
                         {/* From Token */}
                         {j === 0 && (
                           <div className="w-12 h-12 bg-surface rounded-full flex items-center justify-center font-bold text-sm border border-white/10 shrink-0">
                             {hop.from_token}
                           </div>
                         )}
                         
                         {/* Hop Edge */}
                         <div className="flex flex-col items-center px-4 relative mt-4">
                           {/* Staleness Badge */}
                           <div className="absolute -top-6 left-1/2 -translate-x-1/2 scale-90 whitespace-nowrap z-10">
                              <StalenessBadge timestamp={new Date().toISOString()} compact={true} />
                           </div>

                           <span className="text-[10px] text-textMuted mb-2 font-mono uppercase bg-surface px-2 py-0.5 rounded-full border border-primary/20">
                             {hop.exchange}
                           </span>
                           <div className="w-20 h-0.5 bg-primary/40 relative">
                             <div className="absolute top-1/2 right-0 transform -translate-y-1/2 w-2 h-2 border-r-2 border-t-2 border-primary/80 rotate-45"></div>
                           </div>
                           <span className="text-[10px] text-textMuted mt-1">Gas: ${hop.gas_fee.toFixed(2)}</span>
                         </div>
                         
                         {/* To Token */}
                         <div className="w-12 h-12 bg-surface rounded-full flex items-center justify-center font-bold text-sm border border-white/10 shrink-0 text-secondary">
                           {hop.to_token}
                         </div>
                       </div>
                     ))}
                   </div>
                </div>

              </div>
            ))}

            {/* REQ-4.3 — Rate Comparison View */}
            <div className="glass-card mt-8 overflow-hidden animate-in fade-in slide-in-from-bottom-4 duration-500">
               <button 
                 onClick={() => setShowCompare(!showCompare)}
                 className="w-full flex items-center justify-between p-4 bg-surface/30 hover:bg-surface/50 transition-colors border-b border-white/5"
               >
                 <div className="flex items-center gap-2 text-sm font-bold uppercase tracking-widest text-textMuted">
                    <Table2 size={16} className="text-secondary" /> REQ-4.3: Direct Rate Comparison Matrix
                 </div>
                 {showCompare ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
               </button>

               {showCompare && (
                 <div className="p-0 overflow-x-auto">
                    <table className="w-full text-left text-xs">
                      <thead className="bg-background text-textMuted border-b border-white/5 uppercase">
                        <tr>
                          <th className="px-6 py-3 font-medium">Provider</th>
                          <th className="px-6 py-3 font-medium">Exchange Rate</th>
                          <th className="px-6 py-3 font-medium text-right">Gas (Direct)</th>
                          <th className="px-6 py-3 font-medium text-right">Status</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-white/5">
                        {filteredRates.length > 0 ? (
                          filteredRates.map((cr, idx) => (
                            <tr key={idx} className="hover:bg-white/[0.02]">
                              <td className="px-6 py-4 font-bold text-white">{cr.exchange}</td>
                              <td className="px-6 py-4 font-mono">{cr.rate.toFixed(4)} {quoteToken}</td>
                              <td className="px-6 py-4 text-right text-textMuted font-mono">${cr.gas_fee.toFixed(2)}</td>
                              <td className="px-6 py-4 flex justify-end">
                                 <StalenessBadge timestamp={cr.captured_at} compact={true} />
                              </td>
                            </tr>
                          ))
                        ) : (
                          <tr><td colSpan="4" className="px-6 py-8 text-center text-textMuted italic">
                            No direct liquidity pools found for {baseToken}/{quoteToken}. 
                            Showing optimal {result?.routes?.[0]?.hops?.length || 0}-hop route above.
                          </td></tr>
                        )}
                      </tbody>
                    </table>
                 </div>
               )}
            </div>

            {/* Live Edge Graph Toggle Area */}
            <div className="mt-8 flex flex-col gap-4">
               <button 
                 onClick={() => setShowGraph(!showGraph)}
                 className="btn-secondary w-full flex items-center justify-center gap-2 py-3"
               >
                 <Network size={18} /> {showGraph ? 'Hide Topological Visualization' : 'View Live Edge Graph Visualization'}
               </button>
               
               {showGraph && (
                  <LiquidityGraph 
                    rates={comparisonData?.rates || []} 
                    highlightedPath={result?.routes?.[0]?.path_tokens || []} 
                  />
               )}
            </div>
          </div>
        ) : (
          <div className="glass-card h-full flex flex-col items-center justify-center text-center p-12 min-h-[400px]">
             <Route size={48} className="text-primary/20 mb-4" />
             <h3 className="text-xl font-bold text-textMain mb-2">Awaiting Swap Request</h3>
             <p className="text-textMuted max-w-sm">
               Enter a token pair and amount. Our engine will calculate the optimal multi-hop execution path to maximize your yield across 5 DEXes.
             </p>
          </div>
        )}
      </div>
    </div>
  );
}
