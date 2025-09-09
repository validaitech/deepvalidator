// src/app/layout.tsx
import type { Metadata, Viewport } from "next";
import { Inter } from "next/font/google";
import "./globals.css";
import { Toaster } from "react-hot-toast";

const inter = Inter({ subsets: ["latin"] });

export const metadata: Metadata = {
  title: "DeepValidator - AI Testing & Monitoring Platform",
  description:
    "Comprehensive platform for testing and monitoring AI applications including RAG, summarization, and multi-agent systems.",
  keywords: ["AI Testing", "Model Validation", "RAG Testing", "Agent Monitoring", "ML Testing"],
  authors: [{ name: "DeepValidator Team" }],
  robots: "index, follow",
  openGraph: {
    title: "DeepValidator - AI Testing & Monitoring",
    description: "Validate, Monitor & Trust Your AI Applications",
    type: "website",
    locale: "en_US",
  },
};

// ✅ move viewport out of metadata (Next.js requirement)
export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  themeColor: "#4f46e5",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    // ✅ suppressHydrationWarning avoids dev-only attrs injected by VS Code/extensions
    <html lang="en" className="h-full" suppressHydrationWarning>
      <body className={`${inter.className} h-full antialiased`}>
        {children}
        {/* Client component is fine here */}
        <Toaster
          position="top-right"
          toastOptions={{
            duration: 4000,
            className: "bg-card text-card-foreground border",
          }}
        />
      </body>
    </html>
  );
}
