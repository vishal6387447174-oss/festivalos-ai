import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";
import AppShell from "@/components/layout/AppShell";

const inter = Inter({ subsets: ["latin"], display: "swap" });

export const metadata: Metadata = {
  title: "FESTIVALOS — Dynamic College Festival Planner & CP-SAT Engine",
  description: "5,000 Attendees · 50 Volunteers · 10 Venues · 30 Events · INR 5 Lakh Dynamic Rescheduling",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="dark">
      <body className={`${inter.className} min-h-screen antialiased selection:bg-cyan-500/30 selection:text-cyan-100`}>
        <AppShell>{children}</AppShell>
      </body>
    </html>
  );
}
