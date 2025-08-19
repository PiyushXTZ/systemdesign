// frontend/src/components/SystemStats.jsx

import React, { useState, useEffect } from 'react';

// Base URL for the Flask API
const API_URL = 'http://localhost:5000';

// A reusable component for displaying a single stat with a progress bar
const StatDisplay = ({ label, value, unit, color }) => {
  const progressColor = value > 85 ? 'bg-red-500' : (color || 'bg-green-500');
  
  return (
    <div>
      <div className="flex justify-between items-center mb-1">
        <span className="text-sm font-medium text-gray-300">{label}</span>
        <span className={`text-sm font-semibold ${value > 85 ? 'text-red-400' : 'text-white'}`}>
            {value.toFixed(2)} {unit}
        </span>
      </div>
      <div className="w-full bg-gray-600 rounded-full h-2.5">
        <div className={`${progressColor} h-2.5 rounded-full transition-all duration-500`} style={{ width: `${value}%` }}></div>
      </div>
    </div>
  );
};

// Helper to format bytes into a more readable format
const formatBytes = (bytes) => {
    if (bytes === 0) return '0 B/s';
    const k = 1024;
    const sizes = ['B/s', 'KB/s', 'MB/s', 'GB/s', 'TB/s'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
};


const SystemStats = () => {
  const [stats, setStats] = useState({
    cpu_percent: 0,
    ram_percent: 0,
    network_stats: { bytes_sent_ps: 0, bytes_recv_ps: 0 },
  });
  const [error, setError] = useState('');

  useEffect(() => {
    const fetchStats = async () => {
      try {
        const response = await fetch(`${API_URL}/api/system-stats`);
        if (!response.ok) {
          throw new Error('Network response was not ok');
        }
        const data = await response.json();
        setStats(data);
        setError(''); // Clear error on successful fetch
      } catch (err) {
        setError('Failed to fetch system stats. Is the backend running?');
        console.error("Fetch error:", err);
      }
    };

    fetchStats(); // Fetch immediately on mount
    const intervalId = setInterval(fetchStats, 2000); // Refresh every 2 seconds

    // Cleanup interval on component unmount
    return () => clearInterval(intervalId);
  }, []);

  return (
    <div className="bg-gray-800 rounded-lg shadow-xl p-4 sm:p-6">
      <h2 className="text-lg font-semibold text-white mb-4">System Metrics</h2>
      {error ? (
        <p className="text-red-400">{error}</p>
      ) : (
        <div className="space-y-4">
          <StatDisplay label="CPU Usage" value={stats.cpu_percent} unit="%" color="bg-cyan-500" />
          <StatDisplay label="RAM Usage" value={stats.ram_percent} unit="%" color="bg-purple-500" />
          
          <div className="pt-2">
             <div className="flex justify-between text-sm text-gray-300">
                <span>⬆️ Sent: {formatBytes(stats.network_stats.bytes_sent_ps)}</span>
                <span>⬇️ Received: {formatBytes(stats.network_stats.bytes_recv_ps)}</span>
             </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default SystemStats;
