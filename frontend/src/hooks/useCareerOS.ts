// CareerOS — Main State Hook

import { useState, useCallback, useRef } from 'react';
import { sendChat, sendRefine } from '../api/client';
import type {
  AppStage,
  CareerRecommendation,
  ConversationMessage,
  TraceStep,
  ChatResponse,
} from '../types';

export interface UIMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
  isLoading?: boolean;
}

export function useCareerOS() {
  const [stage, setStage] = useState<AppStage>('landing');
  const [messages, setMessages] = useState<UIMessage[]>([]);
  const [traceSteps, setTraceSteps] = useState<TraceStep[]>([]);
  const [recommendations, setRecommendations] = useState<CareerRecommendation[]>([]);
  const [profile, setProfile] = useState<Record<string, unknown>>({});
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [provider, setProvider] = useState<string>('gemini');
  const loadingMsgId = useRef<string | null>(null);

  const conversationHistory = useRef<ConversationMessage[]>([]);

  const addMessage = useCallback((role: 'user' | 'assistant', content: string, isLoading = false): string => {
    const id = `msg-${Date.now()}-${Math.random()}`;
    setMessages(prev => [...prev, { id, role, content, timestamp: new Date(), isLoading }]);
    return id;
  }, []);

  const updateMessage = useCallback((id: string, content: string, isLoading = false) => {
    setMessages(prev => prev.map(m => m.id === id ? { ...m, content, isLoading } : m));
  }, []);

  const startSession = useCallback(() => {
    setStage('chat');
    const welcomeContent = `Hi! I'm your AI Career Intelligence System. 👋

I'll help you discover the perfect career path based on your unique interests, skills, and goals.

To get started, tell me a bit about yourself:
- What subjects or topics genuinely interest you?
- What skills do you currently have (technical or non-technical)?
- What's your academic background?
- Any specific goals or constraints I should know about?

Feel free to share as much or as little as you'd like — I'll ask follow-up questions as needed!`;
    addMessage('assistant', welcomeContent);
  }, [addMessage]);

  const sendMessage = useCallback(async (userMessage: string) => {
    if (!userMessage.trim() || isLoading) return;

    setError(null);
    addMessage('user', userMessage);

    // Add history
    conversationHistory.current.push({ role: 'user', content: userMessage });

    // Show loading message
    const loadId = addMessage('assistant', '', true);
    loadingMsgId.current = loadId;

    // Capture BEFORE state resets
    const isRefinement = recommendations.length > 0;

    setIsLoading(true);
    setTraceSteps([]);
    setStage('chat');

    try {
      let response: ChatResponse;

      if (isRefinement) {
        // This is a refinement — route to /refine endpoint
        response = await sendRefine({
          refinement_message: userMessage,
          current_profile: profile,
          current_recommendations: recommendations,
          conversation_history: conversationHistory.current.slice(-10),
        });
      } else {
        response = await sendChat({
          message: userMessage,
          profile: profile,
          conversation_history: conversationHistory.current.slice(-10),
        });
      }

      setProvider(response.provider || 'gemini');
      setTraceSteps(response.trace || []);
      setProfile(response.updated_profile || profile);

      // Remove loading message, add real response
      setMessages(prev => prev.filter(m => m.id !== loadId));

      addMessage('assistant', response.message);
      conversationHistory.current.push({ role: 'assistant', content: response.message });

      if (response.recommendations && response.recommendations.length > 0) {
        setRecommendations(response.recommendations);
        setStage('recommendations');
      }

      if (response.error) {
        setError(response.error);
      }
    } catch (err) {
      const errorMsg = err instanceof Error ? err.message : 'Something went wrong';
      setMessages(prev => prev.filter(m => m.id !== loadId));
      addMessage('assistant', `I encountered an issue: ${errorMsg}\n\nPlease check that the backend is running and your API keys are configured.`);
      setError(errorMsg);
    } finally {
      setIsLoading(false);
      loadingMsgId.current = null;
    }
  }, [isLoading, profile, recommendations, stage, addMessage, updateMessage]);

  const resetSession = useCallback(() => {
    setStage('landing');
    setMessages([]);
    setTraceSteps([]);
    setRecommendations([]);
    setProfile({});
    setError(null);
    conversationHistory.current = [];
  }, []);

  return {
    stage,
    messages,
    traceSteps,
    recommendations,
    profile,
    isLoading,
    error,
    provider,
    startSession,
    sendMessage,
    resetSession,
    setStage,
  };
}
