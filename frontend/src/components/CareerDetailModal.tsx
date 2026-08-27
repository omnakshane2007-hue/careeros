// CareerOS — Career Detail Modal (Light Green Theme)

import { motion, AnimatePresence } from 'framer-motion';
import {
  X, CheckCircle, AlertTriangle, BookOpen, ExternalLink, Briefcase,
  Target, TrendingUp, Clock
} from 'lucide-react';
import type { CareerRecommendation } from '../types';
import ScoreRing from './ScoreRing';

interface CareerDetailModalProps {
  career: CareerRecommendation | null;
  rank: number;
  onClose: () => void;
}

export default function CareerDetailModal({ career, rank, onClose }: CareerDetailModalProps) {
  if (!career) return null;

  return (
    <AnimatePresence>
      <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
        {/* Backdrop */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          onClick={onClose}
          className="absolute inset-0 bg-slate-900/50 backdrop-blur-sm"
        />

        {/* Modal Content */}
        <motion.div
          initial={{ opacity: 0, scale: 0.96, y: 16 }}
          animate={{ opacity: 1, scale: 1, y: 0 }}
          exit={{ opacity: 0, scale: 0.96, y: 16 }}
          transition={{ duration: 0.25 }}
          className="relative bg-white border border-slate-200 rounded-2xl w-full max-w-2xl max-h-[88vh] overflow-hidden flex flex-col shadow-2xl z-10 text-slate-800"
        >
          {/* Modal Header */}
          <div className="flex items-start justify-between p-6 border-b border-slate-100 bg-slate-50/80">
            <div className="flex items-center gap-4">
              <ScoreRing score={career.compatibility_score} size={64} strokeWidth={5} />
              <div>
                <div className="flex items-center gap-2 mb-1">
                  <span className="badge-fit-high">
                    <CheckCircle size={12} />
                    #{rank} Career Blueprint
                  </span>
                  <span className="text-xs font-mono font-semibold text-slate-500">
                    · {career.coding_intensity.toUpperCase()} Coding
                  </span>
                </div>
                <h2 className="text-xl font-headline font-bold text-slate-900">{career.career_name}</h2>
                <p className="text-xs text-slate-600 mt-0.5">{career.description}</p>
              </div>
            </div>

            <button
              onClick={onClose}
              className="w-8 h-8 rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-600 hover:text-slate-900 flex items-center justify-center transition-colors"
              aria-label="Close modal"
            >
              <X size={18} />
            </button>
          </div>

          {/* Modal Body */}
          <div className="flex-1 overflow-y-auto p-6 space-y-6">
            {/* Strategic Fit */}
            <div className="bg-emerald-50/50 border border-emerald-200 rounded-xl p-4">
              <h3 className="flex items-center gap-2 text-xs font-mono font-bold uppercase tracking-wider text-emerald-800 mb-2">
                <Target size={14} />
                Strategic Career Fit
              </h3>
              <p className="text-sm text-slate-800 leading-relaxed">{career.why_matches}</p>
            </div>

            {/* Skills Alignment Matrix */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div className="bg-slate-50 border border-slate-200 rounded-xl p-4">
                <h4 className="flex items-center gap-1.5 text-xs font-mono font-bold uppercase tracking-wider text-emerald-700 mb-2.5">
                  <CheckCircle size={14} />
                  Your Matched Skills
                </h4>
                <div className="flex flex-wrap gap-1.5">
                  {career.matched_skills.map(skill => (
                    <span
                      key={skill}
                      className="px-2.5 py-1 bg-emerald-100 text-emerald-800 border border-emerald-200 rounded-lg text-xs font-semibold"
                    >
                      {skill}
                    </span>
                  ))}
                </div>
              </div>

              <div className="bg-slate-50 border border-slate-200 rounded-xl p-4">
                <h4 className="flex items-center gap-1.5 text-xs font-mono font-bold uppercase tracking-wider text-amber-700 mb-2.5">
                  <AlertTriangle size={14} />
                  Key Skills to Develop
                </h4>
                <div className="flex flex-wrap gap-1.5">
                  {career.skill_gaps.map(skill => (
                    <span
                      key={skill}
                      className="px-2.5 py-1 bg-amber-100 text-amber-800 border border-amber-200 rounded-lg text-xs font-semibold"
                    >
                      {skill}
                    </span>
                  ))}
                </div>
              </div>
            </div>

            {/* Entry Roles & Timeline */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div className="bg-slate-50 rounded-xl p-4 border border-slate-200">
                <h4 className="flex items-center gap-1.5 text-xs font-mono font-bold uppercase tracking-wider text-slate-600 mb-2">
                  <Briefcase size={14} />
                  Target Entry Roles
                </h4>
                <ul className="space-y-1.5">
                  {career.entry_level_roles.map(role => (
                    <li key={role} className="flex items-center gap-2 text-xs text-slate-800 font-medium">
                      <TrendingUp size={12} className="text-primary flex-shrink-0" />
                      <span>{role}</span>
                    </li>
                  ))}
                </ul>
              </div>

              <div className="bg-slate-50 rounded-xl p-4 border border-slate-200 flex flex-col justify-center">
                <h4 className="flex items-center gap-1.5 text-xs font-mono font-bold uppercase tracking-wider text-slate-600 mb-1">
                  <Clock size={14} />
                  Learning Timeline
                </h4>
                <p className="text-base font-bold text-slate-900">{career.time_estimate || '3-6 Months'}</p>
                <p className="text-xs text-slate-500 mt-1">Dedicated self-paced learning</p>
              </div>
            </div>

            {/* Curated Courses & Certifications */}
            <div>
              <h3 className="flex items-center gap-2 text-xs font-mono font-bold uppercase tracking-wider text-slate-900 mb-3">
                <BookOpen size={14} className="text-primary" />
                Verified Courses & Certifications
              </h3>

              <div className="space-y-3">
                {career.recommended_courses.map((course, i) => (
                  <div
                    key={course.name || i}
                    className="p-4 rounded-xl border border-slate-200 bg-white hover:border-emerald-400 transition-colors flex flex-col sm:flex-row sm:items-center justify-between gap-3 shadow-sm"
                  >
                    <div>
                      <div className="flex items-center gap-2">
                        <span className="text-sm font-bold text-slate-900">{course.name}</span>
                        <span className="text-[10px] font-mono uppercase font-bold bg-slate-100 text-slate-700 px-2 py-0.5 rounded border border-slate-200">
                          {course.type}
                        </span>
                      </div>
                      <p className="text-xs text-slate-500 mt-0.5">{course.provider}</p>
                      {course.relevance_reason && (
                        <p className="text-xs text-slate-600 mt-1">{course.relevance_reason}</p>
                      )}
                    </div>

                    <div className="flex items-center gap-3 self-end sm:self-center">
                      <span className="text-xs font-bold font-mono text-emerald-600">
                        {course.cost_category === 'free' ? 'FREE' : course.approximate_cost}
                      </span>
                      {course.url && (
                        <a
                          href={course.url}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="btn-primary text-xs py-1.5 px-3.5 shadow-sm"
                        >
                          Enroll
                          <ExternalLink size={12} />
                        </a>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </motion.div>
      </div>
    </AnimatePresence>
  );
}
