export default function Footer() {
  return (
    <footer id="contact" className="border-t bg-gray-50 py-10 text-sm text-gray-600">
      <div className="mx-auto flex max-w-7xl flex-col items-center justify-between gap-4 px-6 md:flex-row">
        <p>&copy; {new Date().getFullYear()} DeepValidator. All rights reserved.</p>
        <div className="flex gap-6">
          <a href="#" className="hover:text-primary">Twitter</a>
          <a href="#" className="hover:text-primary">LinkedIn</a>
          <a href="#" className="hover:text-primary">GitHub</a>
        </div>
      </div>
    </footer>
  )
}

