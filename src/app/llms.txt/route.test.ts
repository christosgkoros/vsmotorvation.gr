import { describe, expect, it } from "vitest";

import { GET } from "@/app/llms.txt/route";
import { services, site } from "@/lib/site";

describe("/llms.txt", () => {
  it("περιέχει το τηλέφωνο και κάθε υπηρεσία", async () => {
    const body = await GET().text();
    expect(body).toContain(site.contact.phone);
    for (const s of services) expect(body).toContain(s.title);
  });
});
