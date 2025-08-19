// frontend/src/components/Alerts.jsx

import React, { useState, useEffect } from 'react';

// Base URL for the Flask API
const API_URL = 'http://localhost:5000';

const Alerts = () => {
  const [alerts, setAlerts] = useState([]);
  const [error, setError] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const fetchAlerts = async () => {
    setIsLoading(true);
    try {
      const response = await fetch(`${API_URL}/api/ids-alerts`);
      if (!response.ok) {
        throw new Error('Network response was not ok');
      }
      const data = await response.json();
      // Reverse the array to show the most recent alerts first
      setAlerts((data.alerts || []).reverse());
      setError('');
    } catch (err) {
      setError('Failed to fetch alerts.');
      console.error("Fetch error:", err);
    } finally {
        setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchAlerts(); // Fetch immediately on mount
    const intervalId = setInterval(fetchAlerts, 5000); // Refresh every 5 seconds

    // Cleanup interval on component unmount
    return () => clearInterval(intervalId);
  }, []);

  return (
    <div className="bg-gray-800 rounded-lg shadow-xl p-4 sm:p-6">
      <div className="flex justify-between items-center mb-4">
        <h2 className="text-lg font-semibold text-white">Security Alerts</h2>
        <button
            onClick={fetchAlerts}
            disabled={isLoading}
            className="text-sm text-blue-400 hover:text-blue-300 disabled:text-gray-500"
        >
            {isLoading ? 'Refreshing...' : 'Refresh'}
        </button>
      </div>
      {error && <p className="text-red-400">{error}</p>}
      
      <div className="space-y-3 max-h-96 overflow-y-auto">
        {alerts.length > 0 ? (
          alerts.map((alert, index) => (
            <div key={index} className="bg-red-900/50 border-l-4 border-red-500 p-3 rounded-r-lg">
              <p className="font-semibold text-red-300 text-sm break-words">
                {alert.reason}
              </p>
              <div className="flex justify-between items-center mt-1 text-xs text-gray-400">
                <span>IP: {alert.source_ip}</span>
                <span>{alert.timestamp}</span>
              </div>
            </div>
          ))
        ) : (
          <p className="text-gray-500 text-center py-4">No alerts detected.</p>
        )}
      </div>
    </div>
  );
};

export default Alerts;
