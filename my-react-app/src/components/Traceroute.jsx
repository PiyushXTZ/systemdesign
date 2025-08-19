// frontend/src/components/Traceroute.jsx

import React, { useState } from 'react';

// Base URL for the Flask API
const API_URL = 'http://localhost:5000';

const Traceroute = ({ target }) => {
  const [hops, setHops] = useState([]);
  const [error, setError] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const handleTraceroute = async () => {
    if (!target) {
      setError('Please provide a target host.');
      return;
    }
    setError('');
    setIsLoading(true);
    setHops([]); // Clear previous results

    try {
      const response = await fetch(`${API_URL}/api/traceroute`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ target }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || `HTTP error! status: ${response.status}`);
      }

      setHops(data.hops || []);
    } catch (err) {
      setError(err.message);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="bg-gray-800 rounded-lg shadow-xl p-4 sm:p-6">
      <div className="flex justify-between items-center mb-4">
        <h2 className="text-lg font-semibold text-white">Traceroute Tool</h2>
        <button
          onClick={handleTraceroute}
          disabled={isLoading || !target}
          className="px-4 py-2 text-sm font-medium rounded-md bg-blue-600 hover:bg-blue-700 text-white disabled:bg-gray-500 disabled:cursor-not-allowed transition-colors"
        >
          {isLoading ? 'Tracing...' : `Trace Route to ${target}`}
        </button>
      </div>

      {error && <p className="text-red-400 mb-4 break-words">Error: {error}</p>}
      
      <div className="overflow-x-auto max-h-80">
        <table className="w-full text-sm text-left text-gray-400">
          <thead className="text-xs text-gray-300 uppercase bg-gray-700 sticky top-0">
            <tr>
              <th scope="col" className="px-4 py-3">Hop</th>
              <th scope="col" className="px-4 py-3">IP Address</th>
              <th scope="col" className="px-4 py-3">Details</th>
            </tr>
          </thead>
          <tbody>
            {isLoading && (
              <tr>
                <td colSpan="3" className="text-center px-4 py-4">
                  <div className="animate-pulse">Running traceroute, this may take a minute...</div>
                </td>
              </tr>
            )}
            {!isLoading && hops.length === 0 && !error && (
                <tr>
                    <td colSpan="3" className="text-center px-4 py-4 text-gray-500">
                        No traceroute data to display.
                    </td>
                </tr>
            )}
            {hops.map((hop) => (
              <tr key={hop.hop} className="border-b border-gray-700 hover:bg-gray-600">
                <td className="px-4 py-3 font-medium text-white">{hop.hop}</td>
                <td className="px-4 py-3 font-mono">{hop.ip}</td>
                <td className="px-4 py-3 font-mono text-xs">{hop.details}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default Traceroute;
