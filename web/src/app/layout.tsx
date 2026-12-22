import { AnalyticsScripts } from "@/components/analytics/AnalyticsScripts";
import type { Metadata } from "next";
import { Geist, Noto_Sans_Arabic } from "next/font/google";
import "./globals.css";
import { defaultDescriptions, siteConfig } from "@/lib/seo/site";
import { getSiteUrl } from "@/lib/seo/site";

const geist = Geist({
  subsets: ["latin"],
  variable: "--font-geist",
});

const notoArabic = Noto_Sans_Arabic({
  subsets: ["arabic"],
  variable: "--font-arabic",
  weight: ["400", "500", "600", "700", "800", "900"],
});

export const metadata: Metadata = {
  title: {
    default: siteConfig.name,
    template: `%s | ${siteConfig.name}`,
  },
  description: defaultDescriptions.en,
  metadataBase: new URL(getSiteUrl()),
  icons: {
    icon: "/brand/logo-mark.svg",
    apple: "/brand/logo-mark.svg",
  },
};

export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html
      lang="en"
      className={`${geist.variable} ${notoArabic.variable} h-full`}
      suppressHydrationWarning
    >
      <body className="min-h-full bg-[#f4eee4] text-stone-950 antialiased">
        <AnalyticsScripts />
        {children}
      </body>
    </html>
  );
}
