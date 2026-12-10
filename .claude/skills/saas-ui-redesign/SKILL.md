---
name: saas-ui-redesign
description: Redesign a Vue 3 application's UI into a modern SaaS-style interface - vertical left sidebar navigation replacing the top nav bar, a consistent spacing scale, shared design tokens, and a polished professional look. Make sure to use this skill whenever the user wants to modernize, restyle, polish, or "make it look professional" in a Vue app, mentions a sidebar, side nav, left navigation, app shell, dashboard layout, SaaS look, design tokens, or spacing consistency, or complains that the UI looks dated, cluttered, or inconsistent - even if they never say "redesign".
---

# SaaS UI Redesign for Vue 3

Turn a Vue 3 app with a top navigation bar into a modern SaaS-style interface: persistent left sidebar, a clear page shell, consistent spacing, and cohesive styling. The goal is a look people read as "a real product", achieved by systematic consistency rather than decoration.

## Why this approach

Polish comes from consistency more than from flair: one spacing scale, one radius set, one type scale, one color palette, used everywhere. A redesign that sprinkles new styles per page looks worse than the original. So the workflow is: audit, define tokens once, build the shell, then migrate pages onto the tokens. Navigation structure and behavior stay the same; only presentation changes. Do not alter routes, API calls, data flow, or i18n keys, because the user asked for a visual redesign and silent behavior changes are hard to spot in review.

## Workflow

Track these as a todo list; each is a checkpoint the user can review.

1. **Audit** (read-only). Find the router file (usually `main.js` or `router/index.js`), `App.vue`, shared components, and where global CSS lives. Note: the nav items and their labels (i18n keys vs. literals), any header widgets (language switcher, profile menu, search), global bars like filters, and existing colors/spacing values. Check the project's CLAUDE.md for design constraints (palette, "no emojis", icon rules) and follow them over this skill's defaults.
2. **Define tokens.** Put CSS custom properties on `:root` in the global stylesheet (in many apps that is the unscoped `<style>` of `App.vue`). Use `references/design-tokens.md` as the starting point, then adapt the palette to the existing brand colors instead of replacing them, so the app still feels like itself.
3. **Build the app shell.** Replace the top nav with a fixed-width left sidebar and a main column containing a slim top bar (page title area, utility widgets) and the scrolling content. See `references/sidebar-pattern.md` for the structure, active-link handling, collapse behavior, and responsive rules.
4. **Relocate header widgets.** Language switcher, profile menu, and similar items move into the sidebar footer or the slim top bar. Keep their components and events untouched; only change where they are mounted.
5. **Migrate shared styles.** Update global classes (cards, tables, badges, stat tiles, buttons, form controls, loading/error states) to consume tokens. Do this in the global stylesheet first; most pages improve automatically.
6. **Sweep pages.** Grep each view and component for hardcoded px/rem spacing, hex colors, and one-off radii and replace with tokens. Fix only inconsistencies; leave working layout alone. Check for horizontal-layout assumptions (`max-width: 1600px`, 100vw widths, sticky offsets of 70px) that break once the sidebar takes width.
7. **Verify in a browser.** Run the dev server and screenshot every route at desktop (1440px) and mobile (390px) widths. Check: active nav state follows the route including nested paths, no horizontal scroll, modals still overlay the sidebar (z-index), sticky elements offset correctly, tables scroll inside their container.
8. **Report** what changed, the token names introduced, and anything deliberately left alone.

## Rules of thumb

- **Spacing scale, not magic numbers.** Use a 4px base (4, 8, 12, 16, 24, 32, 48). Page padding 24-32px, card padding 20-24px, gap between cards 16-24px. If a value is not on the scale, it is probably a mistake.
- **Sidebar anatomy.** Brand at top, nav groups in the middle (optionally with small uppercase section labels), utilities at the bottom. About 240px wide, 64-72px collapsed. Active item gets a tinted background and stronger text color, not just a color change, so state is visible without relying on hue alone.
- **Icons.** Nav items read better with icons. Use inline SVG (24x24 viewBox, 1.5-2px stroke, `currentColor`) so no dependency is added. Never use emoji as icons. If the project's CLAUDE.md forbids a dependency, honor it.
- **Hierarchy over decoration.** Soft borders (1px, low-contrast) and very light shadows; avoid heavy gradients and drop shadows. One accent color for interactive state; semantic colors (green/blue/yellow/red) only for status.
- **Typography.** One font family, a small scale (12, 13/14, 16, 20, 24-30), weights 400/500/600/700 only. Page titles semibold with slight negative letter-spacing.
- **Accessibility is part of polish.** Visible `:focus-visible` rings, 4.5:1 text contrast, nav as `<nav aria-label="Main">` with `aria-current="page"` on the active link, buttons that toggle collapse have `aria-expanded` and a label.
- **Responsive.** Below ~900px the sidebar becomes an off-canvas drawer opened from a menu button in the top bar, with a backdrop and Escape-to-close. Do not shrink it to unreadable widths.
- **Respect the stack.** Keep Composition API style used by the project, scoped styles in components, unique `:key`s in `v-for` (never the index). Document non-obvious CSS decisions with short comments.

## Working in a project with a vue-expert agent

If the project defines a `vue-expert` subagent or a rule requiring `.vue` changes to go through it, delegate the `.vue` edits (shell, sidebar component, page sweeps) to that agent with a brief that includes the token names and the sidebar structure decided in steps 2-3. Keep the audit, planning, and verification in the main thread so the design stays coherent across files.

## Keeping the repository safe

Do not add credentials, private registry URLs, or internal hostnames while installing anything. Prefer adding no new dependencies at all; this redesign should be achievable with plain CSS and inline SVG.

## Reference files

- `references/design-tokens.md` - token set (color, spacing, radius, shadow, type) and the component-level style recipes (card, table, badge, button, input, stat tile). Read at step 2 and step 5.
- `references/sidebar-pattern.md` - app shell markup, router-link active handling, collapse and mobile drawer logic, z-index map. Read at step 3.
