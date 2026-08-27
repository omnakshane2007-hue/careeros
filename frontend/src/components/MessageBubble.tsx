// CareerOS — Message Bubble (Light Green Theme)

import { motion } from 'framer-motion';
import { User, Loader2 } from 'lucide-react';
import type { UIMessage } from '../hooks/useCareerOS';

interface MessageBubbleProps {
  message: UIMessage;
}

function MarkdownText({ content }: { content: string }) {
  const lines = content.split('\n');
  const elements: React.ReactNode[] = [];

  lines.forEach((line, lineIdx) => {
    if (line.startsWith('- ') || line.startsWith('• ')) {
      elements.push(
        <div key={lineIdx} className="flex items-start gap-2 my-1 text-sm text-slate-800">
          <span className="text-primary mt-1 flex-shrink-0 font-bold">•</span>
          <span>{parseBold(line.slice(2))}</span>
        </div>
      );
    } else if (line.trim() === '') {
      elements.push(<div key={lineIdx} className="h-2" />);
    } else {
      elements.push(
        <p key={lineIdx} className="my-1 text-sm leading-relaxed text-slate-800">
          {parseBold(line)}
        </p>
      );
    }
  });

  return <div>{elements}</div>;
}

function parseBold(text: string): React.ReactNode[] {
  const parts = text.split(/(\*\*[^*]+\*\*)/g);
  return parts.map((part, i) => {
    if (part.startsWith('**') && part.endsWith('**')) {
      return (
        <strong key={i} className="font-semibold text-slate-900">
          {part.slice(2, -2)}
        </strong>
      );
    }
    return part;
  });
}

export default function MessageBubble({ message }: MessageBubbleProps) {
  const isUser = message.role === 'user';

  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.2 }}
      className={`flex items-start gap-3.5 ${isUser ? 'flex-row-reverse' : 'flex-row'}`}
    >
      {/* Avatar */}
      <div
        className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center mt-0.5 border shadow-sm ${
          isUser
            ? 'bg-primary border-primary text-white'
            : 'bg-primary-dim border-emerald-200 text-primary relative'
        }`}
      >
        {isUser ? (
          <User size={15} />
        ) : (
          <>
            <span className="material-symbols-outlined text-[18px] text-primary">psychology</span>
            <span className="absolute -bottom-0.5 -right-0.5 w-2.5 h-2.5 bg-secondary rounded-full border-2 border-white"></span>
          </>
        )}
      </div>

      {/* Bubble Container */}
      <div className="flex-1 max-w-[85%] md:max-w-[78%]">
        {/* Name & Time */}
        <div className={`flex items-center gap-2 mb-1 ${isUser ? 'justify-end' : 'justify-start'}`}>
          <span className="text-xs font-semibold text-slate-900">
            {isUser ? 'You' : 'CareerOS Intelligence'}
          </span>
          <span className="text-[10px] font-mono text-slate-500">
            {message.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
          </span>
        </div>

        {/* Bubble */}
        <div
          className={`p-4 rounded-2xl shadow-sm ${
            isUser
              ? 'bg-primary text-white rounded-tr-sm'
              : 'bg-white border border-slate-200 text-slate-800 rounded-tl-sm'
          }`}
        >
          {message.isLoading ? (
            <div className="flex items-center gap-2 py-1 text-primary">
              <Loader2 size={15} className="animate-spin text-primary" />
              <span className="text-xs font-mono font-medium">Gemini 2.5 is analyzing with AI agents...</span>
            </div>
          ) : isUser ? (
            <p className="text-sm leading-relaxed text-white font-medium">{message.content}</p>
          ) : (
            <MarkdownText content={message.content} />
          )}
        </div>
      </div>
    </motion.div>
  );
}
