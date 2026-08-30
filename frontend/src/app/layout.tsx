import type { Metadata } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import "./globals.css";
import { cookies } from "next/headers";
import LanguageSwitcher from "@/components/layout/LanguageSwitcher";
import IntlClientProvider from "@/components/layout/IntlClientProvider";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "SMA Tuteur — Système multi-agents pédagogique",
  description:
    "Plateforme de tutorat socratique et de correction assistée par IA",
};

export default async function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  const cookieStore = await cookies();
  const locale = cookieStore.get("NEXT_LOCALE")?.value ?? "fr";

  let messages: Record<string, any> = {};
  try {
    // dynamic import of locale messages
    // eslint-disable-next-line @typescript-eslint/ban-ts-comment
    // @ts-ignore
    messages = (await import(`../locales/${locale}.json`)).default;
  } catch (e) {
    messages = (await import("../locales/fr.json")).default;
  }

  return (
    <html
      lang={locale}
      className={`${geistSans.variable} ${geistMono.variable} h-full antialiased`}
    >
      <body className="min-h-full flex flex-col">
        <IntlClientProvider locale={locale} messages={messages}>
          <div className="w-full border-b border-slate-100 bg-white">
            <div className="container mx-auto px-4 py-3 flex justify-end">
              {/* Language selector */}
              <LanguageSwitcher />
            </div>
          </div>
          {children}
        </IntlClientProvider>
      </body>
    </html>
  );
}
