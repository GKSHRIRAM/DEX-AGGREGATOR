import { Link, useLocation } from 'react-router-dom';
import { useAuth } from '../../contexts/AuthContext';
import { ArrowRightLeft, LayoutDashboard, History, Shield, LogOut, Loader2 } from 'lucide-react';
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
            ? "bg-primary/20 text-primary border border-primary/30" 
            : "text-text-muted hover:text-white hover:bg-white/5 border border-transparent"
        )}
      >
        <Icon size={18} />
        {children}
      </Link>
    );
  };

  return (
    <nav className="sticky top-0 z-50 w-full backdrop-blur-md bg-background/80 border-b border-white/5">
      <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
        
        {/* Logo */}
        <Link to="/" className="flex items-center gap-3 group">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-primary to-secondary flex items-center justify-center shadow-[0_0_15px_rgba(67,24,255,0.4)] group-hover:shadow-[0_0_25px_rgba(67,24,255,0.6)] transition-all">
            <ArrowRightLeft className="text-white" size={20} />
          </div>
          <span className="text-2xl font-bold tracking-tight text-white group-hover:gradient-text transition-all">
            Swap<span className="font-light">Lens</span>
          </span>
        </Link>

        {/* Navigation */}
        <div className="hidden md:flex items-center gap-2 bg-surfaceMuted/30 p-1.5 rounded-2xl border border-white/5">
          <NavLink to="/" icon={LayoutDashboard}>Swap</NavLink>
          <NavLink to="/history" icon={History}>History</NavLink>
          {user?.role === 'admin' && (
            <NavLink to="/admin" icon={Shield}>Admin</NavLink>
          )}
        </div>

        {/* Auth / Profile Actions */}
        <div className="flex items-center gap-4">
          {loading ? (
            <Loader2 className="animate-spin text-text-muted" />
          ) : user ? (
            <div className="flex items-center gap-4">
              <div className="hidden lg:block text-right">
                <div className="text-sm font-medium text-white">{user.email}</div>
                <div className="text-xs text-primary bg-primary/10 px-2 py-0.5 rounded-full inline-block mt-0.5 border border-primary/20 capitalize">
                  {user.role}
                </div>
              </div>
              <button 
                onClick={logout}
                className="p-2.5 rounded-xl border border-white/10 text-text-muted hover:text-error hover:bg-error/10 hover:border-error/30 transition-all"
                title="Sign Out"
              >
                <LogOut size={18} />
              </button>
            </div>
          ) : (
            <div className="flex items-center gap-3">
              <Link to="/login" className="px-5 py-2.5 font-medium text-white hover:text-primary transition-colors">
                Sign In
              </Link>
              <Link to="/register" className="btn-primary py-2.5 px-5 text-sm">
                Get Started
              </Link>
            </div>
          )}
        </div>

      </div>
    </nav>
  );
}
