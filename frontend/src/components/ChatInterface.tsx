// CareerOS — Main Chat & Career Intelligence Workspace (Light Green Theme)

import { useRef, useEffect, useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  Send, RotateCcw,
  SlidersHorizontal, Lightbulb
} from 'lucide-react';
import MessageBubble from './MessageBubble';
import AgentTracePanel from './AgentTracePanel';
import RecommendationCard from './RecommendationCard';
import CareerDetailModal from './CareerDetailModal';
import type { UIMessage } from '../hooks/useCareerOS';
import type { CareerRecommendation, TraceStep } from '../types';

interface ChatInterfaceProps {
  messages: UIMessage[];
  traceSteps: TraceStep[];
  recommendations: CareerRecommendation[];
  isLoading: boolean;
  error: string | null;
  provider: string;
  onSendMessage: (message: string) => void;
  onReset: () => void;
}

const suggestedPrompts = [
  "How do I become an ethical hacker?",
  "How to become a doctor?",
  "I like drawing and technology but don't like coding",
  "I know Python and basic Linux",
  "Show cheaper or free courses",
  "I only have 5 hours per week",
];

export default function ChatInterface({
  messages,
  traceSteps,
  recommendations,
  isLoading,
  error,
  provider,
  onSendMessage,
  onReset,
}: ChatInterfaceProps) {
  const [input, setInput] = useState('');
  const [selectedCareer, setSelectedCareer] = useState<{ career: CareerRecommendation; rank: number } | null>(null);
  const [activeTab, setActiveTab] = useState<'coach' | 'career' | 'explore'>('coach');
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);
  const hasRecommendations = recommendations.length > 0;

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isLoading]);

  useEffect(() => {
    inputRef.current?.focus();
  }, []);

  const handleSend = () => {
    const trimmed = input.trim();
    if (!trimmed || isLoading) return;
    onSendMessage(trimmed);
    setInput('');
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="flex h-screen bg-background font-sans text-slate-900 overflow-hidden relative selection:bg-emerald-500 selection:text-white">
      {/* Ambient background glows */}
      <div className="absolute top-20 left-40 w-96 h-96 bg-emerald-500/5 rounded-full blur-[100px] pointer-events-none"></div>
      <div className="absolute bottom-20 right-40 w-80 h-80 bg-teal-500/5 rounded-full blur-[80px] pointer-events-none"></div>

      {/* ── LEFT SIDEBAR NAVIGATION ────────────────────────── */}
      <nav className="hidden md:flex flex-col w-64 h-full bg-white/90 backdrop-blur-xl border-r border-slate-200 py-6 px-5 z-30 flex-shrink-0 shadow-sm">
        {/* Brand Header */}
        <div className="mb-8 flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-emerald-100 border border-emerald-300 flex items-center justify-center text-primary shadow-sm">
            <span className="material-symbols-outlined text-[24px]">psychology</span>
          </div>
          <div>
            <h1 className="font-headline font-bold text-xl text-slate-900 tracking-tight leading-none">CareerOS</h1>
            <p className="font-mono text-[11px] text-emerald-700 flex items-center gap-1.5 mt-1 font-semibold">
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-600 pulse-dot"></span>
              {provider === 'gemini' ? 'Gemini 2.5 Online' : 'AI Active'}
            </p>
          </div>
        </div>

        {/* Navigation Items */}
        <div className="flex-1 flex flex-col gap-1.5">
          <button
            onClick={() => setActiveTab('coach')}
            className={`flex items-center gap-3 px-4 py-3 rounded-xl font-semibold text-sm transition-all text-left ${
              activeTab === 'coach'
                ? 'bg-emerald-50 text-emerald-900 border border-emerald-200 shadow-sm'
                : 'text-slate-600 hover:bg-slate-50 hover:text-slate-900'
            }`}
          >
            <span className="material-symbols-outlined text-[20px] text-primary" style={{ fontVariationSettings: "'FILL' 1" }}>
              psychology
            </span>
            <span>AI Counselor</span>
          </button>

          <button
            onClick={() => setActiveTab('career')}
            className={`flex items-center gap-3 px-4 py-3 rounded-xl font-semibold text-sm transition-all text-left ${
              activeTab === 'career'
                ? 'bg-emerald-50 text-emerald-900 border border-emerald-200 shadow-sm'
                : 'text-slate-600 hover:bg-slate-50 hover:text-slate-900'
            }`}
          >
            <span className="material-symbols-outlined text-[20px] text-primary">work</span>
            <div className="flex items-center justify-between w-full">
              <span>Career Matches</span>
              {hasRecommendations && (
                <span className="text-[10px] font-mono font-bold bg-emerald-100 text-emerald-800 px-2 py-0.5 rounded-full border border-emerald-200">
                  {recommendations.length}
                </span>
              )}
            </div>
          </button>

          <button
            onClick={() => setActiveTab('explore')}
            className={`flex items-center gap-3 px-4 py-3 rounded-xl font-semibold text-sm transition-all text-left ${
              activeTab === 'explore'
                ? 'bg-emerald-50 text-emerald-900 border border-emerald-200 shadow-sm'
                : 'text-slate-600 hover:bg-slate-50 hover:text-slate-900'
            }`}
          >
            <span className="material-symbols-outlined text-[20px] text-primary">library_books</span>
            <span>Knowledge Base</span>
          </button>
        </div>

        {/* Sidebar Footer */}
        <div className="mt-auto pt-5 border-t border-slate-100">
          <button
            onClick={onReset}
            className="w-full py-2.5 px-3 rounded-xl bg-slate-50 hover:bg-slate-100 text-slate-700 hover:text-slate-900 font-mono text-xs flex items-center justify-center gap-2 transition-colors border border-slate-200 font-medium"
          >
            <RotateCcw size={13} />
            <span>Reset Conversation</span>
          </button>
        </div>
      </nav>

      {/* ── MAIN WORKSPACE CONTENT ───────────────────────────────────────── */}
      <div className="flex flex-col flex-1 min-w-0 h-full overflow-hidden">
        {/* Top Header */}
        <header className="bg-white/80 backdrop-blur-md h-16 flex justify-between items-center px-6 border-b border-slate-200 z-20 flex-shrink-0 shadow-sm">
          <div className="flex items-center gap-3 md:hidden">
            <span className="material-symbols-outlined text-primary text-[24px]">psychology</span>
            <span className="font-headline font-bold text-lg text-slate-900">CareerOS</span>
          </div>

          <div className="hidden md:flex items-center gap-2">
            <span className="font-headline font-bold text-sm text-slate-900">AI Career Counseling Session</span>
            <span className="text-xs text-slate-500 font-medium">· Powered by Google Gemini 2.5 Flash</span>
          </div>

          {/* Right Top Actions */}
          <div className="flex items-center gap-4">
            <div className="hidden sm:flex items-center gap-2 px-3 py-1 bg-emerald-50 rounded-full border border-emerald-200 text-xs font-mono text-emerald-800 font-semibold">
              <span className="w-2 h-2 rounded-full bg-emerald-500 pulse-dot"></span>
              Multi-Agent Engine Active
            </div>

            <button
              onClick={onReset}
              title="Reset conversation"
              className="md:hidden p-2 rounded-lg text-slate-600 hover:text-slate-900 hover:bg-slate-100"
            >
              <RotateCcw size={16} />
            </button>

            <div className="w-8 h-8 rounded-full bg-emerald-100 border border-emerald-300 flex items-center justify-center font-bold font-mono text-xs text-emerald-900">
              AI
            </div>
          </div>
        </header>

        {/* Workspace Body: Split Layout */}
        <div className="flex-1 flex overflow-hidden p-4 md:p-6 gap-6 max-w-container-max w-full mx-auto">
          {/* ── Left / Center Column: Chat & Recommendations (65%) ── */}
          <section className="flex-1 flex flex-col h-full bg-white border border-slate-200 rounded-2xl relative z-10 overflow-hidden min-w-0 shadow-sm">
            {/* Session Header */}
            <div className="px-6 py-4 border-b border-slate-100 flex items-center justify-between flex-shrink-0 bg-slate-50/50">
              <div>
                <h2 className="font-headline font-bold text-base text-slate-900">AI Counselor Stream</h2>
                <p className="text-xs text-slate-500 mt-0.5">Focus: Career Strategy & Skill Roadmap</p>
              </div>

              {hasRecommendations && (
                <span className="badge-fit-high">
                  <Lightbulb size={12} />
                  {recommendations.length} Career Matches Grounded
                </span>
              )}
            </div>

            {/* In-stream Top Recommendations Banner (if ready) */}
            <AnimatePresence>
              {hasRecommendations && (
                <motion.div
                  initial={{ opacity: 0, height: 0 }}
                  animate={{ opacity: 1, height: 'auto' }}
                  exit={{ opacity: 0, height: 0 }}
                  className="border-b border-slate-100 bg-emerald-50/20 p-4 flex-shrink-0"
                >
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
                    {recommendations.slice(0, 3).map((career, idx) => (
                      <RecommendationCard
                        key={career.career_id}
                        career={career}
                        rank={idx + 1}
                        onClick={() => setSelectedCareer({ career, rank: idx + 1 })}
                      />
                    ))}
                  </div>
                </motion.div>
              )}
            </AnimatePresence>

            {/* Message Stream */}
            <div className="flex-1 overflow-y-auto p-4 md:p-6 space-y-4 bg-slate-50/30">
              {messages.map(msg => (
                <MessageBubble key={msg.id} message={msg} />
              ))}

              {error && (
                <div className="p-3.5 bg-red-50 border border-red-200 rounded-xl text-xs text-red-800 font-medium">
                  {error}
                </div>
              )}

              <div ref={messagesEndRef} />
            </div>

            {/* Quick Intent Chips */}
            <div className="px-4 py-2.5 bg-slate-50 border-t border-slate-100 overflow-x-auto no-scrollbar flex items-center gap-2 flex-shrink-0">
              <span className="text-[10px] font-mono font-bold uppercase tracking-wider text-slate-500 flex-shrink-0 flex items-center gap-1">
                <SlidersHorizontal size={12} />
                Try asking:
              </span>
              {suggestedPrompts.map(prompt => (
                <button
                  key={prompt}
                  onClick={() => onSendMessage(prompt)}
                  disabled={isLoading}
                  className="whitespace-nowrap px-3 py-1 bg-white hover:bg-emerald-50 hover:border-emerald-300 border border-slate-200 text-slate-700 rounded-full text-xs font-semibold transition-all active:scale-95 disabled:opacity-50 shadow-sm"
                >
                  {prompt}
                </button>
              ))}
            </div>

            {/* Input Box */}
            <div className="p-4 bg-white border-t border-slate-200 flex-shrink-0">
              <div className="relative">
                <textarea
                  ref={inputRef}
                  value={input}
                  onChange={e => setInput(e.target.value)}
                  onKeyDown={handleKeyDown}
                  placeholder="Ask CareerOS anything (e.g. 'how to become a doctor', 'how to be an ethical hacker', 'show free courses')..."
                  rows={1}
                  disabled={isLoading}
                  className="w-full bg-slate-50 border border-slate-300 rounded-xl py-3.5 pl-4 pr-14 text-slate-900 placeholder:text-slate-400 focus:bg-white focus:border-emerald-500 focus:ring-2 focus:ring-emerald-200 outline-none resize-none h-14 overflow-hidden align-middle transition-colors font-body-md text-sm"
                  style={{ height: 'auto', minHeight: '48px', maxHeight: '120px' }}
                  onInput={e => {
                    const el = e.currentTarget;
                    el.style.height = 'auto';
                    el.style.height = Math.min(el.scrollHeight, 120) + 'px';
                  }}
                />
                <button
                  onClick={handleSend}
                  disabled={!input.trim() || isLoading}
                  className="absolute right-2 top-1/2 -translate-y-1/2 w-10 h-10 bg-primary hover:bg-emerald-700 rounded-lg flex items-center justify-center text-white transition-all shadow-btn-glow disabled:opacity-40 disabled:cursor-not-allowed"
                  aria-label="Send message"
                >
                  <Send size={16} />
                </button>
              </div>
            </div>
          </section>

          {/* ── Right Column: CareerOS Intelligence Live Panel (35%) ── */}
          <section className="hidden lg:flex w-80 xl:w-96 flex-shrink-0 h-full flex-col z-10">
            <AgentTracePanel
              traceSteps={traceSteps}
              isLoading={isLoading}
              provider={provider}
            />
          </section>
        </div>
      </div>

      {/* Career Detail Modal */}
      {selectedCareer && (
        <CareerDetailModal
          career={selectedCareer.career}
          rank={selectedCareer.rank}
          onClose={() => setSelectedCareer(null)}
        />
      )}
    </div>
  );
}
