// components/RecentRuns.tsx
const runs = [
  { id: "#238", project: "RAG Validator", status: "Passed", passRate: "95%", date: "2025-09-07" },
  { id: "#237", project: "Summarizer Agent", status: "Failed", passRate: "72%", date: "2025-09-07" },
  { id: "#236", project: "Multi-Tool Orchestration", status: "Partial", passRate: "83%", date: "2025-09-06" },
];

export default function RecentRuns() {
  return (
    <div className="bg-white p-6 rounded-lg shadow mt-6">
      <h2 className="text-lg font-semibold mb-4">Recent Test Runs</h2>
      <table className="w-full text-left">
        <thead>
          <tr className="border-b">
            <th className="pb-2">Run ID</th>
            <th className="pb-2">Project</th>
            <th className="pb-2">Status</th>
            <th className="pb-2">Pass Rate</th>
            <th className="pb-2">Date</th>
          </tr>
        </thead>
        <tbody>
          {runs.map((run) => (
            <tr key={run.id} className="border-b">
              <td>{run.id}</td>
              <td>{run.project}</td>
              <td>
                <span className={`px-2 py-1 text-xs rounded ${
                  run.status === "Passed" ? "bg-green-100 text-green-600" :
                  run.status === "Failed" ? "bg-red-100 text-red-600" :
                  "bg-yellow-100 text-yellow-600"
                }`}>
                  {run.status}
                </span>
              </td>
              <td>{run.passRate}</td>
              <td>{run.date}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
