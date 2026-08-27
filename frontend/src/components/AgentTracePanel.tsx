// CareerOS — Agent Trace Panel (Light Green Theme)

import { motion } from 'framer-motion';
import { CheckCircle2, Loader2, Brain, Zap, BookOpen, Sparkles, RefreshCw, AlertCircle, Circle } from 'lucide-react';
import type { TraceStep } from '../types';

interface AgentTracePanelProps {
  traceSteps: TraceStep[];
  isLoading: boolean;
  provider: string;
}

const agentIcons: Record<string, React.ElementType> = {
  'Intake Agent': Brain,
  'Profile Analyzer': Sparkles,
  'Career Matcher': Zap,
  'Skill Gap Agent': CheckCircle2,
  'Learning Path Agent': BookOpen,
  'Orchestrator': Sparkles,
  'Refinement Agent': RefreshCw,
};

const agentPipeline = [
  { key: 'intake', agent: 'Intake Agent', label: 'Intent Analysis' },
  { key: 'analyze', agent: 'Profile Analyzer', label: 'Profile State' },
  { key: 'retrieve', agent: 'Career Matcher', label: 'Knowledge Base' },
  { key: 'skill_gap', agent: 'Skill Gap Agent', label: 'Skill Gap Matrix' },
  { key: 'learning', agent: 'Learning Path Agent', label: 'Curriculum Match' },
  { key: 'recommend', agent: 'Orchestrator', label: 'Recommendation Engine' },
];

export default function AgentTracePanel({ traceSteps, isLoading, provider }: AgentTracePanelProps) {
  const hasTrace = traceSteps.length > 0;

  return (
    <div className="flex flex-col h-full bg-white border border-slate-200 rounded-2xl overflow-hidden shadow-sm">
      {/* Header */}
      <div className="p-5 border-b border-slate-100 flex items-center justify-between bg-slate-50/70">
        <div>
          <h3 className="font-headline font-semibold text-base text-slate-900 flex items-center gap-2">
            CareerOS Intelligence
            <span className="px-2 py-0.5 rounded-full bg-emerald-100 text-emerald-800 font-mono text-[10px] border border-emerald-300 flex items-center gap-1">
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-600 pulse-dot"></span>
              Active
            </span>
          </h3>
          <p className="text-xs text-slate-500 mt-0.5">Real-time multi-agent engine</p>
        </div>

        <span className="font-mono text-[10px] bg-emerald-50 text-emerald-700 border border-emerald-200 px-2.5 py-0.5 rounded-full font-semibold">
          {provider === 'gemini' ? '⚡ Gemini 2.5' : 'AI Active'}
        </span>
      </div>

      {/* Multi-Agent Pipeline Status */}
      <div className="px-5 py-3.5 border-b border-slate-100 bg-emerald-50/30">
        <p className="font-mono text-[10px] font-bold uppercase tracking-wider text-slate-500 mb-2">
          Agent Execution Pipeline
        </p>
        <div className="grid grid-cols-2 gap-1.5">
          {agentPipeline.map(item => {
            const executed = traceSteps.some(t => t.step === item.key || t.agent === item.agent);
            const isLatest = traceSteps.length > 0 && traceSteps[traceSteps.length - 1].agent === item.agent;

            return (
              <div
                key={item.key}
                className={`flex items-center gap-1.5 px-2 py-1 rounded-lg text-xs font-mono border transition-colors ${
                  isLatest && isLoading
                    ? 'bg-emerald-100 border-emerald-300 text-emerald-900 font-bold'
                    : executed
                    ? 'bg-white border-slate-200 text-slate-800 font-medium'
                    : 'border-transparent text-slate-400 opacity-60'
                }`}
              >
                {executed ? (
                  <CheckCircle2 size={12} className="text-emerald-600 flex-shrink-0" />
                ) : isLatest && isLoading ? (
                  <Loader2 size={12} className="text-primary animate-spin flex-shrink-0" />
                ) : (
                  <Circle size={10} className="text-slate-300 flex-shrink-0" />
                )}
                <span className="truncate text-[11px]">{item.agent.replace(' Agent', '')}</span>
              </div>
            );
          })}
        </div>
      </div>

      {/* Reasoning Trace Steps */}
      <div className="flex-1 overflow-y-auto p-5 space-y-3 bg-slate-50/30">
        <div className="flex items-center justify-between">
          <p className="font-mono text-[10px] font-bold uppercase tracking-wider text-slate-500">
            Live Reasoning Trace
          </p>
          {isLoading && (
            <span className="text-[10px] font-mono text-primary flex items-center gap-1 font-semibold">
              <Loader2 size={10} className="animate-spin" />
              Reasoning...
            </span>
          )}
        </div>

        {hasTrace ? (
          <div className="space-y-2.5">
            {traceSteps.map((step, idx) => {
              const Icon = agentIcons[step.agent] || Sparkles;
              const isWarning = step.status === 'warning';
              const isActive = step.status === 'active';

              return (
                <motion.div
                  key={`${step.step}-${idx}`}
                  initial={{ opacity: 0, x: -6 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ duration: 0.2 }}
                  className="flex items-start gap-2.5 p-3 rounded-xl bg-white border border-slate-200 shadow-sm"
                >
                  <div
                    className={`w-6 h-6 rounded-lg flex items-center justify-center flex-shrink-0 mt-0.5 ${
                      isWarning
                        ? 'bg-amber-100 text-amber-800 border border-amber-200'
                        : isActive
                        ? 'bg-emerald-100 text-primary border border-emerald-200'
                        : 'bg-slate-100 text-slate-600 border border-slate-200'
                    }`}
                  >
                    {isWarning ? (
                      <AlertCircle size={13} />
                    ) : isActive ? (
                      <Loader2 size={13} className="animate-spin text-primary" />
                    ) : (
                      <Icon size={13} />
                    )}
                  </div>

                  <div className="min-w-0 flex-1">
                    <div className="flex items-center justify-between mb-0.5">
                      <span className="text-xs font-bold text-slate-900 truncate">
                        {step.agent}
                      </span>
                      <span className="font-mono text-[9px] uppercase font-bold text-slate-400">
                        {step.status}
                      </span>
                    </div>
                    <p className="text-xs text-slate-600 leading-relaxed font-normal">
                      {step.message}
                    </p>
                  </div>
                </motion.div>
              );
            })}
          </div>
        ) : (
          <div className="flex flex-col items-center justify-center h-48 text-center text-slate-400">
            <div className="w-10 h-10 rounded-full bg-slate-100 flex items-center justify-center text-primary mb-2 border border-slate-200">
              <Brain size={20} />
            </div>
            <p className="text-xs font-bold text-slate-800">Awaiting Profile Input</p>
            <p className="text-[11px] text-slate-500 max-w-[200px] mt-1 leading-relaxed">
              Start chatting to watch multi-agent intelligence analyze your profile in real-time.
            </p>
          </div>
        )}
      </div>
    </div>
  );
}
