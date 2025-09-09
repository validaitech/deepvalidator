"use client";

import { useState } from "react";
import useSWR from "swr";

import Footer from "@/components/Footer";
import TestMetrics from "@/components/TestMetrics";
import Sidebar from "@/components/Sidebar";
import NewTestModal from "@/components/NewTestModal";

const fetcher = (url: string) => fetch(url).then((r) => r.json());

type DashboardStats = {
  total_projects: number;
  total_test_runs: number;
  average_pass_rate: number;
  average_latency: number;
  recent_activity: {
    id: string | number;
    project_id: string;
    status: string;
    pass_rate: number;
    started_at: string;
  }[];
  metrics_over_time?: { date: string; pass_rate: number; latency: number }[];
};

export default function DashboardPage() {
  const { data, mutate } = useSWR<DashboardStats>(
    "/api/v1/testing/monitoring/dashboard/stats",
    fetcher
  );
  const [isModalOpen, setIsModalOpen] = useState(false);

  const stats: DashboardStats = data || {
    total_projects: 0,
    total_test_runs: 0,
    average_pass_rate: 0,
    average_latency: 0,
    recent_activity: [],
    metrics_over_time: [],
  };

  return (
    <div className="flex">
      <Sidebar />
      <main className="flex-1 ml-64 min-h-screen bg-gray-100">
        
        <div className="mx-auto max-w-7xl px-6 pt-24 pb-10">
          {/* Header */}
          <div className="mb-8 flex items-center justify-between">
            <h1 className="text-3xl font-bold">Dashboard</h1>
            <button
              onClick={() => setIsModalOpen(true)}
              className="btn-primary"
            >
              + New Test
            </button>
          </div>

          {/* Stats Grid */}
          <div className="mb-10 grid grid-cols-1 gap-6 md:grid-cols-4">
            <div className="card p-6">
              <h3 className="text-sm text-gray-500">Total Projects</h3>
              <p className="mt-2 text-2xl font-bold">{stats.total_projects}</p>
            </div>
            <div className="card p-6">
              <h3 className="text-sm text-gray-500">Test Runs</h3>
              <p className="mt-2 text-2xl font-bold">{stats.total_test_runs}</p>
            </div>
            <div className="card p-6">
              <h3 className="text-sm text-gray-500">Pass Rate</h3>
              <p className="mt-2 text-2xl font-bold text-green-600">
                {Math.round((stats.average_pass_rate || 0) * 100)}%
              </p>
            </div>
            <div className="card p-6">
              <h3 className="text-sm text-gray-500">Avg Latency</h3>
              <p className="mt-2 text-2xl font-bold text-indigo-600">
                {stats.average_latency || 0}s
              </p>
            </div>
          </div>

          {/* Recent Activity Table */}
          <div className="card p-6">
            <h2 className="mb-4 text-xl font-semibold">Recent Test Runs</h2>
            <div className="overflow-x-auto">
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
                  {stats.recent_activity?.map((r) => (
                    <tr key={r.id} className="border-b">
                      <td className="px-3 py-2 font-mono">#{r.id}</td>
                      <td className="px-3 py-2">{r.project_id}</td>
                      <td className="px-3 py-2">
                        <span
                          className={`rounded px-2 py-1 text-xs ${
                            r.status === "completed"
                              ? "bg-green-100 text-green-700"
                              : r.status === "failed"
                              ? "bg-red-100 text-red-700"
                              : "bg-yellow-100 text-yellow-700"
                          }`}
                        >
                          {r.status}
                        </span>
                      </td>
                      <td className="px-3 py-2">
                        {Math.round((r.pass_rate || 0) * 100)}%
                      </td>
                      <td className="px-3 py-2">
                        {r.started_at?.slice(0, 19).replace("T", " ")}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* Metrics Chart */}
          <TestMetrics data={stats.metrics_over_time} />
        </div>
        <Footer />
      </main>

      {/* Modal */}
      <NewTestModal
        isOpen={isModalOpen}
        setIsOpen={setIsModalOpen}
        onTestCreated={() => mutate()} // refresh dashboard after new test
      />
    </div>
  );
}
