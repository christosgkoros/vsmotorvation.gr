import { describe, expect, it } from "vitest";

import { areas } from "@/lib/areas";
import { localBusinessSchema } from "@/lib/seo";
import { site } from "@/lib/site";

describe("localBusinessSchema", () => {
  const schema = localBusinessSchema() as Record<string, unknown> & {
    address: Record<string, string>;
    areaServed: { name: string }[];
  };

  it("έχει το τηλέφωνο και τη διεύθυνση από το site.ts", () => {
    expect(schema.telephone).toBe(site.contact.phone);
    expect(schema.address.streetAddress).toBe(site.contact.address.street);
    expect(schema.address.postalCode).toBe(site.contact.address.postal);
  });

  it("δηλώνει μία areaServed για κάθε περιοχή", () => {
    expect(schema.areaServed.map((a) => a.name).sort()).toEqual(areas.map((a) => a.name).sort());
  });
});
