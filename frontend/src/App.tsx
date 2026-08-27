// CareerOS — Main App

import { AnimatePresence, motion } from 'framer-motion';
import LandingPage from './components/LandingPage';
import ChatInterface from './components/ChatInterface';
import { useCareerOS } from './hooks/useCareerOS';

function App() {
  const {
    stage,
    messages,
    traceSteps,
    recommendations,
    isLoading,
    error,
    provider,
    startSession,
    sendMessage,
    resetSession,
  } = useCareerOS();

  return (
    <div className="min-h-screen bg-surface-0">
      <AnimatePresence mode="wait">
        {stage === 'landing' ? (
          <motion.div
            key="landing"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.3 }}
          >
            <LandingPage onStart={startSession} />
          </motion.div>
        ) : (
          <motion.div
            key="chat"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.3 }}
            className="h-screen"
          >
            <ChatInterface
              messages={messages}
              traceSteps={traceSteps}
              recommendations={recommendations}
              isLoading={isLoading}
              error={error}
              provider={provider}
              onSendMessage={sendMessage}
              onReset={resetSession}
            />
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}

export default App;
