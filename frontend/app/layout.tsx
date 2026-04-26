import type { Metadata, Viewport } from "next";
import { Inter, Instrument_Serif, JetBrains_Mono } from "next/font/google";

import "./globals.css";

import { AuroraBackground } from "@/components/shared/aurora-background";
import { ScrollProgress } from "@/components/shared/scroll-progress";
import { SiteFooter } from "@/components/shared/site-footer";
import { SiteHeader } from "@/components/shared/site-header";

const sans = Inter({
  subsets: ["latin"],
  variable: "--font-sans",
  display: "swap",
});

const serif = Instrument_Serif({
  subsets: ["latin"],
  weight: "400",
  style: ["normal", "italic"],
  variable: "--font-serif",
  display: "swap",
});

const mono = JetBrains_Mono({
  subsets: ["latin"],
  variable: "--font-mono",
  display: "swap",
});

export const metadata: Metadata = {
  title: "SkillPilot — AI Skill Assessment & Personalized Learning Plan",
  description:
    "SkillPilot reads your resume and a job description, runs an adaptive interview, and ships a personalized learning plan with curated free resources.",
  applicationName: "SkillPilot",
};

export const viewport: Viewport = {
  themeColor: "#06091c",
  width: "device-width",
  initialScale: 1,
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html
      lang="en"
      className={`${sans.variable} ${serif.variable} ${mono.variable} dark`}
      suppressHydrationWarning
    >
      <body className="min-h-screen font-sans antialiased">
        <AuroraBackground />
        <ScrollProgress />
        <div className="relative flex min-h-screen flex-col">
          <SiteHeader />
          <main className="flex-1">{children}</main>
          <SiteFooter />
        </div>
      </body>
    </html>
  );
}
