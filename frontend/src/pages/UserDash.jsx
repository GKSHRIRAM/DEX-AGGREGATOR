import { useQuery } from '@tanstack/react-query';
import { BookOpen, Star, RefreshCw, BarChart2 } from 'lucide-react';
import api from '../lib/api';

export default function UserDash() {
  const { data: historyData, isLoading: historyLoading } = useQuery({
    queryKey: ['user-history'],
    queryFn: () => api.get('/user/history').then(r => r.data),
  });

  const { data: watchlistData, isLoading: watchlistLoading } = useQuery({
    queryKey: ['user-watchlist'],
    queryFn: () => api.get('/user/watchlist').then(r => r.data),
  });

  return (
    <div className="flex-1 flex flex-col gap-6 animate-[fadeIn_0.5s_ease-in-out]">
      <h1 className="text-3xl font-bold flex items-center gap-3 mb-2">
        <BookOpen className="text-primary" size={28} /> Personal Portfolio
      </h1>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        
        {/* History Panel */}
        <div className="glass-card flex flex-col h-[500px]">
          <div className="p-5 border-b border-white/5 flex justify-between items-center bg-surface/30 rounded-t-2xl">
            <h2 className="font-bold flex items-center gap-2">
               <RefreshCw size={18} className="text-primary"/> Routing History
            </h2>
          </div>
          <div className="p-5 flex-1 overflow-y-auto scrollbar-thin">
            {historyLoading ? (
              <div className="flex items-center justify-center h-full"><RefreshCw className="animate-spin text-primary" /></div>
            ) : historyData?.history?.length > 0 ? (
              <div className="space-y-3">
                {historyData.history.map((h, i) => (
                  <div key={i} className="bg-surface/50 p-4 rounded-xl border border-white/5 hover:border-primary/20 transition-all cursor-pointer">
                    <div className="flex justify-between items-center text-sm">
                      <span className="font-bold">{h.pair_id}</span>
                      <span className="text-textMuted">{new Date(h.queried_at).toLocaleString()}</span>
                    </div>
                    <div className="mt-2 text-sm">Requested: <span className="text-white font-mono">{h.amount}</span></div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="flex flex-col items-center justify-center h-full text-textMuted text-center">
                 <RefreshCw size={32} className="mb-2 opacity-20" />
                 <p>No routing history found.</p>
              </div>
            )}
          </div>
        </div>

        {/* Watchlist Panel */}
        <div className="glass-card flex flex-col h-[500px]">
          <div className="p-5 border-b border-white/5 flex justify-between items-center bg-surface/30 rounded-t-2xl">
            <h2 className="font-bold flex items-center gap-2">
               <Star size={18} className="text-secondary"/> Watchlisted Pairs
            </h2>
          </div>
          <div className="p-5 flex-1 overflow-y-auto scrollbar-thin">
            {watchlistLoading ? (
              <div className="flex items-center justify-center h-full"><RefreshCw className="animate-spin text-secondary" /></div>
            ) : watchlistData?.watchlist?.length > 0 ? (
              <div className="space-y-3">
                {watchlistData.watchlist.map((w, i) => (
                  <div key={i} className="bg-surface/50 p-4 rounded-xl border border-white/5 flex justify-between items-center">
                    <span className="font-bold">{w.pair_id}</span>
                    <BarChart2 size={18} className="text-secondary"/>
                  </div>
                ))}
              </div>
            ) : (
              <div className="flex flex-col items-center justify-center h-full text-textMuted text-center">
                 <Star size={32} className="mb-2 opacity-20" />
                 <p>Your watchlist is empty.</p>
              </div>
            )}
          </div>
        </div>

      </div>
    </div>
  );
}
