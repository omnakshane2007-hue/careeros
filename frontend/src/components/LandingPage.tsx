// CareerOS — Landing Page (Light Green Theme)

import { motion } from 'framer-motion';
import { ArrowRight, Sparkles, Target, Zap, TrendingUp, Award } from 'lucide-react';

interface LandingPageProps {
  onStart: () => void;
}

const features = [
  {
    icon: Sparkles,
    title: 'Gemini 2.5 Intent Engine',
    description: 'Natural language reasoning dynamically understands complex queries and builds persistent multi-turn profiles.',
  },
  {
    icon: Target,
    title: 'Grounded Career Matching',
    description: 'Evaluates your skills against 28 verified industry career pathways grounded in real-world curricula.',
  },
  {
    icon: Zap,
    title: 'Multi-Agent Transparency',
    description: 'Inspect live reasoning steps in real-time across intake, profiling, skill-gap analysis, and course design.',
  },
  {
    icon: TrendingUp,
    title: 'Adaptive Refinement',
    description: 'Push back anytime on constraints (budget, timeline, coding intensity) to immediately re-rank recommendations.',
  },
];

export default function LandingPage({ onStart }: LandingPageProps) {
  return (
    <div className="min-h-screen flex flex-col bg-background text-slate-900 font-sans relative selection:bg-emerald-500 selection:text-white">
      {/* Ambient background glows */}
      <div className="absolute top-10 left-1/4 w-[500px] h-[500px] bg-emerald-400/10 rounded-full blur-[140px] pointer-events-none"></div>
      <div className="absolute bottom-10 right-1/4 w-[400px] h-[400px] bg-teal-400/10 rounded-full blur-[120px] pointer-events-none"></div>

      {/* Top Bar */}
      <header className="border-b border-slate-200 bg-white/80 backdrop-blur-xl py-4 px-6 sticky top-0 z-50 shadow-sm">
        <div className="max-w-container-max mx-auto flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-xl bg-emerald-100 border border-emerald-300 flex items-center justify-center text-primary shadow-sm">
              <span className="material-symbols-outlined text-[22px]">psychology</span>
            </div>
            <div className="flex flex-col">
              <span className="font-headline font-bold text-xl text-slate-900 tracking-tight leading-none">CareerOS</span>
              <span className="font-mono text-[10px] text-slate-500 font-semibold">Intelligence Platform</span>
            </div>
          </div>

          <div className="flex items-center gap-2.5 px-3 py-1 rounded-full bg-emerald-50 border border-emerald-200 font-mono text-xs text-emerald-800 font-semibold">
            <div className="w-2 h-2 rounded-full bg-emerald-500 pulse-dot"></div>
            Gemini 2.5 Flash Online
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <main className="flex-1 flex flex-col items-center justify-center px-4 py-20 text-center max-w-4xl mx-auto relative z-10">
        {/* Badge */}
        <motion.div
          initial={{ opacity: 0, y: -8 }}
          animate={{ opacity: 1, y: 0 }}
          className="inline-flex items-center gap-2 px-4 py-1.5 bg-emerald-50 text-emerald-800 rounded-full text-xs font-mono font-bold mb-8 border border-emerald-200 shadow-sm"
        >
          <Award size={14} className="text-primary" />
          Multi-Agent AI Career Counselor
        </motion.div>

        {/* Heading */}
        <motion.h1
          initial={{ opacity: 0, y: 12 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className="text-4xl sm:text-5xl md:text-6xl font-headline font-extrabold tracking-tight text-slate-900 mb-6 leading-tight"
        >
          Transform Ambition into{' '}
          <span className="text-primary">Actionable Pathways</span>
        </motion.h1>

        {/* Subtitle */}
        <motion.p
          initial={{ opacity: 0, y: 12 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
          className="text-lg md:text-xl text-slate-600 max-w-2xl mb-10 leading-relaxed font-normal"
        >
          Ask any career question naturally. Get personalized roadmaps, skill gap analysis, and verified courses grounded in real industry data.
        </motion.p>

        {/* CTA */}
        <motion.div
          initial={{ opacity: 0, y: 12 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3 }}
          className="flex flex-col sm:flex-row items-center gap-4 mb-16"
        >
          <button
            onClick={onStart}
            className="btn-primary text-base px-8 py-4 rounded-xl shadow-btn-glow group"
          >
            Start Career Discovery
            <ArrowRight size={18} className="group-hover:translate-x-1 transition-transform" />
          </button>
          <span className="font-mono text-xs text-slate-500 font-semibold">Instant AI Assessment · Free to use</span>
        </motion.div>

        {/* Bento Features Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 w-full text-left">
          {features.map((f, i) => (
            <motion.div
              key={f.title}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.4 + i * 0.1 }}
              className="bg-white p-5 hover:border-emerald-400 transition-all rounded-xl border border-slate-200 shadow-sm hover:shadow-md"
            >
              <div className="w-9 h-9 rounded-lg bg-emerald-50 border border-emerald-200 flex items-center justify-center text-primary mb-3">
                <f.icon size={18} />
              </div>
              <h3 className="font-headline font-bold text-sm text-slate-900 mb-1.5">{f.title}</h3>
              <p className="text-xs text-slate-600 leading-relaxed">{f.description}</p>
            </motion.div>
          ))}
        </div>
      </main>

      {/* Footer */}
      <footer className="border-t border-slate-200 py-4 px-6 text-center font-mono text-xs text-slate-500 bg-white">
        CareerOS · Built with Google Gemini 2.5 & Multi-Agent Architecture
      </footer>
    </div>
  );
}
