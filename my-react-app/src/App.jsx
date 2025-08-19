// frontend/src/App.jsx
import './index.css'
import React, { useState } from 'react';
import PingMonitor from './components/PingMonitor';
import Traceroute from './components/Traceroute';
import SystemStats from './components/SystemStats';
import Alerts from './components/Alerts';
import PortScanner from './components/PortScanner';

// A simple header component
const Header = () => (
  <header className="bg-gray-800 text-white shadow-lg">
    <div className="container mx-auto px-6 py-4">
      <h1 className="text-2xl font-bold">🛡️ NetSecure Dashboard</h1>
      <p className="text-sm text-gray-400">Real-time Network Monitoring & Security</p>
    </div>
  </header>
);

// A simple footer component
const Footer = () => (
    <footer className="bg-gray-800 text-white mt-auto">
        <div className="container mx-auto px-6 py-3 text-center text-sm text-gray-400">
            <p>NetSecure Dashboard &copy; 2024. Built with React & Flask.</p>
        </div>
    </footer>
);


function App() {
  // Central state for the target IP/host, shared across components
  const [target, setTarget] = useState('8.8.8.8');

  return (
    <div className="min-h-screen bg-gray-900 text-gray-200 font-sans flex flex-col">
      <Header />

      <main className="container mx-auto p-4 sm:p-6 lg:p-8 flex-grow">
        {/* --- Global Target Input --- */}
        <div className="bg-gray-800 rounded-lg shadow-xl p-4 mb-6">
          <label htmlFor="target-ip" className="block text-sm font-medium text-gray-400 mb-2">
            Set Target IP or Hostname
          </label>
          <input
            id="target-ip"
            type="text"
            value={target}
            onChange={(e) => setTarget(e.target.value)}
            className="w-full bg-gray-700 border border-gray-600 rounded-md px-3 py-2 text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-500 transition"
            placeholder="e.g., 8.8.8.8 or google.com"
          />
        </div>

        {/* --- Main Dashboard Grid --- */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          
          {/* --- Column 1: Core Tools --- */}
          <div className="lg:col-span-2 flex flex-col gap-6">
            <PingMonitor target={target} />
            <Traceroute target={target} />
            <PortScanner target={target} />
          </div>

          {/* --- Column 2: System & Alerts --- */}
          <div className="flex flex-col gap-6">
            <SystemStats />
            <Alerts />
          </div>

        </div>
      </main>
      <Footer />
    </div>
  );
}

export default App;
