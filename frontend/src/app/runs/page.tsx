"use client";

import Sidebar from "@/components/Sidebar";

import Footer from "@/components/Footer";

export default function RunsPage() {
  return (
    <div className="flex">
      <Sidebar />
      <main className="flex-1 ml-64 min-h-screen bg-gray-100">
        
        <div className="mx-auto max-w-7xl px-6 pt-24 pb-10">
          <h1 className="text-3xl font-bold mb-6">Test Runs</h1>

          <div className="card p-6">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-xl font-semibold">All Test Runs</h2>
              <button className="btn-primary">+ Start Test</button>
            </div>
            <table className="w-full text-left">
              <thead>
                <tr className="border-b">
                  <th className="px-3 py-2">Run ID</th>
                  <th className="px-3 py-2">Project</th>
                  <th className="px-3 py-2">Status</th>
                  <th className="px-3 py-2">Pass Rate</th>
                  <th className="px-3 py-2">Started</th>
                </tr>
              </thead>
              <tbody>
                <tr className="border-b">
                  <td className="px-3 py-2 font-mono">#123</td>
                  <td className="px-3 py-2">Summarizer Agent</td>
                  <td className="px-3 py-2">
                    <span className="bg-green-100 text-green-700 rounded px-2 py-1 text-xs">
                      Passed
                    </span>
                  </td>
                  <td className="px-3 py-2">95%</td>
                  <td className="px-3 py-2">2025-09-07</td>
                </tr>
                {/* TODO: map real runs here */}
              </tbody>
            </table>
          </div>
        </div>
        <Footer />
      </main>
    </div>
  );
}
