"use client";

import { useEffect } from "react";
import type { Locale } from "@/lib/i18n/config";
import { localeDir } from "@/lib/i18n/config";

/** Syncs <html lang/dir> with the active storefront locale (root layout stays shared). */
export function DocumentLocale({ locale }: { locale: Locale }) {
  useEffect(() => {
    const root = document.documentElement;
    root.lang = locale === "ar" ? "ar" : "en";
    root.dir = localeDir(locale);
    return () => {
      root.lang = "en";
      root.dir = "ltr";
    };
  }, [locale]);

  return null;
}
