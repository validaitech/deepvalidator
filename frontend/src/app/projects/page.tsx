"use client";

import Sidebar from "@/components/Sidebar";

import Footer from "@/components/Footer";

export default function ProjectsPage() {
  return (
    <div className="flex">
      <Sidebar />
      <main className="flex-1 ml-64 min-h-screen bg-gray-100">
       
        <div className="mx-auto max-w-7xl px-6 pt-24 pb-10">
          <h1 className="text-3xl font-bold mb-6">Projects</h1>

          <div className="card p-6">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-xl font-semibold">All Projects</h2>
              <button className="btn-primary">+ New Project</button>
            </div>
            <table className="w-full text-left">
              <thead>
                <tr className="border-b">
                  <th className="px-3 py-2">Project ID</th>
                  <th className="px-3 py-2">Name</th>
                  <th className="px-3 py-2">Description</th>
                  <th className="px-3 py-2">Created</th>
                  <th className="px-3 py-2">Actions</th>
                </tr>
              </thead>
              <tbody>
                <tr className="border-b">
                  <td className="px-3 py-2 font-mono">#1</td>
                  <td className="px-3 py-2">RAG Validator</td>
                  <td className="px-3 py-2">Testing retrieval augmented generation</td>
                  <td className="px-3 py-2">2025-09-07</td>
                  <td className="px-3 py-2">
                    <button className="text-indigo-600 hover:underline">View</button>
                  </td>
                </tr>
                {/* TODO: map real projects here */}
              </tbody>
            </table>
          </div>
        </div>
        <Footer />
      </main>
    </div>
  );
}
