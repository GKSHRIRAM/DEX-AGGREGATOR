import { useEffect, useState } from 'react';
import { formatDistanceToNow } from 'date-fns';
import { Clock, AlertCircle, CheckCircle2 } from 'lucide-react';

export default function StalenessBadge({ timestamp, compact = false }) {
  const [now, setNow] = useState(new Date());

  useEffect(() => {
    const timer = setInterval(() => setNow(new Date()), 5000);
    return () => clearInterval(timer);
  }, []);

  const captureTime = new Date(timestamp + (timestamp.endsWith('Z') ? '' : 'Z'));
  const ageSeconds = (now.getTime() - captureTime.getTime()) / 1000;
  const isFresh = ageSeconds < 60;

  if (compact) {
    return (
      <div className={`flex items-center gap-1 px-1.5 py-0.5 rounded-full border text-[9px] font-bold transition-all ${
        isFresh 
          ? 'bg-success/20 border-success/40 text-success' 
          : 'bg-error/20 border-error/40 text-error'
      }`}>
        <div className={`w-1 h-1 rounded-full ${isFresh ? 'bg-success animate-pulse' : 'bg-error'}`}></div>
        {isFresh ? 'LIVE' : 'STALE'}
      </div>
    );
  }

  return (
    <div className={`flex items-center gap-1.5 px-2 py-0.5 rounded-full border text-[10px] font-medium transition-all ${
      isFresh 
        ? 'bg-success/10 border-success/30 text-success' 
        : 'bg-error/10 border-error/30 text-error'
    }`}>
      {isFresh ? <CheckCircle2 size={10} /> : <AlertCircle size={10} />}
      <span>{isFresh ? 'Recent' : 'Stale'} • {formatDistanceToNow(captureTime, { addSuffix: true })}</span>
    </div>
  );
}
