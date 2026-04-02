import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { useNavigate } from 'react-router-dom';
import api from '../lib/api';
import { formatDistanceToNow, parseISO } from 'date-fns';
import { History, ArrowRight, Trash2, ArrowRightLeft, Play } from 'lucide-react';
import { clsx } from 'clsx';

export default function HistoryView() {
  const queryClient = useQueryClient();
  const navigate = useNavigate();

  const { data, isLoading, isError } = useQuery({
    queryKey: ['searchHistory'],
    queryFn: async () => {
      const res = await api.get('/history');
      return res.data;
    },
  });

  const deleteMutation = useMutation({
    mutationFn: async (id) => {
      await api.delete(`/history/${id}`);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['searchHistory'] });
    },
  });

  const rerunMutation = useMutation({
    mutationFn: async (id) => {
      const res = await api.post(`/history/rerun/${id}`);
      return res.data;
    },
    onSuccess: (data) => {
      // Pass the params back to dashboard via state
      navigate('/', { 
        state: { 
          rerun: true, 
          params: { base: data.base_token, quote: data.quote_token, amount: data.amount } 
        } 
      });
    },
  });

  if (isLoading) {
    return (
      <div className="flex justify-center py-20">
        <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-primary"></div>
      </div>
    );
  }

  if (isError) {
    return (
      <div className="text-center py-20 text-error">Failed to load history.</div>
    );
  }

  const history = data?.history || [];

  return (
    <div className="space-y-6 animate-fade-in pb-10 max-w-5xl mx-auto w-full">
      <div className="flex items-center gap-3 mb-8">
        <div className="p-3 bg-primary/10 rounded-xl text-primary border border-primary/20">
          <History size={24} />
        </div>
        <div>
          <h1 className="text-3xl font-bold">Search History</h1>
          <p className="text-text-muted mt-1">Your past route simulations</p>
        </div>
      </div>

      {history.length === 0 ? (
        <div className="glass-card flex flex-col items-center justify-center py-20 text-text-muted">
          <ArrowRightLeft size={48} className="mb-4 opacity-20" />
          <h3 className="text-xl font-medium mb-1 text-white">No history yet</h3>
          <p>Your previous swap searches will appear here.</p>
        </div>
      ) : (
        <div className="grid gap-4">
          {history.map((item) => {
            const [base, quote] = item.pair.split('/');
            const routePaths = item.best_route?.hops || [];
            
            return (
              <div 
                key={item.id} 
                className="glass-card p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4 group"
              >
                <div className="flex-1">
                  <div className="flex flex-col sm:flex-row sm:items-baseline gap-2 mb-2">
                    <span className="text-lg font-bold">
                      {item.amount.toLocaleString(undefined, { maximumFractionDigits: 4 })} {base}
                    </span>
                    <ArrowRight size={16} className="text-text-muted hidden sm:block" />
                    <span className="text-xl font-bold text-secondary">
                      {item.best_route ? item.best_route.output_amount.toLocaleString(undefined, { maximumFractionDigits: 4 }) : 'N/A'} {quote}
                    </span>
                  </div>

                  <div className="flex items-center gap-4 text-sm mt-1">
                    <div className="text-text-muted">
                      {formatDistanceToNow(parseISO(item.queried_at + 'Z'), { addSuffix: true })}
                    </div>
                    {item.best_route && (
                      <div className="flex gap-2 text-xs">
                        {routePaths.map((p, i) => (
                           <span key={i} className="bg-surfaceMuted px-2 py-1 rounded-md border border-white/5">
                             {p.exchange}
                           </span>
                        ))}
                      </div>
                    )}
                  </div>
                </div>

                <div className="flex items-center gap-2 mt-4 sm:mt-0">
                  <button
                    onClick={() => rerunMutation.mutate(item.id)}
                    disabled={rerunMutation.isPending}
                    className="flex-1 sm:flex-none flex items-center justify-center gap-2 px-4 py-2.5 bg-primary/10 text-primary border border-primary/20 hover:bg-primary/20 hover:border-primary/40 rounded-xl font-medium transition-all"
                  >
                    <Play size={16} fill="currentColor" className={clsx(rerunMutation.isPending && "animate-pulse")} />
                    Re-run
                  </button>
                  <button
                    onClick={() => deleteMutation.mutate(item.id)}
                    disabled={deleteMutation.isPending}
                    title="Delete record"
                    className="p-2.5 bg-surfaceMuted hover:bg-error/10 text-text-muted hover:text-error border border-white/5 hover:border-error/20 rounded-xl transition-all"
                  >
                    <Trash2 size={18} />
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
