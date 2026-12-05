import type { Metadata, Viewport } from "next";
import { Inter, JetBrains_Mono, Sora } from "next/font/google";

import { SiteShell } from "@/components/site-shell";

import "./globals.css";

const inter = Inter({
  subsets: ["latin"],
  variable: "--font-inter",
  display: "swap",
});

const sora = Sora({
  subsets: ["latin"],
  variable: "--font-sora",
  display: "swap",
});

const jetbrains = JetBrains_Mono({
  subsets: ["latin"],
  variable: "--font-jetbrains",
  display: "swap",
});

export const metadata: Metadata = {
  metadataBase: new URL(
    process.env.NEXT_PUBLIC_APP_URL ??
      "https://pharmaceutical-manufacturing-intell.vercel.app",
  ),
  title: {
    default: "Pharmaceutical Manufacturing Intelligence",
    template: "%s · Pharma Intelligence",
  },
  description:
    "A calibrated direct-compression digital twin for tablet quality prediction, multi-objective optimisation and OOS risk — with real production batches, public experiments and honest uncertainty.",
  keywords: [
    "pharmaceutical manufacturing",
    "direct compression",
    "tablet quality",
    "digital twin",
    "quality by design",
    "XGBoost",
    "Optuna",
  ],
  openGraph: {
    type: "website",
    locale: "en_US",
    url: "/",
    title: "Pharmaceutical Manufacturing Intelligence",
    description:
      "From powder to tablet: a calibrated compression digital twin. Real batches, public experiments, explicit uncertainty.",
    images: [
      {
        url: "/og.png",
        width: 1200,
        height: 630,
        alt: "Pharmaceutical Manufacturing Intelligence — from powder to tablet",
      },
    ],
  },
  twitter: {
    card: "summary_large_image",
    title: "Pharmaceutical Manufacturing Intelligence",
    description:
      "From powder to tablet: a calibrated compression digital twin. Real batches, public experiments, explicit uncertainty.",
    images: ["/og.png"],
  },
};

export const viewport: Viewport = {
  themeColor: [{ media: "(prefers-color-scheme: dark)", color: "#050912" }],
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={`${inter.variable} ${sora.variable} ${jetbrains.variable}`}>
      <body>
        <SiteShell>{children}</SiteShell>
      </body>
    </html>
  );
}
