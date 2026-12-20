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
    <html lang="en" data-canvas="pearl">
      <body className={`${inter.className} min-h-screen antialiased selection:bg-indigo-600 selection:text-white`}>
        <AppShell>{children}</AppShell>
      </body>
    </html>
  );
}
