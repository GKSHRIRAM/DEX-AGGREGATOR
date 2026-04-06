import { useQuery } from '@tanstack/react-query';
import { Settings, Users, Server, Zap, ShieldAlert, Cpu } from 'lucide-react';
import api from '../lib/api';

export default function AdminDash() {
  const { data, isLoading } = useQuery({
    queryKey: ['admin-metrics'],
    queryFn: () => api.get('/admin/metrics').then(r => r.data),
    refetchInterval: 10000,
  });

  if (isLoading) {
    return <div className="flex-1 flex justify-center items-center"><Zap className="animate-pulse text-secondary" size={40} /></div>;
  }

  const { metrics } = data || {};

  const statCards = [
    { label: 'Active Users', value: metrics?.total_users ?? 0, icon: Users, color: 'text-primary', border: 'border-primary/20' },
    { label: 'Live Liquidity Nodes', value: metrics?.active_liquidity_nodes ?? 0, icon: Server, color: 'text-secondary', border: 'border-secondary/20' },
    { label: 'Archived Snapshots', value: metrics?.archived_rates ?? 0, icon: Cpu, color: 'text-textMuted', border: 'border-textMuted/20' },
    { label: 'DB Latency', value: `${metrics?.db_latency_ms ?? 0}ms`, icon: Zap, color: 'text-success', border: 'border-success/20' },
    { label: 'System Uptime', value: metrics?.uptime ?? '0%', icon: ShieldAlert, color: 'text-warning', border: 'border-warning/20' },
  ];

  return (
    <div className="flex-1 flex flex-col gap-6 animate-[fadeIn_0.5s_ease-in-out]">
      <h1 className="text-3xl font-bold flex items-center gap-3 mb-2">
        <Settings className="text-primary" size={28} /> System Command Center
      </h1>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {statCards.map((stat, i) => (
          <div key={i} className={`glass-card p-6 flex flex-col border ${stat.border}`}>
             <div className="flex items-center gap-3 mb-4 text-sm font-bold text-textMuted uppercase tracking-wider">
               <stat.icon size={20} className={stat.color} /> {stat.label}
             </div>
             <div className="text-4xl font-bold text-white font-mono mt-auto">
               {stat.value}
             </div>
          </div>
        ))}
      </div>
    </div>
  );
}
