import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";

const inter = Inter({ subsets: ["latin"] });

export const metadata: Metadata = {
  title: "Ethical Compliance Checker",
  description: "Evaluate AI systems for ethical compliance.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="dark">
      <body className={`${inter.className} min-h-screen bg-background text-foreground antialiased selection:bg-primary/30`}>
        <div className="relative flex min-h-screen flex-col">
          <header className="sticky top-0 z-50 w-full border-b border-border/40 bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60">
            <div className="container mx-auto flex h-14 max-w-5xl items-center px-4 md:px-8">
              <a href="/" className="mr-6 flex items-center space-x-2 transition-opacity hover:opacity-80">
                <span className="font-bold sm:inline-block">Ethical AI Check</span>
              </a>
            </div>
          </header>
          <main className="flex-1 container mx-auto max-w-5xl p-4 md:p-8">
            {children}
          </main>
        </div>
      </body>
    </html>
  );
}
