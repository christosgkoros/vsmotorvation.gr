import type { MetadataRoute } from "next";

import { areas } from "@/lib/areas";
import { site } from "@/lib/site";

/** Το sitemap δείχνει πάντα στο vsmotorvation.gr, ό,τι domain κι αν χτίζει. */
const pages = [
  { path: "/", priority: 1 },
  { path: "/ypiresies/", priority: 0.9 },
  { path: "/periohes/", priority: 0.9 },
  { path: "/epikoinonia/", priority: 0.8 },
  { path: "/to-synergeio/", priority: 0.7 },
  ...areas.map((area) => ({
    path: `/periohes/${area.slug}/`,
    priority: 0.8,
  })),
];

export const dynamic = "force-static";

/**
 * Χωρίς `lastModified`: το περιεχόμενο κάθε σελίδας έρχεται κυρίως από τα
 * κοινά `site.ts` και `areas.ts`, οπότε δεν υπάρχει αξιόπιστη ημερομηνία ανά
 * σελίδα. Η ημερομηνία του build θα έλεγε σε κάθε deploy ότι άλλαξαν όλες, και
 * η Google αγνοεί το `lastmod` όταν δεν είναι ακριβές. Έτσι το sitemap.xml
 * μένει ίδιο από build σε build όταν δεν αλλάζουν οι σελίδες.
 */
export default function sitemap(): MetadataRoute.Sitemap {
  return pages.map(({ path, priority }) => ({
    url: `${site.url}${path}`,
    changeFrequency: "monthly" as const,
    priority,
  }));
}
