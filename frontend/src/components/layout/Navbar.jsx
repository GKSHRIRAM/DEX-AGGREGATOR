import { Link, useLocation } from 'react-router-dom';
import { useAuth } from '../../contexts/AuthContext';
import { Activity, GitMerge, BookOpen, Clock, Settings, LogOut, Hexagon } from 'lucide-react';
import { clsx } from 'clsx';

export default function Navbar() {
  const { user, loading, logout } = useAuth();
  const location = useLocation();

  const NavLink = ({ to, icon: Icon, children }) => {
    const active = location.pathname === to;
    return (
      <Link
        to={to}
        className={clsx(
          "flex items-center gap-2 px-4 py-2 rounded-xl transition-all duration-300 font-medium",
          active 
            ? "bg-primary/20 text-secondary border border-secondary/30 shadow-[0_0_15px_rgba(102,252,241,0.2)]" 
            : "text-textMuted hover:text-white hover:bg-white/5 border border-transparent"
        )}
      >
        <Icon size={18} />
        {children}
      </Link>
    );
  };

  return (
    <nav className="sticky top-0 z-50 w-full backdrop-blur-xl bg-background/80 border-b border-secondary/10">
      <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
        
        {/* Logo */}
        <Link to="/" className="flex items-center gap-3 group">
          <div className="w-10 h-10 flex items-center justify-center relative">
             <Hexagon className="absolute text-secondary w-full h-full animate-[spin_10s_linear_infinite]" />
             <Activity className="text-secondary w-5 h-5 relative z-10" />
          </div>
          <span className="text-2xl font-bold tracking-tight text-white">
            DEX<span className="text-secondary">Aggregator</span>
          </span>
        </Link>

        {/* Navigation */}
        <div className="hidden md:flex items-center gap-2 bg-surface/50 p-1.5 rounded-2xl border border-secondary/5">
          <NavLink to="/" icon={GitMerge}>Swap Routing</NavLink>
          <NavLink to="/rates" icon={Activity}>Markets</NavLink>
          <NavLink to="/dashboard" icon={BookOpen}>Portfolio</NavLink>
          {user?.role === 'admin' && (
            <NavLink to="/admin" icon={Settings}>Admin</NavLink>
          )}
        </div>

        {/* Auth / Profile Actions */}
        <div className="flex items-center gap-4">
          {!loading && user ? (
            <div className="flex items-center gap-4">
              <div className="hidden lg:block text-right">
                <div className="text-sm font-medium text-white">{user.email}</div>
                <div className="text-xs text-secondary bg-secondary/10 px-2 py-0.5 rounded-full inline-block mt-0.5 border border-secondary/20 font-mono">
                  Connected
                </div>
              </div>
              <button 
                onClick={logout}
                className="p-2.5 rounded-xl border border-white/10 text-textMuted hover:text-error hover:bg-error/10 hover:border-error/30 transition-all"
                title="Disconnect Wallet"
              >
                <LogOut size={18} />
              </button>
            </div>
          ) : (
             <div className="flex items-center gap-3">
              <Link to="/login" className="px-5 py-2.5 font-medium text-textMuted hover:text-secondary transition-colors">
                Login
              </Link>
              <Link to="/register" className="btn-primary py-2.5 px-5 text-sm">
                Connect
              </Link>
            </div>
          )}
        </div>
      </div>
    </nav>
  );
}
