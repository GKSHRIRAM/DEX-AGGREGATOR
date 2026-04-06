import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { Network, Wallet, AlertCircle } from 'lucide-react';

export default function Login() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  
  const { login } = useAuth();
  const navigate = useNavigate();

  const handleLogin = async (e) => {
    e.preventDefault();
    setIsLoading(true);
    setError('');
    
    try {
      await login(email, password);
      navigate('/dashboard');
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to authenticate');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="flex-1 flex justify-center items-center py-20">
      <div className="glass-card w-full max-w-md p-10 relative overflow-hidden">
        {/* Aesthetic floating blurred blob */}
        <div className="absolute -top-10 -right-10 w-40 h-40 bg-accent/20 rounded-full blur-3xl pointer-events-none" />
        
        <div className="text-center mb-8 relative z-10">
          <div className="mx-auto bg-dark border border-white/10 w-16 h-16 rounded-full flex items-center justify-center mb-4">
             <Network className="text-secondary w-8 h-8" />
          </div>
          <h2 className="text-3xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-white to-white/70">
            Access Terminal
          </h2>
          <p className="text-gray-400 mt-2 text-sm">
            Enter your credentials to access the DEX aggregation engine.
          </p>
        </div>

        {error && (
          <div className="mb-6 bg-red-500/10 border border-red-500/30 text-red-400 p-3 flex items-center gap-2 rounded text-sm">
            <AlertCircle size={16} />
            {error}
          </div>
        )}

        <form onSubmit={handleLogin} className="space-y-4 relative z-10">
          <div>
            <label className="block text-xs uppercase tracking-wider text-gray-500 mb-1">Email</label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="w-full bg-dark/50 border border-white/10 rounded-lg p-3 text-white focus:outline-none focus:border-secondary transition-colors"
              placeholder="user@protocol.io"
              required
            />
          </div>
          
          <div>
            <label className="block text-xs uppercase tracking-wider text-gray-500 mb-1">Password</label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="w-full bg-dark/50 border border-white/10 rounded-lg p-3 text-white focus:outline-none focus:border-secondary transition-colors"
              placeholder="••••••••"
              required
            />
          </div>

          <button 
            type="submit" 
            disabled={isLoading}
            className="w-full btn-primary py-3 mt-4 flex justify-center items-center transition-all hover:shadow-[0_0_15px_rgba(45,212,191,0.3)]"
          >
            {isLoading ? 'Authenticating...' : 'Initialize Session'}
          </button>
        </form>

        <div className="mt-8 flex items-center gap-4 relative z-10">
          <div className="h-[1px] flex-1 bg-white/10" />
          <span className="text-xs text-gray-500 uppercase">Or connect</span>
          <div className="h-[1px] flex-1 bg-white/10" />
        </div>

        <button 
          onClick={() => alert("Web3 Provider not injected in Demo Mode")}
          className="w-full mt-4 bg-dark border border-white/10 text-white rounded-lg p-3 flex items-center justify-center gap-2 transition-colors hover:bg-white/5 relative z-10"
        >
          <Wallet size={18} />
          Web3 Wallet
        </button>

        <p className="text-center text-sm text-gray-500 mt-6">
          Don't have an access key? <Link to="/register" className="text-secondary hover:underline">Request Access</Link>
        </p>
      </div>
    </div>
  );
}
