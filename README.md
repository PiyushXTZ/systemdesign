# 🛡️ NetSecure Dashboard

**A real-time network monitoring and security dashboard built with a React frontend and a Flask (Python) backend.**

This full-stack application provides a suite of networking tools to monitor latency, trace network routes, scan for open ports, and detect potential intrusions, all while keeping an eye on live system metrics.

---

## ✨ Key Features

* **📈 Real-time Ping Monitor:** Graph live ICMP latency to any target IP or host to monitor network stability and response times.  
* **🗺️ Visual Traceroute:** Execute a traceroute to any destination and view the full network path, including each hop's IP address and details.  
* **🚪 Port Scanner:** Scan a target IP for common open TCP ports to identify active services and potential vulnerabilities.  
* **🚨 Simple Intrusion Detection (IDS):** A basic IDS logs alerts for suspicious activities, such as rapid, repeated requests or aggressive port scans from a single IP.  
* **💻 Live System Metrics:** Monitor the backend server's core vitals in real-time, including CPU usage, RAM utilization, and network bandwidth (bytes sent/received per second).  
* **🌐 Deployment Ready:** Built with a modern stack (Vite + Flask) that is easy to containerize and deploy on cloud platforms like Render, Railway, or Heroku.

---

## 🛠️ Tech Stack

| Area             | Technology                                                               |
| ---------------- | ------------------------------------------------------------------------- |
| **Frontend**     | **React** (with Vite), **Chart.js** (for graphing), CSS Modules          |
| **Backend**      | **Python 3**, **Flask** (for the REST API), Flask-CORS                   |
| **Core Libraries** | `psutil` (for system metrics), `subprocess` (for network commands)      |
| **Testing**      | `unittest` (Python backend testing)                                      |

---


## 🚀 Getting Started

Follow these instructions to get the project running on your local machine.

### Prerequisites

* Python 3.8+  
* Node.js 16+ and npm  
* `ping` and `traceroute` (`tracert` on Windows) command-line tools available in your system's PATH.

