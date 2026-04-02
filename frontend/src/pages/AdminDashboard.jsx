import { useQuery } from '@tanstack/react-query';
import api from '../lib/api';
import { formatDistanceToNow, parseISO } from 'date-fns';
import { AlertCircle, Server, Activity, Users, Database } from 'lucide-react';

export default function AdminDashboard() {
  const { data: health, isLoading, isError } = useQuery({
    queryKey: ['adminHealth'],
    queryFn: async () => {
      const res = await api.get('/admin/health');
      return res.data;
    },
    refetchInterval: 15000, // refresh every 15s
  });

  const { data: users, isLoading: usersLoading } = useQuery({
    queryKey: ['adminUsers'],
    queryFn: async () => {
      const res = await api.get('/admin/users');
      return res.data;
    },
  });

  const { data: sources, isLoading: sourcesLoading } = useQuery({
    queryKey: ['adminSources'],
    queryFn: async () => {
      const res = await api.get('/admin/sources');
      return res.data;
    },
  });

  if (isLoading || usersLoading || sourcesLoading) {
    return (
      <div className="flex justify-center py-20">
        <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-primary"></div>
      </div>
    );
  }

  if (isError) {
    return (
      <div className="p-6 bg-error/10 border border-error/30 rounded-2xl flex gap-4 text-error max-w-2xl mx-auto">
        <AlertCircle />
        <div>
          <h3 className="font-semibold">Failed to load admin stats</h3>
          <p className="text-sm mt-1 opacity-80">Check backend connection or your permissions.</p>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-8 animate-fade-in pb-10">
      <div className="flex items-center justify-between">
        <h1 className="text-3xl font-bold">Admin Dashboard</h1>
        <div className="flex items-center gap-2 bg-surfaceMuted/50 px-4 py-2 rounded-full border border-white/5">
          <div className={`w-2.5 h-2.5 rounded-full ${health.status === 'healthy' ? 'bg-success' : 'bg-warning animate-pulse'}`}></div>
          <span className="text-sm font-medium capitalize text-text-muted">System {health.status}</span>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <StatCard 
          icon={<Server className="text-primary" />} 
          title="Active Sources" 
          value={`${health.sources.healthy} / ${health.sources.total}`} 
          desc={`${health.sources.offline} offline or degraded`}
        />
        <StatCard 
          icon={<Database className="text-secondary" />} 
          title="Rate Snapshots" 
          value={health.data.total_rate_records.toLocaleString()} 
          desc="Aggregated Data Points"
        />
        <StatCard 
          icon={<Users className="text-accent" />} 
          title="Total Users" 
          value={health.users.total} 
          desc={`${health.users.admins} admin(s)`}
        />
        <StatCard 
          icon={<Activity className="text-success" />} 
          title="Cluster Uptime" 
          value="99.9%" 
          desc="Platform Stability"
        />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 glass-card">
          <h2 className="text-lg font-semibold mb-4">Source Integrations Health</h2>
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="border-b border-white/10 text-sm text-text-muted">
                  <th className="pb-3 px-2 font-medium">Exchange</th>
                  <th className="pb-3 px-2 font-medium">Type</th>
                  <th className="pb-3 px-2 font-medium">Status</th>
                  <th className="pb-3 px-2 font-medium">Last Sync</th>
                  <th className="pb-3 px-2 font-medium">Error (if any)</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-white/5 text-sm">
                {sources.sources.map((s) => (
                  <tr key={s.id} className="hover:bg-white/[0.02] transition-colors">
                    <td className="py-4 px-2 font-medium">{s.name}</td>
                    <td className="py-4 px-2 text-text-muted capitalize">{s.scrape_method}</td>
                    <td className="py-4 px-2">
                       <span className={`px-2.5 py-1 rounded-full text-xs font-medium ${
                         s.status === 'healthy' ? 'bg-success/10 text-success border border-success/20' : 
                         s.status === 'degraded' ? 'bg-warning/10 text-warning border border-warning/20' : 
                         'bg-error/10 text-error border border-error/20'
                       }`}>
                         {s.status}
                       </span>
                    </td>
                    <td className="py-4 px-2 text-text-muted">
                        {s.last_success_at ? formatDistanceToNow(parseISO(s.last_success_at + 'Z'), { addSuffix: true }) : 'Never'}
                    </td>
                    <td className="py-4 px-2 max-w-[200px] truncate text-xs text-error/80" title={s.last_error || ''}>
                        {s.last_error || 'None'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        <div className="glass-card">
          <h2 className="text-lg font-semibold mb-4">Recent Users</h2>
          <div className="space-y-4">
             {users.users.slice(0, 8).map(u => (
               <div key={u.id} className="flex items-center justify-between bg-surfaceMuted/30 p-3 rounded-xl border border-white/5">
                 <div className="truncate pr-4">
                   <div className="font-medium text-sm truncate">{u.email}</div>
                   <div className="text-xs text-text-muted capitalize">{u.role}</div>
                 </div>
                 <div className="text-xs text-text-muted whitespace-nowrap">
                   {formatDistanceToNow(parseISO(u.created_at + 'Z'))}
                 </div>
               </div>
             ))}
          </div>
        </div>
      </div>

    </div>
  );
}

function StatCard({ icon, title, value, desc }) {
  return (
    <div className="glass-card relative overflow-hidden group">
      <div className="absolute -right-6 -top-6 opacity-5 transform group-hover:scale-125 transition-transform duration-500">
        {icon}
      </div>
      <div className="flex gap-4">
        <div className="mt-1 p-3 rounded-xl bg-surfaceMuted flex-shrink-0">
          {icon}
        </div>
        <div>
          <p className="text-text-muted text-sm font-medium">{title}</p>
          <div className="text-2xl font-bold mt-1 text-white">{value}</div>
          <p className="text-xs text-text-muted mt-1">{desc}</p>
        </div>
      </div>
    </div>
  )
}
