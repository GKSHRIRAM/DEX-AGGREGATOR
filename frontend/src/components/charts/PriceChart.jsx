import { 
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer 
} from 'recharts';
import { format } from 'date-fns';

export default function PriceChart({ data, baseToken, quoteToken }) {
  if (!data || data.length === 0) {
    return (
      <div className="h-64 flex items-center justify-center text-textMuted bg-background/40 rounded-xl border border-white/5">
        No historical data available for {baseToken}/{quoteToken}
      </div>
    );
  }

  // Process data for Recharts: group by timestamp
  const chartData = data.reduce((acc, curr) => {
    const time = format(new Date(curr.timestamp + (curr.timestamp.endsWith('Z') ? '' : 'Z')), 'HH:mm');
    let entry = acc.find(e => e.time === time);
    if (!entry) {
      entry = { time };
      acc.push(entry);
    }
    entry[curr.exchange] = curr.rate;
    return acc;
  }, []).sort((a, b) => a.time.localeCompare(b.time));

  const exchanges = [...new Set(data.map(d => d.exchange))];
  const colors = ['#45a29e', '#c5c6c7', '#66fcf1', '#1f2833', '#ef4444'];

  return (
    <div className="h-80 w-full bg-dark/40 p-4 rounded-2xl border border-white/5">
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={chartData}>
          <CartesianGrid strokeDasharray="3 3" stroke="#ffffff10" vertical={false} />
          <XAxis 
            dataKey="time" 
            stroke="#c5c6c760" 
            fontSize={10} 
            tickLine={false} 
            axisLine={false}
          />
          <YAxis 
            stroke="#c5c6c760" 
            fontSize={10} 
            tickLine={false} 
            axisLine={false}
            domain={['auto', 'auto']}
            tickFormatter={(val) => val.toFixed(2)}
          />
          <Tooltip 
            contentStyle={{ backgroundColor: '#1f2833', border: '1px solid #45a29e', borderRadius: '8px', fontSize: '12px' }}
            itemStyle={{ color: '#66fcf1' }}
          />
          <Legend wrapperStyle={{ fontSize: '10px', paddingTop: '10px' }} />
          {exchanges.map((ex, i) => (
            <Line 
              key={ex} 
              type="monotone" 
              dataKey={ex} 
              stroke={colors[i % colors.length]} 
              strokeWidth={2}
              dot={false}
              activeDot={{ r: 4, stroke: '#66fcf1', strokeWidth: 2 }}
            />
          ))}
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
