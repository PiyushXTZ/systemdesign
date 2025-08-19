// frontend/src/components/PortScanner.jsx

import React, { useState } from 'react';

// Base URL for the Flask API
const API_URL = 'http://localhost:5000';

// A list of common ports to scan by default
const COMMON_PORTS = [21, 22, 23, 25, 53, 80, 110, 143, 443, 465, 587, 993, 995, 3306, 3389, 5432, 5900, 8080, 8443];

const PortScanner = ({ target }) => {
  const [openPorts, setOpenPorts] = useState([]);
  const [error, setError] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [portsToScan, setPortsToScan] = useState(COMMON_PORTS.join(', '));

  const handleScan = async () => {
    if (!target) {
      setError('Please provide a target IP.');
      return;
    }
    
    // Basic validation for the ports input
    const portsArray = portsToScan.split(',').map(p => parseInt(p.trim())).filter(p => !isNaN(p) && p > 0 && p <= 65535);

    if (portsArray.length === 0) {
        setError('Please enter a valid, comma-separated list of ports.');
        return;
    }

    setError('');
    setIsLoading(true);
    setOpenPorts([]); // Clear previous results

    try {
      const response = await fetch(`${API_URL}/api/port-scan`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ target, ports: portsArray }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || `HTTP error! status: ${response.status}`);
      }

      setOpenPorts(data.open_ports || []);
    } catch (err) {
      setError(err.message);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="bg-gray-800 rounded-lg shadow-xl p-4 sm:p-6">
      <div className="flex flex-col sm:flex-row justify-between sm:items-center mb-4 gap-4">
        <h2 className="text-lg font-semibold text-white">Port Scanner</h2>
        <button
          onClick={handleScan}
          disabled={isLoading || !target}
          className="px-4 py-2 text-sm font-medium rounded-md bg-indigo-600 hover:bg-indigo-700 text-white disabled:bg-gray-500 disabled:cursor-not-allowed transition-colors"
        >
          {isLoading ? 'Scanning...' : `Scan Ports on ${target}`}
        </button>
      </div>
      
      <div className="mb-4">
        <label htmlFor="ports-input" className="block text-sm font-medium text-gray-400 mb-2">
            Ports to scan (comma-separated)
        </label>
        <input
            id="ports-input"
            type="text"
            value={portsToScan}
            onChange={(e) => setPortsToScan(e.target.value)}
            className="w-full bg-gray-700 border border-gray-600 rounded-md px-3 py-2 text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-indigo-500 transition"
            placeholder="e.g., 80, 443, 8080"
            disabled={isLoading}
        />
      </div>

      {error && <p className="text-red-400 mb-4 break-words">Error: {error}</p>}
      
      <div>
        <h3 className="text-md font-semibold text-gray-300 mb-2">Scan Results:</h3>
        {isLoading ? (
            <p className="text-blue-400 animate-pulse">Scanning in progress...</p>
        ) : (
            openPorts.length > 0 ? (
                <div className="flex flex-wrap gap-2">
                    {openPorts.map(port => (
                        <span key={port} className="px-3 py-1 text-sm font-medium bg-green-800 text-green-200 rounded-full">
                            {port}
                        </span>
                    ))}
                </div>
            ) : (
                <p className="text-gray-500">No open ports found or scan not yet run.</p>
            )
        )}
      </div>
    </div>
  );
};

export default PortScanner;
