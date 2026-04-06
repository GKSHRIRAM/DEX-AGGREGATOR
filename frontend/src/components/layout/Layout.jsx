import { Outlet } from 'react-router-dom';
import Navbar from './Navbar';
import { AlertCircle } from 'lucide-react';

export default function Layout() {
  return (
    <div className="min-h-screen bg-background flex flex-col relative overflow-hidden font-sans">
      <Navbar />
      
      <main className="flex-1 max-w-7xl w-full mx-auto p-6 z-10 flex flex-col">
        <Outlet />
      </main>
      
      <footer className="py-6 border-t border-secondary/10 z-10 bg-surface/50 mt-10">
        <div className="max-w-7xl mx-auto px-6">
          <div className="flex justify-center mb-4">
            <div className="bg-error/10 border border-error/20 p-4 rounded-xl flex items-start gap-3 max-w-3xl">
               <AlertCircle className="text-error shrink-0 mt-0.5" size={20} />
               <p className="text-xs text-textMuted leading-relaxed">
                 <strong className="text-error block mb-1">Financial Disclaimer</strong>
                 The swap routes and exchange rates provided on this platform are for informational purposes only. Multi-hop calculations depend on liquidity and APIs that change by the millisecond. Actual execution prices will vary due to network congestion, slippage, and front-running. This application does not facilitate trading or hold custody of funds. <strong>This is not financial advice.</strong>
               </p>
            </div>
          </div>
          <div className="flex justify-between items-center text-sm text-textMuted mt-4 border-t border-secondary/5 pt-4">
            <p>© 2026 DEX Aggregator Protocol.</p>
            <div className="flex gap-4">
               <span className="flex items-center gap-2"><div className="w-2 h-2 rounded-full bg-secondary shadow-[0_0_10px_#66fcf1]"></div> Network Live</span>
            </div>
          </div>
        </div>
      </footer>
    </div>
  );
}
