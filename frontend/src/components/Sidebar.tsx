"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

const navItems = [
  { name: "Dashboard", href: "/dashboard" },
  { name: "Projects", href: "/projects" },
  { name: "Test Runs", href: "/runs" },
  { name: "Reports", href: "/reports" },
  { name: "Monitoring", href: "/monitoring" },
];

export default function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="fixed top-0 left-0 h-screen w-64 bg-white border-r shadow-sm flex flex-col">
      {/* Logo (clickable back to home) */}
      <div className="p-6 text-xl font-bold text-indigo-600">
        <Link href="/">DeepValidator</Link>
      </div>

      {/* Nav Items */}
      <nav className="flex-1 px-2 space-y-2">
        {navItems.map((item) => {
          const isActive = pathname === item.href;
          return (
            <Link
              key={item.name}
              href={item.href}
              className={`block px-4 py-2 rounded-md text-sm font-medium ${
                isActive
                  ? "bg-indigo-600 text-white"
                  : "text-gray-700 hover:bg-indigo-100 hover:text-indigo-700"
              }`}
            >
              {item.name}
            </Link>
          );
        })}
      </nav>
    </aside>
  );
}
