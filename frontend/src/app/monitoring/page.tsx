"use client";

import Sidebar from "@/components/Sidebar";
import Footer from "@/components/Footer";

export default function MonitoringPage() {
  return (
    <div className="flex">
      <Sidebar />
      <main className="flex-1 ml-64 min-h-screen bg-gray-100">
       
        <div className="mx-auto max-w-7xl px-6 pt-24 pb-10">
          <h1 className="text-3xl font-bold mb-6">Monitoring</h1>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="card p-6">
              <h2 className="text-xl font-semibold mb-4">System Health</h2>
              <p className="text-sm text-gray-600">✅ All services running normally</p>
            </div>

            <div className="card p-6">
              <h2 className="text-xl font-semibold mb-4">Metrics Overview</h2>
              <ul className="space-y-2">
                <li>🟢 CPU Usage: 32%</li>
                <li>🟢 Memory Usage: 65%</li>
                <li>🟢 DB Connections: Healthy</li>
              </ul>
            </div>
          </div>

          <div className="card p-6 mt-6">
            <h2 className="text-xl font-semibold mb-4">Alerts</h2>
            <p className="text-sm text-gray-600">No active alerts 🎉</p>
          </div>
        </div>
        <Footer />
      </main>
    </div>
  );
}
