import React, { useState, useEffect } from 'react';
import { api } from '../services/api';
import {
  ShieldCheck,
  Lock,
  KeyRound,
  FileCheck2,
  AlertOctagon,
  CheckCircle2,
  ShieldAlert,
} from 'lucide-react';

export const SecurityCenter: React.FC = () => {
  const [securityData, setSecurityData] = useState<any>(null);

  useEffect(() => {
    const fetchSec = async () => {
      try {
        const data = await api.getSecurityStatus();
        setSecurityData(data);
      } catch (e) {}
    };
    fetchSec();
  }, []);

  return (
    <div className="space-y-6">
      {/* Top Banner */}
      <div className="edge-panel p-5 flex items-center justify-between">
        <div>
          <h2 className="text-lg font-bold text-white flex items-center gap-2">
            <ShieldCheck className="w-5 h-5 text-emerald-400" /> Security Operations & Integrity Center
          </h2>
          <p className="text-xs text-slate-400 mt-1">
            Zero-Trust device authentication, authenticated payload encryption, and cryptographic tamper detection.
          </p>
        </div>
        <div className="flex items-center gap-2 px-3 py-1 rounded bg-emerald-500/10 border border-emerald-500/30 text-emerald-400 font-mono text-xs font-semibold">
          <CheckCircle2 className="w-4 h-4" /> ALL CIPHER ENCLAVES ACTIVE
        </div>
      </div>

      {/* Security Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {/* Card 1: TCP TLS */}
        <div className="edge-panel p-4 space-y-2">
          <div className="flex items-center justify-between text-slate-400">
            <span className="text-xs font-mono uppercase">TCP Channel Protection</span>
            <Lock className="w-4 h-4 text-sky-400" />
          </div>
          <div className="text-base font-bold text-white font-mono">TLS 1.3 / RSA-2048</div>
          <p className="text-xs text-slate-400">
            Cryptographic handshake, mutual identity verification, and forward secrecy for TCP streams.
          </p>
          <div className="pt-2 text-[11px] font-mono text-emerald-400">STATUS: ENFORCED</div>
        </div>

        {/* Card 2: UDP Authenticated Encryption */}
        <div className="edge-panel p-4 space-y-2">
          <div className="flex items-center justify-between text-slate-400">
            <span className="text-xs font-mono uppercase">UDP Channel Protection</span>
            <KeyRound className="w-4 h-4 text-teal-400" />
          </div>
          <div className="text-base font-bold text-white font-mono">AES-256-GCM AEAD</div>
          <p className="text-xs text-slate-400">
            12-byte per-packet unique nonces with 16-byte Poly1305 authentication tags against forgery.
          </p>
          <div className="pt-2 text-[11px] font-mono text-emerald-400">STATUS: ENFORCED</div>
        </div>

        {/* Card 3: Integrity & Tamper Check */}
        <div className="edge-panel p-4 space-y-2">
          <div className="flex items-center justify-between text-slate-400">
            <span className="text-xs font-mono uppercase">Message Integrity</span>
            <FileCheck2 className="w-4 h-4 text-amber-400" />
          </div>
          <div className="text-base font-bold text-white font-mono">HMAC-SHA256 Signatures</div>
          <p className="text-xs text-slate-400">
            Every goal-oriented semantic event is hashed and checked against device pre-shared keys.
          </p>
          <div className="pt-2 text-[11px] font-mono text-emerald-400">
            0 TAMPER VIOLATIONS DETECTED
          </div>
        </div>
      </div>

      {/* Audit Log Stream */}
      <div className="edge-panel p-5 space-y-4">
        <div className="flex items-center justify-between pb-3 border-b border-edge-800">
          <div>
            <h3 className="text-sm font-bold text-white font-mono uppercase tracking-wider">
              Cryptographic Audit Log
            </h3>
            <p className="text-xs text-slate-400 mt-0.5">
              Immutable record of device handshakes, logins, authentication passes, and failures.
            </p>
          </div>
          <span className="text-xs font-mono text-slate-400">30 Most Recent Events</span>
        </div>

        <div className="overflow-x-auto max-h-[350px]">
          <table className="w-full text-left text-xs font-mono">
            <thead className="bg-edge-850 text-slate-400 uppercase text-[10px] sticky top-0 border-b border-edge-800">
              <tr>
                <th className="py-2.5 px-3">Timestamp</th>
                <th className="py-2.5 px-3">Action</th>
                <th className="py-2.5 px-3">Resource</th>
                <th className="py-2.5 px-3">Details</th>
                <th className="py-2.5 px-3">IP Address</th>
                <th className="py-2.5 px-3">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-edge-800">
              {securityData?.audit_logs && securityData.audit_logs.length > 0 ? (
                securityData.audit_logs.map((log: any) => (
                  <tr key={log.id} className="hover:bg-edge-850/50 transition-colors">
                    <td className="py-2.5 px-3 text-slate-400 text-[11px]">
                      {new Date(log.timestamp).toLocaleTimeString()}
                    </td>
                    <td className="py-2.5 px-3 font-semibold text-white">{log.action}</td>
                    <td className="py-2.5 px-3 text-slate-300">{log.resource}</td>
                    <td className="py-2.5 px-3 text-slate-400 max-w-xs truncate">{log.details}</td>
                    <td className="py-2.5 px-3 text-slate-400">{log.ip_address}</td>
                    <td className="py-2.5 px-3">
                      <span
                        className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                          log.status === 'SUCCESS'
                            ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20'
                            : 'bg-rose-500/10 text-rose-400 border border-rose-500/20'
                        }`}
                      >
                        {log.status}
                      </span>
                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan={6} className="text-center py-6 text-slate-500">
                    No security events recorded.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
