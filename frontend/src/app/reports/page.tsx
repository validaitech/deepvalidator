"use client";

import Sidebar from "@/components/Sidebar";
import Footer from "@/components/Footer";

export default function ReportsPage() {
  return (
    <div className="flex">
      <Sidebar />
      <main className="flex-1 ml-64 min-h-screen bg-gray-100">
        
        <div className="mx-auto max-w-7xl px-6 pt-24 pb-10">
          <h1 className="text-3xl font-bold mb-6">Reports</h1>

          <div className="card p-6">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-xl font-semibold">Available Reports</h2>
              <button className="btn-primary">+ Generate Report</button>
            </div>
            <ul className="space-y-2">
              <li className="flex justify-between items-center border-b py-2">
                <span>📊 Test Summary Report - Sept 2025</span>
                <button className="text-indigo-600 hover:underline">Download</button>
              </li>
              <li className="flex justify-between items-center border-b py-2">
                <span>📑 RAG Validator Report - Sept 2025</span>
                <button className="text-indigo-600 hover:underline">Download</button>
              </li>
              {/* TODO: map real reports here */}
            </ul>
          </div>
        </div>
        <Footer />
      </main>
    </div>
  );
}
