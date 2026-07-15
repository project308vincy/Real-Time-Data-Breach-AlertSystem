import React, { useEffect, useState } from 'react';
import ReactDOM from 'react-dom/client';
import Dashboard from './pages/Dashboard';
import AuthPage from './pages/AuthPage';
import './index.css';

const SESSION_KEY = 'breach_alert_session';

const AppShell = () => {
  const [user, setUser] = useState(null);
  const [isReady, setIsReady] = useState(false);

  useEffect(() => {
    try {
      const savedSession = localStorage.getItem(SESSION_KEY);
      if (savedSession) {
        setUser(JSON.parse(savedSession));
      }
    } catch (error) {
      console.error('Failed to restore session', error);
    } finally {
      setIsReady(true);
    }
  }, []);

  if (!isReady) {
    return <div className="min-h-screen bg-gray-900 text-white flex items-center justify-center">Loading...</div>;
  }

  if (!user) {
    return <AuthPage onAuthenticated={setUser} />;
  }

  return <Dashboard user={user} onLogout={() => {
    localStorage.removeItem(SESSION_KEY);
    setUser(null);
  }} />;
};

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <AppShell />
  </React.StrictMode>
);
