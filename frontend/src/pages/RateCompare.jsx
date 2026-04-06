import { useQuery } from '@tanstack/react-query';
import { Activity, RefreshCw, AlertTriangle } from 'lucide-react';
import api from '../lib/api';

export default function RateCompare() {
  const { data, isLoading, refetch, isFetching } = useQuery({
    queryKey: ['all-rates'],
    queryFn: () => api.get('/rates/all').then(r => r.data),
    refetchInterval: 30000, // Refresh every 30s
  });

  return (
    <div className="flex-1 flex flex-col gap-6 animate-[fadeIn_0.5s_ease-in-out]">
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-white flex items-center gap-3">
            <Activity className="text-primary" size={28} /> Market Liquidity Watch
          </h1>
          <p className="text-textMuted mt-2">Live comparison of active liquidity pools across DEX protocols.</p>
        </div>
        <button
          onClick={() => refetch()}
          disabled={isFetching}
          className="btn-secondary flex items-center gap-2 text-sm"
        >
          <RefreshCw size={16} className={isFetching ? 'animate-spin' : ''} />
          Sync Data
        </button>
      </div>

      <div className="glass-card overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left">
            <thead className="bg-surface/50 border-b border-primary/20 text-textMuted text-xs uppercase tracking-wider">
              <tr>
                <th className="px-6 py-4 font-medium">Exchange source</th>
                <th className="px-6 py-4 font-medium">Token Pair</th>
                <th className="px-6 py-4 font-medium">Base Rate</th>
                <th className="px-6 py-4 font-medium text-right">Gas Estimate</th>
                <th className="px-6 py-4 font-medium text-right">Commission</th>
                <th className="px-6 py-4 font-medium text-right">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-white/5 text-sm">
              {isLoading ? (
                <tr>
                  <td colSpan="6" className="px-6 py-8 text-center text-textMuted">
                    <RefreshCw className="animate-spin mx-auto mb-2 text-primary" size={24} />
                    Syncing on-chain data...
                  </td>
                </tr>
              ) : data?.rates?.length > 0 ? (
                data.rates.map((r, i) => {
                  const captureTime = new Date(r.captured_at + 'Z');
                  const ageSeconds = (Date.now() - captureTime.getTime()) / 1000;
                  const isFresh = ageSeconds < 60;
                  
                  return (
                    <tr key={`${r.id}-${i}`} className="hover:bg-white/[0.02] transition-colors">
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span className="font-medium text-white">{r.exchange}</span>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span className="bg-surface px-3 py-1 rounded-full text-xs font-bold border border-primary/20">{r.pair}</span>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap font-mono">
                        {r.rate.toFixed(4)}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-right text-error font-mono">
                        ${r.gas_fee.toFixed(2)}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-right font-mono">
                        {(r.commission).toFixed(2)}%
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-right">
                        {isFresh ? (
                          <div className="flex items-center justify-end gap-1.5 text-success text-xs">
                             <div className="w-2 h-2 rounded-full bg-success animate-pulse"></div> Live
                          </div>
                        ) : (
                          <div className="flex items-center justify-end gap-1.5 text-warning text-xs">
                             <AlertTriangle size={12} /> Stale
                          </div>
                        )}
                      </td>
                    </tr>
                  )
                })
              ) : (
                <tr>
                  <td colSpan="6" className="px-6 py-8 text-center text-textMuted">
                    No active liquidity pools found. Please wait for the next ingestion cycle.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
