import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Incident Investigator Platform",
  description: "AI-powered Production Incident Investigation using Claude Sonnet",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className="min-h-screen antialiased">{children}</body>
    </html>
  );
}
