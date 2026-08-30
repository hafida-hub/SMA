"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import { updateProfile } from "@/lib/api";

export default function LanguageSwitcher() {
  const router = useRouter();
  const [lang, setLang] = useState<string>(typeof window !== "undefined" ? (document.cookie.split("; ").find((c) => c.startsWith("NEXT_LOCALE="))?.split("=")[1] ?? "fr") : "fr");
  const t = (typeof window !== "undefined" && (window as any).__NEXT_DATA__?.props?.pageProps?.messages) ? undefined : undefined; // placeholder to ensure client-only

  function setLocale(locale: string) {
    document.cookie = `NEXT_LOCALE=${locale}; path=/; max-age=${60 * 60 * 24 * 365}`;
    setLang(locale);
    // persist preference to profile if logged in
    try {
      updateProfile({ preferred_locale: locale }).catch(() => {});
    } catch (e) {
      // ignore if not logged in
    }
    // reload to let server load correct messages
    router.refresh();
  }

  return (
    <div className="flex items-center gap-2">
      <label className="text-sm text-slate-600">Lang:</label>
      <select
        value={lang}
        onChange={(e) => setLocale(e.target.value)}
        className="rounded-md border px-2 py-1 text-sm"
        aria-label="Sélecteur de langue"
      >
        <option value="fr">Français</option>
        <option value="en">English</option>
        <option value="es">Español</option>
      </select>
    </div>
  );
}
