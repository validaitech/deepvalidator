import Link from 'next/link'

export default function Navbar() {
  return (
    <header className="fixed top-0 z-50 w-full border-b bg-white/80 backdrop-blur">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-6 py-4">
        <Link href="/" className="text-2xl font-extrabold text-primary">
          DeepValidator
        </Link>
        <nav className="hidden gap-6 md:flex">
          <Link href="/features" className="hover:text-primary">Features</Link>
          <Link href="/dashboard" className="hover:text-primary">Dashboard</Link>
          <Link href="/contact" className="hover:text-primary">Contact</Link>
        </nav>
        <Link href="/dashboard" className="btn-primary">Get Started</Link>
      </div>
    </header>
  )
}

