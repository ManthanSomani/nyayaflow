import React, { useState } from 'react';
import { UserRole } from '../types';
import { login, SessionUser } from '../services/api';

interface LoginProps { onLogin: (user: SessionUser) => void; onCancel: () => void }

const demoIds: Partial<Record<UserRole, string>> = {
  [UserRole.CITIZEN]: 'DEMO-CITIZEN', [UserRole.LAWYER]: 'DEMO-LAWYER',
  [UserRole.MEDIATOR]: 'DEMO-MEDIATOR', [UserRole.ARBITRATOR]: 'DEMO-ARBITRATOR',
  [UserRole.JUDGE]: 'DEMO-JUDGE',
};

const Login: React.FC<LoginProps> = ({ onLogin, onCancel }) => {
  const [selectedRole, setSelectedRole] = useState<UserRole>(UserRole.NONE);
  const [idNumber, setIdNumber] = useState('');
  const [mobile, setMobile] = useState('');
  const [isVerifying, setIsVerifying] = useState(false);
  const [error, setError] = useState('');

  const selectRole = (role: UserRole) => { setSelectedRole(role); setIdNumber(demoIds[role] || ''); };
  const handleVerify = async (event: React.FormEvent) => {
    event.preventDefault(); if (selectedRole === UserRole.NONE) return;
    setIsVerifying(true); setError('');
    try { onLogin(await login(selectedRole, idNumber, mobile)); }
    catch (cause) { setError(cause instanceof Error ? cause.message : 'Verification failed.'); }
    finally { setIsVerifying(false); }
  };

  return <div className="max-w-md mx-auto my-12 bg-white p-8 rounded-2xl shadow-xl border border-slate-200">
    <div className="text-center mb-8"><div className="bg-[#1a365d] text-white p-3 rounded-xl inline-block mb-4">⚖</div><h2 className="text-2xl font-bold text-slate-800">Secure Demo Portal</h2><p className="text-sm text-slate-500 mt-1">Server-verified role session on deterministic portfolio data</p></div>
    {error && <div role="alert" className="mb-4 rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700">{error}</div>}
    <form onSubmit={handleVerify} className="space-y-5">
      <label className="block text-xs font-bold text-slate-500 uppercase">Portal Role<select required value={selectedRole} onChange={(e) => selectRole(e.target.value as UserRole)} className="mt-2 w-full p-4 rounded-xl bg-slate-50 border border-slate-200 text-slate-900"><option value={UserRole.NONE}>Choose Role...</option>{Object.values(UserRole).filter((role) => role !== UserRole.NONE).map((role) => <option key={role} value={role}>{role}</option>)}</select></label>
      <label className="block text-xs font-bold text-slate-500 uppercase">Demo Identification<input required value={idNumber} onChange={(e) => setIdNumber(e.target.value)} className="mt-2 w-full p-4 rounded-xl bg-slate-50 border border-slate-200 text-slate-900" /></label>
      <label className="block text-xs font-bold text-slate-500 uppercase">Demo Secret<input required type="password" inputMode="numeric" placeholder="9999999999" value={mobile} onChange={(e) => setMobile(e.target.value)} className="mt-2 w-full p-4 rounded-xl bg-slate-50 border border-slate-200 text-slate-900" /></label>
      <p className="text-xs text-slate-500">Portfolio demo secret: <code>9999999999</code>. Production would delegate identity to an approved judicial IdP.</p>
      <button disabled={isVerifying} className="w-full py-4 bg-[#1a365d] text-white rounded-xl font-bold disabled:opacity-50">{isVerifying ? 'Verifying…' : 'VERIFY & ENTER'}</button>
      <button type="button" onClick={onCancel} className="w-full py-2 text-slate-400 text-sm">Cancel</button>
    </form>
  </div>;
};

export default Login;
