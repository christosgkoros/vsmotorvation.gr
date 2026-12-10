# vsmotorvation.gr

Marketing site για το **VS Motorvation** — συνεργείο μοτοσυκλετών για όλες τις
μάρκες. Τα ραντεβού κλείνονται **τηλεφωνικά**· το site δεν έχει φόρμα κράτησης.

Ξεχωριστό project από το [e-Συνεργείο](../synergeio) (το σύστημα διαχείρισης).
Η σύνδεση των δύο είναι ανοιχτή απόφαση — δείτε [Σύνδεση με e-Συνεργείο](#σύνδεση-με-e-συνεργείο).

---

## Γρήγορη εκκίνηση

```bash
npm install
npm run dev        # http://localhost:3000
npm run build      # στατικό export στο out/
```

Το site είναι **στατικό** (`output: "export"`) — ανεβαίνει σε οποιοδήποτε
hosting ή CDN, χωρίς Node server. Το production τρέχει στο **Netlify**, με
auto-deploy σε κάθε push στο `main`.

---

## Στοιχεία επιχείρησης

Όλα τα στοιχεία της επιχείρησης είναι σε **ένα** αρχείο: `src/lib/site.ts` —
τηλέφωνο, email, διεύθυνση & χάρτης, Facebook, επωνυμία, ωράριο και οι
υπηρεσίες. Είναι όλα συμπληρωμένα· αλλάζετε μόνο εκεί.

---

## Δομή

```
src/
  app/                  σελίδες (App Router)
    page.tsx              /            αρχική
    ypiresies/            /ypiresies   υπηρεσίες
    to-synergeio/         /to-synergeio  ποιοι είμαστε
    epikoinonia/          /epikoinonia επικοινωνία
    periohes/             /periohes    περιοχές που εξυπηρετούμε
      [slug]/             /periohes/glyfada/ κ.λπ. — μία ανά περιοχή
  components/
    site-header.tsx     site-footer.tsx  hero.tsx  logo.tsx  ui.tsx
  lib/
    site.ts             ⭐ όλα τα στοιχεία της επιχείρησης & οι υπηρεσίες
    areas.ts            ⭐ οι περιοχές — κείμενο, αποστάσεις, διαδρομές
    seo.tsx             canonical, robots και structured data
brand/
  build-logo.py         εξαγωγή λογότυπου από το πρωτότυπο .ai
  build-icons.py        favicons από το favicon.svg
  source/               τα πρωτότυπα .ai του γραφίστα
  build-media.py        εξαγωγή φωτογραφιών/βίντεο από τα κλιπ
public/
  brand/                λογότυπα (svg + png), favicons
  media/                φωτογραφίες, hero video, og-image
```

---

## Το λογότυπο

Οι πηγές είναι τα πρωτότυπα αρχεία του γραφίστα, στο `brand/source/`:

| αρχείο             | πρωτότυπο όνομα   | περιεχόμενο                                                 |
| ------------------ | ----------------- | ----------------------------------------------------------- |
| `vs-logo.ai`       | `tshirt_stamp.ai` | το λογότυπο, κάθετη (σελ. 1) και οριζόντια (σελ. 2) διάταξη |
| `piston-emblem.ai` | `pattern logo.ai` | η γροθιά που κρατάει πιστόνι-μπιέλα                         |

Τα `.ai` είναι PDF από μέσα. Το `brand/build-logo.py` διαβάζει τις διαδρομές
με PyMuPDF και τις γράφει σε καθαρό SVG. Δεν γίνεται tracing, οπότε οι καμπύλες
είναι ακριβώς αυτές που σχεδίασε ο γραφίστας.

Το V και το S του σήματος είναι **διάφανα** (τρύπες στα σχήματα) και παίρνουν
το χρώμα του φόντου. Γι' αυτό τα κομμάτια που στο σκούρο φόντο είναι λευκά, στο
ανοιχτό γίνονται ink.

Παράγει: `logo.svg` (ανοιχτό φόντο), `logo-dark.svg` (σκούρο), `logo-mono.svg`
(currentColor), `logo-stacked.svg` / `logo-stacked-dark.svg` (κάθετο),
`mark.svg` / `mark-dark.svg` (μόνο το VS), `favicon.svg`, `emblem.svg`
και PNG exports. Το `npm run brand` τρέχει και τα favicons και το og-image.

Το emblem (γροθιά-πιστόνι) μπαίνει στο «Ποιοι είμαστε» του `/to-synergeio`,
δίπλα στο «Θα σου μιλήσει αυτός που θα πιάσει τη μηχανή». Είναι
διακοσμητικό, όχι λογότυπο: δεν μπαίνει σε header, favicon ή og-image.

Χρώματα (από το `.ai`, CMYK → sRGB με το ICC profile του αρχείου):

|                                    | CMYK       | hex       |
| ---------------------------------- | ---------- | --------- |
| VS Blue                            | 87/75/0/0  | `#3C55A6` |
| Cream (emblem)                     | 15/13/21/0 | `#D7D2C4` |
| Bright (UI accent)                 | —          | `#3D7BE8` |
| Ink                                | —          | `#16181D` |
| Red (εναλλακτική έκδοση λογότυπου) | —          | `#DC3A2B` |

```bash
python3 -m pip install pymupdf pillow numpy
npm run brand
```

## Το φωτογραφικό υλικό

Όλες οι εικόνες βγήκαν από τα τρία βίντεο του συνεργείου με το
`brand/build-media.py` — κόβει τα letterbox και το watermark, παράγει
webp + jpg στις αναλογίες του layout, φτιάχνει το hero loop και το og-image.

```bash
brew install ffmpeg
npm run media                     # ψάχνει στο ~/Downloads/vsmotorvation
npm run media -- /path/to/videos  # ή αλλού
```

Τα βίντεο **δεν** μπαίνουν στο repo· μόνο τα παραγόμενα αρχεία στο `public/media/`.

---

## Ραντεβού

Δεν υπάρχει online κράτηση. Κάθε CTA του site οδηγεί σε κλήση στο
`site.contact.phone` — ο πελάτης παίρνει τηλέφωνο και κλείνει από εκεί.

### Σύνδεση με e-Συνεργείο

Δεν έχει αποφασιστεί ακόμη και δεν υπάρχει σήμερα κανένα σημείο σύνδεσης: το
site είναι καθαρά ενημερωτικό, στατικό, χωρίς backend.

---

## SEO

Στόχος: να βρίσκει το συνεργείο κάποιος που ψάχνει «συνεργείο μοτοσυκλετών»
σε Ηλιούπολη και νότια προάστια.

**Πού αλλάζει τι**

| Θέλω να…                       | Αρχείο                                                                  |
| ------------------------------ | ----------------------------------------------------------------------- |
| προσθέσω/αλλάξω περιοχή        | `src/lib/areas.ts` — φτιάχνει σελίδα, sitemap και `areaServed` μόνο του |
| αλλάξω τίτλο/περιγραφή σελίδας | το `pageMeta({...})` στην ίδια τη σελίδα                                |
| πειράξω τα structured data     | `src/lib/seo.tsx`                                                       |

**Canonical.** Κάθε σελίδα δηλώνει `rel="canonical"` προς το vsmotorvation.gr,
ώστε www/non-www και URLs με `utm_*` ή `fbclid` να μετράνε ως ένα.

**AI crawlers (ChatGPT, Gemini, Claude, Copilot, Perplexity)**

- `public/robots.txt` επιτρέπει ρητά GPTBot, OAI-SearchBot, Google-Extended,
  ClaudeBot, PerplexityBot, Applebot-Extended κ.λπ.
- `/llms.txt` (από `src/app/llms.txt/route.ts`) — σύνοψη σε markdown,
  παραγόμενη από τα ίδια δεδομένα με το site. Πρόταση προτύπου, όχι κάτι που
  διαβάζει σίγουρα κάποιος· κοστίζει μηδέν και δεν ξεσυγχρονίζεται.
- Το site είναι στατικό HTML χωρίς client-side rendering — οι crawlers των
  μοντέλων συνήθως **δεν** εκτελούν JavaScript, οπότε αυτό μετράει
  περισσότερο από κάθε άλλη ρύθμιση εδώ.
- `max-snippet:-1` ώστε να μην κόβονται τα αποσπάσματα.

**Στατιστικά.** Google Analytics 4 (`site.ga4`), μέσω
`src/components/analytics.tsx`. Φορτώνει μόνο σε production build.

> ⚠️ **Συγκατάθεση cookies.** Το GA4 γράφει cookies. Στην ΕΕ αυτό απαιτεί
> συγκατάθεση του επισκέπτη **πριν** ενεργοποιηθεί το tracking (ePrivacy +
> GDPR). Σήμερα το script φορτώνει χωρίς banner. Αν θέλετε συμμόρφωση,
> χρειάζεται banner με Google Consent Mode v2, ή αντικατάσταση του GA με
> analytics χωρίς cookies (π.χ. Plausible, Fathom, Umami), που δεν απαιτούν
> banner.

**Εκκρεμεί εκτός κώδικα**

- Google Search Console: υποβολή του `sitemap.xml`
- Google Business Profile: κριτικές, φωτογραφίες, υπηρεσίες, posts
- `AggregateRating` στα structured data — **μόνο** με πραγματικές κριτικές.
  Επινοημένες βαθμολογίες είναι παράβαση των οδηγιών και επισύρουν ποινή.

---

## Τεχνικά

Next.js 16 (App Router, static export) · React 19 · TypeScript · Tailwind CSS ·
lucide-react. Ίδιο stack με το e-Συνεργείο, ώστε να μοιράζονται κώδικα αν
χρειαστεί.

- Ελληνικά (`lang="el"`), structured data `MotorcycleRepairShop` για το Google
- `sitemap.xml`, `robots.txt`, og-image
- Σεβασμός στο `prefers-reduced-motion`, skip link, focus states
