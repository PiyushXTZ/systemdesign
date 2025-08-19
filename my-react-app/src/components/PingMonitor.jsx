// frontend/src/components/PingMonitor.jsx

import React, { useState, useEffect } from 'react';
import { Line } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler,
} from 'chart.js';

// Register Chart.js components we will use
ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler
);

// Base URL for the Flask API
const API_URL = 'http://localhost:5000';

const PingMonitor = ({ target }) => {
  const [latencyData, setLatencyData] = useState([]);
  const [currentLatency, setCurrentLatency] = useState(null);
  const [error, setError] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [isPinging, setIsPinging] = useState(false);

  // Function to perform a single ping
  const performPing = async () => {
    if (!target) {
      setError('Please provide a target IP or hostname.');
      return;
    }
    setError('');
    setIsLoading(true);

    try {
      const response = await fetch(`${API_URL}/api/ping`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ target }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || `HTTP error! status: ${response.status}`);
      }

      setCurrentLatency(data.latency);
      // Keep the last 20 data points for the chart
      setLatencyData(prevData => [...prevData, data.latency].slice(-20));

    } catch (err) {
      setError(err.message);
      setCurrentLatency(null);
    } finally {
      setIsLoading(false);
    }
  };
  
  // Effect to manage the pinging interval
  useEffect(() => {
    let intervalId;
    if (isPinging) {
      performPing(); // Perform an initial ping immediately
      intervalId = setInterval(performPing, 3000); // Ping every 3 seconds
    }
    
    // Cleanup function to clear the interval when the component unmounts
    // or when isPinging becomes false.
    return () => clearInterval(intervalId);
  }, [isPinging, target]); // Rerun effect if isPinging or target changes

  const togglePinging = () => {
    setIsPinging(!isPinging);
    if (isPinging) {
      // If we are stopping, clear the data
      setLatencyData([]);
      setCurrentLatency(null);
      setError('');
    }
  };

  // Chart.js data and options
  const chartData = {
    labels: latencyData.map((_, index) => index + 1),
    datasets: [
      {
        label: 'Latency (ms)',
        data: latencyData,
        borderColor: 'rgb(59, 130, 246)',
        backgroundColor: 'rgba(59, 130, 246, 0.2)',
        fill: true,
        tension: 0.4,
      },
    ],
  };

  const chartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    scales: {
      y: {
        beginAtZero: true,
        ticks: { color: '#9ca3af' },
        grid: { color: '#4b5563' },
      },
      x: {
        ticks: { color: '#9ca3af' },
        grid: { color: '#4b5563' },
      },
    },
    plugins: {
      legend: {
        display: false,
      },
    },
  };

  return (
    <div className="bg-gray-800 rounded-lg shadow-xl p-4 sm:p-6">
      <div className="flex justify-between items-center mb-4">
        <h2 className="text-lg font-semibold text-white">Ping Latency Monitor</h2>
        <button
          onClick={togglePinging}
          disabled={!target}
          className={`px-4 py-2 text-sm font-medium rounded-md transition-colors ${
            isPinging
              ? 'bg-red-600 hover:bg-red-700'
              : 'bg-green-600 hover:bg-green-700'
          } text-white disabled:bg-gray-500 disabled:cursor-not-allowed`}
        >
          {isPinging ? 'Stop Pinging' : 'Start Pinging'}
        </button>
      </div>

      <div className="text-center mb-4">
        {isLoading && <p className="text-blue-400">Pinging...</p>}
        {error && <p className="text-red-400 break-words">Error: {error}</p>}
        {currentLatency !== null && (
          <p className="text-3xl font-bold text-green-400">{currentLatency.toFixed(2)} ms</p>
        )}
         {currentLatency === null && !isLoading && !error && (
            <p className="text-gray-400">Ready to ping {target}</p>
        )}
      </div>

      <div className="h-48 w-full">
        <Line data={chartData} options={chartOptions} />
      </div>
    </div>
  );
};

export default PingMonitor;
