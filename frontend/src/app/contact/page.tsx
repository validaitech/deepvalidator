import Navbar from "@/components/Navbar";
import Footer from "@/components/Footer";

export default function ContactPage() {
  return (
    <main className="min-h-screen bg-gray-50 text-gray-900">
      <Navbar />
      <section className="mx-auto max-w-3xl px-6 pt-24 pb-16">
        <h1 className="text-4xl font-bold text-center mb-8">Contact Us</h1>
        <p className="text-center text-gray-600 mb-12">
          Have questions or want to collaborate? Get in touch with the DeepValidator team.
        </p>

        <form className="bg-white shadow rounded-xl p-8 space-y-6">
          <div>
            <label className="block text-sm font-medium text-gray-700">Name</label>
            <input
              type="text"
              className="input mt-1"
              placeholder="Your Name"
              required
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">Email</label>
            <input
              type="email"
              className="input mt-1"
              placeholder="you@gmail.com"
              required
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">Message</label>
            <textarea
              className="input mt-1 h-32"
              placeholder="Write your message..."
              required
            />
          </div>
          <button
            type="submit"
            className="btn-primary w-full"
          >
            Send Message
          </button>
        </form>

        <div className="mt-12 text-center">
          <p className="text-gray-700">📧 Email: validaitech@gmail.com</p>
          <p className="text-gray-700">📍 Location: Delhi, India</p>
        </div>
      </section>
      <Footer />
    </main>
  );
}
