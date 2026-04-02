import { useState, useEffect } from 'react';
import { useQuery, useMutation } from '@tanstack/react-query';
import { useLocation } from 'react-router-dom';
import api from '../lib/api';
import { ArrowDown, Search, Activity, Zap, TrendingUp, AlertTriangle } from 'lucide-react';
import { clsx } from 'clsx';
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts';

export default function SwapDashboard() {
  const location = useLocation();
  const [baseToken, setBaseToken] = useState('ETH');
  const [quoteToken, setQuoteToken] = useState('USDC');
  const [amount, setAmount] = useState('1');
  const [activeTab, setActiveTab] = useState('route'); // 'route' | 'rates' | 'chart'

  // Pre-fill from history re-run
  useEffect(() => {
    if (location.state?.rerun && location.state?.params) {
      setBaseToken(location.state.params.base);
      setQuoteToken(location.state.params.quote);
      setAmount(location.state.params.amount.toString());
    }
  }, [location]);

  // 1. Swap Route Mutation (Dijkstra/Bellman-Ford Engine)
  const swapMutation = useMutation({
    mutationFn: async () => {
      const res = await api.post('/swap/query', {
        base_token: baseToken,
        quote_token: quoteToken,
        amount: parseFloat(amount),
        max_hops: 3,
      });
      return res.data;
    },
  });

  // 2. Fetch Latest Rates for Table
  const { data: ratesData, isLoading: ratesLoading } = useQuery({
    queryKey: ['rates', baseToken, quoteToken],
    queryFn: async () => {
      if (!baseToken || !quoteToken) return null;
      try {
        const res = await api.get(`/rates/${baseToken}/${quoteToken}`);
        return res.data;
      } catch (err) {
        if (err.response?.status === 404) return null;
        throw err;
      }
    },
    enabled: !!baseToken && !!quoteToken,
    refetchInterval: 30000,
  });

  // 3. Fetch History for Chart
  const { data: chartData } = useQuery({
    queryKey: ['historyChart', baseToken, quoteToken],
    queryFn: async () => {
      if (!baseToken || !quoteToken) return null;
      try {
        const res = await api.get(`/rates/history/${baseToken}/${quoteToken}?hours=24`);
        return res.data;
      } catch (err) {
        return null;
      }
    },
    enabled: activeTab === 'chart' && !!baseToken && !!quoteToken,
  });

  const handleSwapClick = (e) => {
    e.preventDefault();
    if (!baseToken || !quoteToken || !amount) return;
    setActiveTab('route');
    swapMutation.mutate();
  };

  const handleSwitchTokens = () => {
    setBaseToken(quoteToken);
    setQuoteToken(baseToken);
  };

  return (
    <div className="flex flex-col lg:flex-row gap-8 animate-fade-in pb-10">
      
      {/* LEFT COLUMN: SWAP FORM */}
      <div className="w-full lg:w-[400px] flex-shrink-0">
        <form onSubmit={handleSwapClick} className="glass-card p-6 sticky top-24 shadow-[0_8px_30px_rgb(0,0,0,0.4)] border border-primary/20">
          <div className="flex items-center justify-between mb-6">
            <h2 className="text-xl font-bold">Swap Configurator</h2>
            <div className="p-2 bg-primary/10 rounded-lg text-primary text-xs font-semibold animate-pulse">
              Live Edge Graph
            </div>
          </div>

          <div className="space-y-4">
            {/* Base Token */}
            <div className="bg-surfaceMuted/50 p-4 rounded-2xl border border-white/5 transition-colors focus-within:border-primary/50">
              <label className="text-xs font-medium text-text-muted uppercase tracking-wider">Pay</label>
              <div className="flex items-center gap-3 mt-2">
                <input 
                  type="number" 
                  value={amount}
                  onChange={(e) => setAmount(e.target.value)}
                  className="bg-transparent text-3xl font-bold w-full focus:outline-none text-white placeholder-white/20"
                  placeholder="0.0"
                  min="0"
                  step="any"
                />
                <input 
                  type="text" 
                  value={baseToken}
                  onChange={(e) => setBaseToken(e.target.value.toUpperCase())}
                  className="bg-surface px-4 py-2 w-28 rounded-xl font-bold text-center border border-white/10 uppercase"
                />
              </div>
            </div>

            {/* Switcher Button */}
            <div className="flex justify-center -my-2 relative z-10">
              <button 
                type="button" 
                onClick={handleSwitchTokens}
                className="bg-surface border-[4px] border-[#0B0D17] p-2.5 rounded-2xl text-text-muted hover:text-primary transition-all hover:-rotate-180 duration-500"
              >
                <ArrowDown size={20} />
              </button>
            </div>

            {/* Quote Token */}
            <div className="bg-surfaceMuted/50 p-4 rounded-2xl border border-white/5">
              <label className="text-xs font-medium text-text-muted uppercase tracking-wider">Receive (Select Token)</label>
              <div className="flex items-center gap-3 mt-2">
                 <input 
                  type="text" 
                  readOnly
                  value=""
                  className="bg-transparent text-3xl font-bold w-full focus:outline-none text-white/50 cursor-not-allowed"
                  placeholder="Computed"
                />
                <input 
                  type="text" 
                  value={quoteToken}
                  onChange={(e) => setQuoteToken(e.target.value.toUpperCase())}
                  className="bg-surface px-4 py-2 w-28 rounded-xl font-bold text-center border border-white/10 uppercase"
                />
              </div>
            </div>
          </div>

          <button 
            type="submit" 
            disabled={swapMutation.isPending || !baseToken || !quoteToken}
            className="btn-primary w-full mt-6 py-4 text-lg font-bold flex justify-center items-center gap-2 group"
          >
            {swapMutation.isPending ? (
              <><Zap size={20} className="animate-pulse" /> Computing Optimal Route...</>
            ) : (
              <><Search size={20} className="group-hover:scale-110 transition-transform" /> Find Best Route</>
            )}
          </button>
          
          {swapMutation.isError && (
            <div className="mt-4 p-4 rounded-xl bg-error/10 border border-error/50 flex gap-3 text-sm text-error">
              <AlertTriangle className="flex-shrink-0" size={18} />
              <p>{swapMutation.error?.response?.data?.detail || "Engine fault during execution pathfinding."}</p>
            </div>
          )}
        </form>
      </div>

      {/* RIGHT COLUMN: VISUALIZATIONS */}
      <div className="flex-1 flex flex-col gap-6">
        
        {/* Navigation Tabs */}
        <div className="glass flex gap-2 p-1.5 rounded-2xl w-fit">
          <TabButton active={activeTab === 'route'} onClick={() => setActiveTab('route')} icon={Zap}>Execution Route</TabButton>
          <TabButton active={activeTab === 'rates'} onClick={() => setActiveTab('rates')} icon={Activity}>Raw Rates</TabButton>
          <TabButton active={activeTab === 'chart'} onClick={() => setActiveTab('chart')} icon={TrendingUp}>Analytics</TabButton>
        </div>

        {/* Dynamic Content Area */}
        <div className="glass-card min-h-[500px]">
          {activeTab === 'route' && <RouteVis result={swapMutation.data} isPending={swapMutation.isPending} />}
          {activeTab === 'rates' && <RatesTable ratesData={ratesData} isLoading={ratesLoading} base={baseToken} quote={quoteToken} />}
          {activeTab === 'chart' && <ChartVis chartData={chartData} base={baseToken} quote={quoteToken} />}
        </div>

      </div>
    </div>
  );
}

// ── SUB-COMPONENTS ─────────────────────────────────────────────────────────

function TabButton({ children, active, onClick, icon: Icon }) {
  return (
    <button 
      onClick={onClick}
      className={clsx(
        "px-4 py-2 rounded-xl flex items-center gap-2 text-sm font-medium transition-all duration-300",
        active ? "bg-white/10 text-white shadow-sm" : "text-text-muted hover:text-white hover:bg-white/5"
      )}
    >
      <Icon size={16} />
      {children}
    </button>
  );
}

function RouteVis({ result, isPending }) {
  if (isPending) return <div className="h-full flex items-center justify-center text-text-muted animate-pulse">Calculating via shortest-path engine...</div>;
  if (!result || !result.best_route) return <div className="h-full flex flex-col items-center justify-center text-text-muted gap-4 opacity-50"><Zap size={48} /><span>Configure the swap parameters to compute the path.</span></div>;

  const { best_route: route, routes } = result;

  return (
    <div className="animate-fade-in space-y-6">
      <div className="p-6 rounded-2xl bg-gradient-to-br from-primary/10 to-secondary/5 border border-primary/20 backdrop-blur-md">
        <h3 className="text-sm text-primary font-bold tracking-wider uppercase mb-1">Optimal Path Discovered</h3>
        <div className="flex items-end gap-2">
           <span className="text-4xl font-bold text-white">{route.output_amount.toLocaleString(undefined, { maximumFractionDigits: 6 })}</span>
           <span className="text-xl font-medium text-text-muted mb-1">{result.quote_token}</span>
        </div>
        <div className="flex gap-4 mt-4 text-sm">
           <div className="bg-surface/80 px-3 py-1.5 rounded-lg border border-white/5">Gas: <span className="text-white">${route.total_gas_usd.toFixed(2)}</span></div>
           <div className="bg-surface/80 px-3 py-1.5 rounded-lg border border-white/5">Savings: <span className="text-success font-medium">+{route.savings_vs_average_pct.toFixed(2)}% vs avg</span></div>
        </div>
      </div>

      <div className="space-y-4">
        <h4 className="font-semibold text-lg flex items-center gap-2">
          <span>Execution Graph</span>
          <span className="text-xs bg-surfaceMuted px-2 py-0.5 rounded-md text-text-muted font-normal">{route.hops.length} hops</span>
        </h4>
        
        <div className="relative border-l-2 border-primary/30 ml-6 pl-8 space-y-8 py-4">
          {/* Incoming edge (Base Token) */}
          <div className="absolute -left-3 top-0 w-6 h-6 rounded-full bg-surface border-2 border-primary flex items-center justify-center z-10">
             <div className="w-2 h-2 rounded-full bg-primary" />
          </div>
          
          <div className="absolute top-0 -left-[100px] text-sm font-bold w-20 text-right">{result.amount} {result.base_token}</div>

          {route.hops.map((step, idx) => (
            <div key={idx} className="relative group">
              <div className="absolute top-1/2 -left-[39px] w-4 h-4 rounded-full bg-secondary shadow-[0_0_10px_#00D1FF] transform -translate-y-1/2 group-hover:scale-150 transition-all z-10"></div>
              
              <div className="bg-surfaceMuted/40 border border-white/5 p-4 rounded-xl hover:border-secondary/30 transition-all ml-2">
                <div className="flex items-center justify-between">
                  <div className="font-bold text-lg text-secondary">{step.exchange}</div>
                  <div className="text-right">
                    <div className="text-sm font-medium">{step.rate.toFixed(4)}</div>
                    <div className="text-xs text-text-muted">Rate</div>
                  </div>
                </div>
                <div className="grid grid-cols-2 gap-4 mt-3 pt-3 border-t border-white/5 text-xs text-text-muted">
                    <div>Fee: {step.commission_pct.toFixed(2)}%</div>
                    <div>Slippage: {step.slippage_pct.toFixed(2)}%</div>
                </div>
              </div>
            </div>
          ))}

          {/* Outgoing edge (Quote Token) */}
          <div className="absolute -left-3 bottom-0 w-6 h-6 rounded-full bg-surface border-2 border-success flex items-center justify-center z-10">
             <div className="w-2 h-2 rounded-full bg-success animate-pulse" />
          </div>
          <div className="absolute bottom-0 -left-[140px] text-sm font-bold w-[120px] text-right text-success">{route.output_amount.toFixed(4)} {result.quote_token}</div>
        </div>
      </div>
      
      {routes.length > 1 && (
        <div className="pt-6 border-t border-white/5">
          <h4 className="text-sm font-semibold mb-3 text-text-muted uppercase tracking-wider">Alternative Routes</h4>
          <div className="space-y-2">
            {routes.slice(1, 4).map((alt, i) => (
               <div key={i} className="flex justify-between items-center bg-surfaceMuted/20 p-3 rounded-lg border border-white/5">
                 <div className="flex gap-2 text-sm text-text-muted">
                   {alt.hops.map(p => p.exchange).join(' → ')}
                 </div>
                 <div className="text-right">
                    <div className="font-medium text-white">{alt.output_amount.toFixed(4)}</div>
                    <div className="text-xs text-error">{alt.savings_vs_worst_pct > 0 ? '-' : ''}{Math.abs(alt.output_amount - route.output_amount).toFixed(4)} vs best</div>
                 </div>
               </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function RatesTable({ ratesData, isLoading, base, quote }) {
  if (isLoading) return <div className="h-full flex items-center justify-center">Loading sources...</div>;
  if (!ratesData || !ratesData.rates.length) return <div className="text-text-muted text-center py-20">No rates available for {base}/{quote}. Check active scrapers.</div>;

  return (
    <div className="animate-fade-in">
       <h3 className="font-semibold text-lg mb-4 flex items-center justify-between">
          <span>Raw Ingestion Data</span>
          <span className="text-xs font-normal text-text-muted px-2 py-1 bg-surfaceMuted rounded-md">{ratesData.count} Sources</span>
       </h3>
       <div className="overflow-x-auto rounded-xl border border-white/5">
         <table className="w-full text-left bg-surfaceMuted/20">
           <thead>
             <tr className="border-b border-white/5 text-sm font-medium text-text-muted">
               <th className="p-4">DEX / Aggregator</th>
               <th className="p-4">Base Rate</th>
               <th className="p-4">Gas ($)</th>
               <th className="p-4">Commission</th>
               <th className="p-4">Slippage</th>
             </tr>
           </thead>
           <tbody className="divide-y divide-white/5">
             {ratesData.rates.map(r => (
               <tr key={r.id} className="hover:bg-white/[0.02]">
                 <td className="p-4 font-medium flex items-center gap-2">
                    <div className={clsx("w-2 h-2 rounded-full",
                      r.freshness === 'fresh' ? 'bg-success' :
                      r.freshness === 'aging' ? 'bg-warning' : 'bg-error'
                    )} />
                    {r.exchange}
                 </td>
                 <td className="p-4 text-white font-mono">{r.rate.toLocaleString(undefined, { maximumFractionDigits: 6 })}</td>
                 <td className="p-4">${r.gas_fee_usd.toFixed(2)}</td>
                 <td className="p-4 text-error">{r.commission_pct.toFixed(2)}%</td>
                 <td className="p-4 text-warning">{r.slippage_pct.toFixed(2)}%</td>
               </tr>
             ))}
           </tbody>
         </table>
       </div>
    </div>
  )
}

function ChartVis({ chartData, base, quote }) {
  if (!chartData || !chartData.data) return <div className="h-full flex items-center justify-center text-text-muted">Load data to view chart analytics.</div>;
  if (chartData.data.length === 0) return <div className="text-center py-20 text-text-muted">No historical data recorded yet. Wait for ingestion drops.</div>;

  // Process data for chart: group by exchange and plot time
  // For simplicity, we just plot all points. In production, we'd pivot the data.
  const series = chartData.data.map(d => ({
    time: new Date(d.captured_at).toLocaleTimeString(),
    rate: d.rate,
    exchange: d.exchange
  }));

  return (
    <div className="animate-fade-in h-full flex flex-col">
       <h3 className="font-semibold text-lg mb-6">Price Volatility (24h)</h3>
       <div className="w-full" style={{ height: 400, minHeight: 400, minWidth: 0 }}>
         <ResponsiveContainer width="100%" height="100%">
            <LineChart data={series}>
              <CartesianGrid strokeDasharray="3 3" stroke="#ffffff10" />
              <XAxis dataKey="time" stroke="#A3AED0" tick={{fontSize: 12}} />
              <YAxis domain={['auto', 'auto']} stroke="#A3AED0" tick={{fontSize: 12}} />
              <Tooltip 
                 contentStyle={{ backgroundColor: '#151829', border: '1px solid #4318FF50', borderRadius: '12px' }}
                 itemStyle={{ color: '#fff' }}
              />
              <Line type="monotone" dataKey="rate" stroke="#00D1FF" strokeWidth={2} dot={false} activeDot={{ r: 8 }} />
            </LineChart>
         </ResponsiveContainer>
       </div>
    </div>
  )
}
