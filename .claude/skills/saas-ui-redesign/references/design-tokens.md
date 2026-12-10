# Design tokens and component recipes

Adapt colors to the app's existing palette. The values below are a neutral slate + blue baseline that matches many dashboards.

## Contents
- Tokens
- Component recipes
- Migration checklist

## Tokens

Put on `:root` in the global stylesheet.

```css
:root {
  /* Color - neutrals */
  --color-bg: #f8fafc;            /* app background */
  --color-surface: #ffffff;       /* cards, sidebar, top bar */
  --color-surface-muted: #f1f5f9; /* hover, table header */
  --color-border: #e2e8f0;
  --color-border-strong: #cbd5e1;
  --color-text: #0f172a;
  --color-text-muted: #64748b;
  --color-text-subtle: #94a3b8;

  /* Color - accent and status */
  --color-accent: #2563eb;
  --color-accent-soft: #eff6ff;   /* active nav, selected rows */
  --color-success: #059669;  --color-success-soft: #d1fae5;
  --color-warning: #d97706;  --color-warning-soft: #fef3c7;
  --color-danger:  #dc2626;  --color-danger-soft:  #fee2e2;
  --color-info:    #2563eb;  --color-info-soft:    #dbeafe;

  /* Spacing - 4px base */
  --space-1: 0.25rem;  /* 4 */
  --space-2: 0.5rem;   /* 8 */
  --space-3: 0.75rem;  /* 12 */
  --space-4: 1rem;     /* 16 */
  --space-6: 1.5rem;   /* 24 */
  --space-8: 2rem;     /* 32 */
  --space-12: 3rem;    /* 48 */

  /* Radius */
  --radius-sm: 6px;    /* inputs, badges, nav items */
  --radius-md: 10px;   /* cards */
  --radius-lg: 14px;   /* modals */

  /* Shadow - keep subtle */
  --shadow-sm: 0 1px 2px rgba(15, 23, 42, 0.05);
  --shadow-md: 0 4px 12px rgba(15, 23, 42, 0.08);
  --shadow-lg: 0 12px 32px rgba(15, 23, 42, 0.16);

  /* Type */
  --font-sans: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  --text-xs: 0.75rem;   /* 12 */
  --text-sm: 0.875rem;  /* 14 */
  --text-base: 1rem;    /* 16 */
  --text-lg: 1.25rem;   /* 20 */
  --text-xl: 1.5rem;    /* 24 */
  --text-2xl: 1.875rem; /* 30 */

  /* Layout */
  --sidebar-width: 15rem;           /* 240 */
  --sidebar-width-collapsed: 4.25rem;
  --topbar-height: 3.5rem;          /* 56 */
  --content-max-width: 90rem;       /* 1440 */

  /* Motion */
  --transition: 150ms ease;
}

@media (prefers-reduced-motion: reduce) {
  :root { --transition: 0ms; }
}
```

## Component recipes

**Page header** - title `--text-2xl` weight 700, letter-spacing -0.025em; subtitle `--text-sm` muted; bottom margin `--space-6`. Actions (buttons, filters) right-aligned in the same row.

**Card** - `background: var(--color-surface); border: 1px solid var(--color-border); border-radius: var(--radius-md); padding: var(--space-6); box-shadow: var(--shadow-sm);` Card header: flex, space-between, title `--text-base` weight 600, `--space-4` bottom padding, optional bottom border.

**Stat tile** - card with label (`--text-xs`, uppercase, 0.04em tracking, muted), value (`--text-2xl` weight 700), optional delta line in a semantic color. Grid: `repeat(auto-fit, minmax(240px, 1fr))` with `gap: var(--space-4)`.

**Table** - header row on `--color-surface-muted`, `--text-xs` uppercase muted labels; cells `--space-3 --space-4` padding, `--text-sm`; row hover `--color-surface-muted`; wrap in a container with `overflow-x: auto`. Numeric columns right-aligned with `font-variant-numeric: tabular-nums`.

**Badge** - `padding: 2px 10px; border-radius: 999px; font-size: --text-xs; font-weight: 600;` Soft background + dark text of the same hue; no all-caps needed.

**Button** - primary: accent background, white text, `--radius-sm`, `padding: --space-2 --space-4`, hover darken 8%. Secondary: surface background, border, text color. Always `:focus-visible { outline: 2px solid var(--color-accent); outline-offset: 2px; }`.

**Input / select** - height 36px, `padding: 0 --space-3`, 1px border, `--radius-sm`; focus: accent border plus `0 0 0 3px` accent-soft ring. Labels `--text-xs`/`--text-sm` weight 500, `--space-1` above the field.

**Modal** - backdrop `rgba(15,23,42,0.5)`; panel surface with `--radius-lg`, `--shadow-lg`, padding `--space-6`; sits above the sidebar (see z-index map in sidebar-pattern.md).

**Loading / error / empty** - centered, muted text with `--space-12` padding; error uses `--color-danger-soft` background and a 1px danger-tinted border.

## Migration checklist

Run these greps in `client/src` to find leftovers; each hit is a candidate to replace with a token:

- hex colors: `#[0-9a-fA-F]{3,8}` (keep only inside the token block and truly data-driven chart colors)
- raw spacing: `padding:|margin:|gap:` with px or rem values off the scale
- radii: `border-radius:` values other than the three radius tokens (999px for pills is fine)
- layout assumptions: `max-width: 1600px`, `height: 70px`, `top: 70px`, `100vw`
- `box-shadow:` values not from the shadow tokens
