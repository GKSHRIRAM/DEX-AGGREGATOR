import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { KeyRound, AlertCircle } from 'lucide-react';

export default function Register() {
  const [username, setUsername] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  
  const { register } = useAuth();
  const navigate = useNavigate();

  const handleRegister = async (e) => {
    e.preventDefault();
    setIsLoading(true);
    setError('');
    
    try {
      await register(username, email, password);
      // Auto routing back to dashboard upon successful token generation
      navigate('/dashboard');
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to create credential');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="flex-1 flex justify-center items-center py-20">
      <div className="glass-card w-full max-w-md p-10 relative overflow-hidden">
        
        <div className="text-center mb-8 relative z-10">
          <div className="mx-auto bg-dark border border-white/10 w-16 h-16 rounded-full flex items-center justify-center mb-4">
             <KeyRound className="text-accent w-8 h-8" />
          </div>
          <h2 className="text-3xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-white to-white/70">
            Request Access
          </h2>
          <p className="text-gray-400 mt-2 text-sm">
            Generate credentials to compute Multi-hop Exchange queries.
          </p>
        </div>

        {error && (
          <div className="mb-6 bg-red-500/10 border border-red-500/30 text-red-400 p-3 flex items-center gap-2 rounded text-sm">
            <AlertCircle size={16} />
            {error}
          </div>
        )}

        <form onSubmit={handleRegister} className="space-y-4 relative z-10">
          <div>
            <label className="block text-xs uppercase tracking-wider text-gray-500 mb-1">Username</label>
            <input
              type="text"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              className="w-full bg-dark/50 border border-white/10 rounded-lg p-3 text-white focus:outline-none focus:border-accent transition-colors"
              placeholder="Satoshi"
              required
            />
          </div>

          <div>
            <label className="block text-xs uppercase tracking-wider text-gray-500 mb-1">Email</label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="w-full bg-dark/50 border border-white/10 rounded-lg p-3 text-white focus:outline-none focus:border-accent transition-colors"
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
              className="w-full bg-dark/50 border border-white/10 rounded-lg p-3 text-white focus:outline-none focus:border-accent transition-colors"
              placeholder="••••••••"
              required
              minLength={8}
            />
          </div>

          <button 
            type="submit" 
            disabled={isLoading}
            className="w-full bg-accent text-dark font-medium py-3 rounded-md mt-4 flex justify-center items-center transition-all hover:bg-accent/90 shadow-[0_0_10px_rgba(239,68,68,0.2)] hover:shadow-[0_0_15px_rgba(239,68,68,0.4)]"
          >
            {isLoading ? 'Generating Key...' : 'Create Credential'}
          </button>
        </form>

        <p className="text-center text-sm text-gray-500 mt-6">
          Already authorized? <Link to="/login" className="text-accent hover:underline">Access Terminal</Link>
        </p>
      </div>
    </div>
  );
}
