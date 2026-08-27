// CareerOS — Recommendation Card (Light Green Theme)

import { motion } from 'framer-motion';
import { ChevronRight, BookOpen, CheckCircle } from 'lucide-react';
import type { CareerRecommendation } from '../types';
import ScoreRing from './ScoreRing';

interface RecommendationCardProps {
  career: CareerRecommendation;
  rank: number;
  onClick: () => void;
  delay?: number;
}

export default function RecommendationCard({ career, rank, onClick, delay = 0 }: RecommendationCardProps) {
  const isTopMatch = rank === 1;

  return (
    <motion.div
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3, delay }}
      onClick={onClick}
      className="glass-panel-hover rounded-xl p-5 cursor-pointer flex flex-col justify-between group relative overflow-hidden bg-white border border-slate-200"
    >
      <div>
        {/* Header: Score & Match Badge */}
        <div className="flex items-start justify-between gap-3 mb-4">
          <div className="flex items-center gap-3">
            <ScoreRing score={career.compatibility_score} size={52} strokeWidth={4} />
            <div>
              <span className="text-[10px] font-mono font-bold uppercase tracking-wider text-slate-500">
                #{rank} Match
              </span>
              <h3 className="font-bold text-slate-900 text-base group-hover:text-primary transition-colors leading-snug">
                {career.career_name}
              </h3>
            </div>
          </div>

          <span className={isTopMatch ? 'badge-fit-high' : 'badge-fit-med'}>
            <CheckCircle size={12} />
            {isTopMatch ? 'Strong fit' : 'Good fit'}
          </span>
        </div>

        {/* Why it matches */}
        <p className="text-xs text-slate-600 leading-relaxed mb-4 line-clamp-2">
          {career.why_matches}
        </p>

        {/* Skills Section */}
        <div className="space-y-2 mb-4">
          {/* Matched Skills */}
          {career.matched_skills.length > 0 && (
            <div>
              <p className="text-[10px] font-mono font-bold uppercase tracking-wider text-slate-500 mb-1.5">
                Matched Skills
              </p>
              <div className="flex flex-wrap gap-1.5">
                {career.matched_skills.slice(0, 3).map(skill => (
                  <span
                    key={skill}
                    className="px-2 py-0.5 rounded-md bg-emerald-50 border border-emerald-200 text-xs text-emerald-800 font-semibold"
                  >
                    {skill}
                  </span>
                ))}
                {career.matched_skills.length > 3 && (
                  <span className="text-xs font-mono text-slate-500 font-medium self-center">
                    +{career.matched_skills.length - 3}
                  </span>
                )}
              </div>
            </div>
          )}

          {/* Gaps to learn */}
          {career.skill_gaps.length > 0 && (
            <div>
              <p className="text-[10px] font-mono font-bold uppercase tracking-wider text-slate-500 mb-1.5">
                Key Skills to Develop
              </p>
              <div className="flex flex-wrap gap-1.5">
                {career.skill_gaps.slice(0, 3).map(skill => (
                  <span
                    key={skill}
                    className="px-2 py-0.5 rounded-md bg-amber-50 border border-dashed border-amber-200 text-xs text-amber-800 font-medium"
                  >
                    {skill}
                  </span>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Top Resource Preview */}
        {career.recommended_courses.length > 0 && (
          <div className="bg-slate-50 rounded-xl p-3 mb-3 border border-slate-200 flex items-center justify-between">
            <div className="flex items-center gap-2.5 min-w-0">
              <BookOpen size={14} className="text-primary flex-shrink-0" />
              <div className="truncate">
                <p className="text-xs font-semibold text-slate-900 truncate">
                  {career.recommended_courses[0].name}
                </p>
                <p className="text-[10px] text-slate-500 font-mono">
                  {career.recommended_courses[0].provider}
                </p>
              </div>
            </div>
            <span className="text-xs font-bold font-mono text-emerald-600 ml-2 flex-shrink-0">
              {career.recommended_courses[0].cost_category === 'free' ? 'FREE' : career.recommended_courses[0].approximate_cost}
            </span>
          </div>
        )}
      </div>

      {/* Card Footer */}
      <div className="pt-2.5 border-t border-slate-100 flex items-center justify-between mt-auto">
        <span className="text-xs text-slate-500 font-medium">
          {career.entry_level_roles[0] ? career.entry_level_roles[0] : 'Career Roadmap'}
        </span>
        <div className="flex items-center gap-1 text-xs font-semibold text-primary group-hover:text-emerald-700 transition-colors">
          View Blueprint
          <ChevronRight size={14} className="group-hover:translate-x-0.5 transition-transform" />
        </div>
      </div>
    </motion.div>
  );
}
