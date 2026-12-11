import { describe, expect, it } from "vitest";

import { areaBySlug, areas } from "@/lib/areas";

describe("areas", () => {
  it("έχουν μοναδικά slugs", () => {
    const slugs = areas.map((a) => a.slug);
    expect(new Set(slugs).size).toBe(slugs.length);
  });

  it("τα slugs είναι ασφαλή για URL (πεζά λατινικά, αριθμοί, παύλες)", () => {
    for (const area of areas) expect(area.slug).toMatch(/^[a-z0-9]+(-[a-z0-9]+)*$/);
  });

  it("κάθε περιοχή βρίσκεται με το slug της", () => {
    for (const area of areas) expect(areaBySlug(area.slug)).toBe(area);
    expect(areaBySlug("den-yparxei")).toBeUndefined();
  });

  it("οι γειτονικές περιοχές δείχνουν σε υπαρκτές περιοχές", () => {
    const names = new Set(areas.map((a) => a.name));
    const slugs = new Set(areas.map((a) => a.slug));
    for (const area of areas)
      for (const n of area.nearby)
        expect(names.has(n) || slugs.has(n), `${area.slug} → ${n}`).toBe(true);
  });

  it("μόνο μία περιοχή είναι η έδρα (minutes = 0)", () => {
    expect(areas.filter((a) => a.minutes === 0)).toHaveLength(1);
  });
});
