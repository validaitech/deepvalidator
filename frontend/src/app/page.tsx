import Navbar from '@/components/Navbar'
import Footer from '@/components/Footer'
import Link from 'next/link'
import Image from 'next/image'

export default function HomePage() {
  return (
    <main className="min-h-screen bg-gradient-to-r from-indigo-600 to-purple-600 text-gray-700">
      <Navbar />

      {/* Hero Section */}
      <section className="pt-24">
        <div className="mx-auto max-w-7xl px-6 py-20 text-center">
          <h1 className="mx-auto max-w-3xl text-5xl font-extrabold leading-tight text-white">
            Validate, Monitor & Trust Your AI
          </h1>
          <p className="mx-auto mt-6 max-w-2xl text-lg text-indigo-100">
            DeepValidator helps you test AI models, monitor agents, and ensure reliable RAG & summarization pipelines.
          </p>
          <div className="mt-8">
            <Link href="/features" className="btn-secondary">Explore Features</Link>
            <Link href="/dashboard" className="btn-ghost ml-4 bg-white text-indigo-700">View Dashboard</Link>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section id="features" className="bg-gray-50 py-20 text-gray-900">
        <div className="mx-auto max-w-7xl px-6 text-center">
          <h3 className="text-3xl font-bold mb-12">Key Features</h3>
          <div className="grid grid-cols-1 gap-8 md:grid-cols-3">
            <div className="card p-6">
              <h4 className="mb-3 text-xl font-semibold text-indigo-600">Multi-Agent Testing</h4>
              <p>Run scenarios across tool-calling agents and workflows, validating reliability at every step.</p>
            </div>
            <div className="card p-6">
              <h4 className="mb-3 text-xl font-semibold text-indigo-600">RAG Validation</h4>
              <p>Check retrieval precision, context relevance, and hallucination rates for your RAG applications.</p>
            </div>
            <div className="card p-6">
              <h4 className="mb-3 text-xl font-semibold text-indigo-600">Live Monitoring</h4>
              <p>Monitor latency, drift, and failure rates with Prometheus and Grafana integrations.</p>
            </div>
          </div>
        </div>
      </section>

      {/* Dashboard Preview Section */}
      <section id="dashboard" className="bg-white py-20 text-gray-900">
        <div className="mx-auto max-w-7xl px-6 text-center">
          <h3 className="mb-6 text-3xl font-bold">Dashboard Preview</h3>
          <p className="mb-10 text-gray-600">
            A modern dashboard to track test results, visualize metrics, and download reports.
          </p>
          <div className="mx-auto max-w-5xl rounded-xl shadow-lg overflow-hidden">
            <Image
              src="/dashboard_preview.png"
              alt="Dashboard Preview"
              width={Number(1200) || 0}
              height={Number(600) || 0}
              className="rounded-xl"
              priority
            />
          </div>
        </div>
      </section>

      <Footer />
    </main>
  )
}
