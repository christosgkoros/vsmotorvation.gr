import { describe, expect, it } from "vitest";

import sitemap from "@/app/sitemap";
import { areas } from "@/lib/areas";
import { site } from "@/lib/site";

describe("sitemap", () => {
  const urls = sitemap().map((e) => e.url);

  it("περιέχει τις κύριες σελίδες", () => {
    for (const path of ["/", "/ypiresies/", "/periohes/", "/epikoinonia/", "/to-synergeio/"])
      expect(urls).toContain(`${site.url}${path}`);
  });

  it("περιέχει μία σελίδα για κάθε περιοχή", () => {
    for (const area of areas) expect(urls).toContain(`${site.url}/periohes/${area.slug}/`);
  });

  it("δεν έχει διπλά URLs", () => {
    expect(new Set(urls).size).toBe(urls.length);
  });

  it("δεν δηλώνει lastModified (βλ. #7)", () => {
    for (const entry of sitemap()) expect(entry.lastModified).toBeUndefined();
  });
});
