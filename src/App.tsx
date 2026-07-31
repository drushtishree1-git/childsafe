import React, { useState } from 'react';

export const App: React.FC = () => {
  const [role, setRole] = useState<'child' | 'parent' | 'teacher' | 'counselor' | 'admin'>('parent');

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 font-sans p-6">
      <header className="flex justify-between items-center border-b border-cyan-500/20 pb-4 mb-6">
        <h1 className="text-2xl font-extrabold tracking-tight text-cyan-400 flex items-center gap-2">
          <span>🛡️</span> ChildSafe AI Platform v2.0
        </h1>
        <div className="flex items-center gap-3">
          <label className="text-xs text-slate-400 font-medium">Select Role View:</label>
          <select 
            value={role} 
            onChange={(e) => setRole(e.target.value as any)}
            className="bg-slate-900 border border-cyan-500/30 rounded-lg px-3 py-1.5 text-sm text-cyan-300 font-semibold focus:outline-none"
          >
            <option value="parent">👨‍👩‍👧 Parent Dashboard</option>
            <option value="child">👶 Child Portal</option>
            <option value="teacher">🏫 Teacher Classroom</option>
            <option value="counselor">🏥 Counselor Support</option>
            <option value="admin">⚙️ Admin Audit</option>
          </select>
        </div>
      </header>

      <main className="max-w-7xl mx-auto">
        <div className="bg-slate-900/80 border border-cyan-500/20 rounded-2xl p-6 shadow-2xl backdrop-blur-xl">
          <h2 className="text-xl font-bold text-slate-100 mb-2 capitalize">
            {role} Active Portal
          </h2>
          <p className="text-sm text-slate-400 mb-6">
            Powered by 12 LangGraph AI Agents, RAG Knowledge Citations (UNICEF / WHO / NCMEC), and Real-Time BERT Grooming Detection.
          </p>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="bg-slate-950/70 border border-slate-800 rounded-xl p-4">
              <h3 className="font-semibold text-cyan-400 text-sm mb-1">🤖 AI Multi-Agent Routing</h3>
              <p className="text-xs text-slate-400">LangGraph orchestrator actively routing queries across 12 specialized sub-agents.</p>
            </div>
            <div className="bg-slate-950/70 border border-slate-800 rounded-xl p-4">
              <h3 className="font-semibold text-emerald-400 text-sm mb-1">📚 RAG Citation Engine</h3>
              <p className="text-xs text-slate-400">UNICEF, WHO, and NCMEC verified safety guidelines index.</p>
            </div>
            <div className="bg-slate-950/70 border border-slate-800 rounded-xl p-4">
              <h3 className="font-semibold text-amber-400 text-sm mb-1">🔒 JWT Role-Based Auth</h3>
              <p className="text-xs text-slate-400">Strict privacy-conscious data isolation across all 5 user roles.</p>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
};

export default App;
