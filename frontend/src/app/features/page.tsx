import Navbar from "@/components/Navbar";
import Footer from "@/components/Footer";

export default function FeaturesPage() {
  return (
    <main className="min-h-screen bg-gray-50 text-gray-900">
      <Navbar />
      <section className="mx-auto max-w-7xl px-6 pt-24 pb-16">
        <h1 className="text-4xl font-bold text-center mb-12">Platform Features</h1>
        
        <div className="grid grid-cols-1 md:grid-cols-2 gap-10">
          <div className="card p-6">
            <h3 className="text-xl font-semibold text-indigo-600 mb-3">Multi-Tool & Agent Testing</h3>
            <p>Run complete scenarios across tool-calling agents, verifying orchestration reliability, edge cases, and error handling.</p>
          </div>
          <div className="card p-6">
            <h3 className="text-xl font-semibold text-indigo-600 mb-3">RAG Validation</h3>
            <p>Check retrieval precision, context relevance, and hallucination rates for your Retrieval-Augmented Generation pipelines.</p>
          </div>
          <div className="card p-6">
            <h3 className="text-xl font-semibold text-indigo-600 mb-3">Summarization Testing</h3>
            <p>Validate summaries against ground truth, compression ratios, coverage, and factual consistency.</p>
          </div>
          <div className="card p-6">
            <h3 className="text-xl font-semibold text-indigo-600 mb-3">Monitoring & Drift Detection</h3>
            <p>Track latency, accuracy drift, and failure trends over time with built-in Grafana dashboards and alerts.</p>
          </div>
          <div className="card p-6">
            <h3 className="text-xl font-semibold text-indigo-600 mb-3">Custom Validators</h3>
            <p>Define your own rules for hallucination, data drift, and agent behavior using YAML or JSON test configs.</p>
          </div>
          <div className="card p-6">
            <h3 className="text-xl font-semibold text-indigo-600 mb-3">CI/CD Integration</h3>
            <p>Integrate model testing into your deployment pipelines, blocking bad models before they reach production.</p>
          </div>
        </div>
      </section>
      <Footer />
    </main>
  );
}
