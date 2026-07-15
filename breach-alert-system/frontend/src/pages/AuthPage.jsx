import React, { useState } from 'react';

const USERS_KEY = 'breach_alert_users';
const SESSION_KEY = 'breach_alert_session';
const ACTIVITY_KEY = 'breach_alert_activity_log';

const logActivity = (user, action) => {
  const existing = JSON.parse(localStorage.getItem(ACTIVITY_KEY) || '[]');
  const entry = {
    id: `${Date.now()}-${user.email}`,
    name: user.name,
    email: user.email,
    action,
    timestamp: new Date().toISOString(),
  };

  localStorage.setItem(ACTIVITY_KEY, JSON.stringify([entry, ...existing].slice(0, 20)));
};

const AuthPage = ({ onAuthenticated }) => {
  const [mode, setMode] = useState('signin');
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');

  const saveSession = (user) => {
    localStorage.setItem(SESSION_KEY, JSON.stringify(user));
    onAuthenticated(user);
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    setError('');

    const storedUsers = JSON.parse(localStorage.getItem(USERS_KEY) || '[]');

    if (mode === 'signup') {
      if (!name.trim() || !email.trim() || !password.trim()) {
        setError('Please enter name, email, and password.');
        return;
      }

      const existingUser = storedUsers.find((user) => user.email.toLowerCase() === email.toLowerCase());
      if (existingUser) {
        setError('An account with this email already exists. Please sign in.');
        return;
      }

      const newUser = {
        id: Date.now(),
        name: name.trim(),
        email: email.trim().toLowerCase(),
        password,
      };

      localStorage.setItem(USERS_KEY, JSON.stringify([...storedUsers, newUser]));
      logActivity(newUser, 'signup');
      saveSession(newUser);
      return;
    }

    const matchedUser = storedUsers.find(
      (user) => user.email.toLowerCase() === email.toLowerCase() && user.password === password
    );

    if (!matchedUser) {
      setError('Invalid email or password. Please create an account first.');
      return;
    }

    logActivity(matchedUser, 'login');
    saveSession(matchedUser);
  };

  return (
    <div className="min-h-screen bg-gray-900 text-white flex items-center justify-center p-6">
      <div className="w-full max-w-md bg-gray-800 rounded-2xl border border-gray-700 shadow-2xl p-8">
        <div className="mb-6 text-center">
          <h1 className="text-3xl font-bold text-blue-400">Breach Alert System</h1>
          <p className="text-gray-400 mt-2">
            {mode === 'signin' ? 'Sign in to continue' : 'Create your account'}
          </p>
        </div>

        <div className="mb-5 flex rounded-lg bg-gray-700 p-1">
          <button
            type="button"
            onClick={() => setMode('signin')}
            className={`flex-1 py-2 rounded-lg text-sm font-semibold transition ${
              mode === 'signin' ? 'bg-blue-600 text-white' : 'text-gray-300'
            }`}
          >
            Sign In
          </button>
          <button
            type="button"
            onClick={() => setMode('signup')}
            className={`flex-1 py-2 rounded-lg text-sm font-semibold transition ${
              mode === 'signup' ? 'bg-blue-600 text-white' : 'text-gray-300'
            }`}
          >
            Sign Up
          </button>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          {mode === 'signup' && (
            <input
              type="text"
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="Full name"
              className="w-full bg-gray-700 border border-gray-600 rounded-lg px-4 py-3 text-white placeholder-gray-400 focus:outline-none focus:border-blue-500"
            />
          )}

          <input
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="Email address"
            className="w-full bg-gray-700 border border-gray-600 rounded-lg px-4 py-3 text-white placeholder-gray-400 focus:outline-none focus:border-blue-500"
            required
          />

          <input
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            placeholder="Password"
            className="w-full bg-gray-700 border border-gray-600 rounded-lg px-4 py-3 text-white placeholder-gray-400 focus:outline-none focus:border-blue-500"
            required
          />

          {error && <div className="text-red-400 text-sm">{error}</div>}

          <button
            type="submit"
            className="w-full bg-blue-600 hover:bg-blue-700 text-white font-semibold py-3 rounded-lg transition-colors"
          >
            {mode === 'signin' ? 'Login' : 'Create Account'}
          </button>
        </form>
      </div>
    </div>
  );
};

export default AuthPage;
