import { Outlet } from 'react-router-dom';
import Navbar from './Navbar';

export default function Layout() {
  return (
    <div className="min-h-screen bg-background flex flex-col relative overflow-hidden">
      {/* Abstract Background Elements */}
      <div className="absolute top-0 left-[-20%] w-[50%] h-[50%] bg-primary/20 blur-[150px] rounded-full pointer-events-none" />
      <div className="absolute bottom-[-10%] right-[-10%] w-[40%] h-[40%] bg-secondary/15 blur-[120px] rounded-full pointer-events-none" />
      
      <Navbar />
      
      <main className="flex-1 max-w-7xl w-full mx-auto p-6 z-10 flex flex-col">
        <Outlet />
      </main>
      
      <footer className="py-6 border-t border-white/5 z-10">
        <div className="max-w-7xl mx-auto px-6 flex justify-between items-center text-sm text-text-muted">
          <p>© 2026 SwapLens. All rights reserved.</p>
          <div className="flex gap-4">
             <span className="flex items-center gap-2"><div className="w-2 h-2 rounded-full bg-success"></div> Status: All Systems Operational</span>
          </div>
        </div>
      </footer>
    </div>
  );
}
