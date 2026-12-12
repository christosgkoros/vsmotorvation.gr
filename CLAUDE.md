# Project guide for agents

Marketing site for **VS Motorvation**, a motorcycle workshop in Ilioupoli (Athens). Bookings are by phone only: the site has no booking form and no backend. Site copy, the README and commit messages are in Greek; keep them that way.

## Stack

- Next.js 16 (App Router) with `output: "export"`: a fully static site in `out/`, no Node server
- React 19 + TypeScript (strict), source in `src/`
- Tailwind CSS v3 (`tailwind.config.ts`, PostCSS), lucide-react icons
- ESLint (next config) + Prettier (with the Tailwind class-sorting plugin)
- Python scripts in `brand/` produce the logo, icons and media in `public/` (see the README)
- Node version is pinned in `.nvmrc`; npm is the package manager
- Production is Netlify, auto-deployed on every push to `main`
- Vitest for tests (`*.test.ts` next to the code they test, `node` environment)

## Commands

| Task                                        | Command                                  |
| ------------------------------------------- | ---------------------------------------- |
| Dev server                                  | `npm run dev` (http://localhost:3000)    |
| All checks (run before saying you are done) | `npm run check`                          |
| Tests                                       | `npm test` (watch: `npm run test:watch`) |
| Types                                       | `npm run typecheck`                      |
| Lint                                        | `npm run lint`                           |
| Format                                      | `npm run format`                         |
| Production build (static export to `out/`)  | `npm run build`                          |
| Regenerate logo, icons and og-image         | `npm run brand` (needs Python deps)      |

## How to work in this repo

1. **Work comes from GitHub issues labelled `task`.** Read the issue's acceptance criteria and out-of-scope list before starting.
2. **Plan first** for anything bigger than a small fix: list the files you will touch and how you will verify, and get the plan approved.
3. **One task, one branch, one PR.** Branch names: `feat/…`, `fix/…`, `chore/…`. Never commit straight to `main`: merging to `main` deploys to production.
4. **Tests come with the change.** New behaviour gets a test; a bug fix gets a test that failed before the fix. Data rules (areas, sitemap, structured data, `/llms.txt`) have tests; keep them passing and extend them.
5. **Verify UI changes in a browser.** Start the dev server, look at the page on desktop and mobile widths, check the console for errors.
6. **Keep changes small.** If a task grows past ~400 changed lines, stop and propose splitting it.

## Definition of done

- `npm run check` passes and `npm run build` succeeds
- New or changed behaviour is covered by tests
- UI changes were checked in a browser
- The PR description says what changed, why, and how it was verified (use the PR template)

## Conventions

- All business details (phone, email, address, hours, services, GA4 id) live in `src/lib/site.ts`. Change them only there.
- Service areas live in `src/lib/areas.ts`; each one generates its page, sitemap entry and `areaServed`.
- Canonical URLs, robots and structured data live in `src/lib/seo.tsx`. Page titles and descriptions use `pageMeta({...})` in the page itself.
- Paths to files in `public/` go through `asset()` from `src/lib/asset.ts`, so a `NEXT_PUBLIC_BASE_PATH` keeps working.
- The site must stay static HTML that works without JavaScript: AI and search crawlers often don't run it. Server Components by default; add `"use client"` only where interactivity needs it.
- Every call to action leads to a phone call to `site.contact.phone`.
- Respect `prefers-reduced-motion`, keep focus states and the skip link.
- Never add fake reviews or ratings (`AggregateRating` only with real reviews).
- Generated files in `public/brand/` and `public/media/` come from the `brand/` scripts; regenerate them, don't hand-edit. Source videos never go in the repo.
- Config comes from environment variables. Document every new one in `.env.example`; never commit `.env*` files with real values.
- Prefer the platform and existing dependencies over adding new packages. Say why in the PR when you add one.

## Next.js docs

This Next.js version may differ from your training data. Read the relevant guide in `node_modules/next/dist/docs/` before writing Next-specific code, and heed deprecation notices.

## Unattended runs (the Agent workflow)

`.github/workflows/agent.yml` picks up open `task` issues that the owner opened, one at a time, and runs Claude on them with no one watching. When you run there:

- Nobody approves a plan: write it in the PR description instead of waiting.
- Work on the branch you were given, open the PR with `Closes #<issue>`, and fill in the PR template honestly. A PR that passes CI is merged without review.
- If the task is unclear, too big for one PR, or needs changes to `.github/`, `.claude/`, this file or secrets, comment on the issue and stop instead.

## Boundaries

- Do not read or edit `.env`, `.env.local` or other real secret files.
- Do not force-push, push to `main`, or skip hooks (`--no-verify`).
- Do not change CI, `.claude/` settings or this file unless the task is about them.
- Do not change business details, prices or claims on the site unless the task says so.
