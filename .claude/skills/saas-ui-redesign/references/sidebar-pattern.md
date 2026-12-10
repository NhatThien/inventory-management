# Sidebar app shell pattern

## Contents
- Target structure
- Template skeleton
- Script notes
- Layout CSS
- Collapse and mobile drawer
- z-index map
- Gotchas

## Target structure

```
.app-shell (grid: sidebar | main)
├── aside.sidebar
│   ├── .sidebar-brand        company name / logo (+ subtitle when expanded)
│   ├── nav.sidebar-nav       groups of router-links (icon + label)
│   └── .sidebar-footer       language switcher, profile menu
└── .app-main
    ├── header.topbar         menu button (mobile), page-level utilities
    ├── global bars           e.g. FilterBar, kept as-is, restyled with tokens
    └── main.content          <router-view />, padded, max-width centered
```

Modals stay as siblings of `.app-shell` so they overlay everything.

## Template skeleton

Drive the nav from a data array so adding a page is a one-line change. Keep the existing labels and i18n keys exactly as the app already uses them.

```vue
<template>
  <div class="app-shell" :class="{ collapsed, 'drawer-open': drawerOpen }">
    <aside class="sidebar" aria-label="Sidebar">
      <div class="sidebar-brand">
        <span class="brand-mark" aria-hidden="true">{{ brandInitial }}</span>
        <div class="brand-text">
          <strong>{{ t('nav.companyName') }}</strong>
          <small>{{ t('nav.subtitle') }}</small>
        </div>
      </div>

      <nav class="sidebar-nav" aria-label="Main">
        <router-link
          v-for="item in navItems"
          :key="item.to"
          :to="item.to"
          class="nav-item"
          :title="collapsed ? item.label : undefined"
          @click="drawerOpen = false"
        >
          <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor"
               stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path :d="item.icon" />
          </svg>
          <span class="nav-label">{{ item.label }}</span>
        </router-link>
      </nav>

      <div class="sidebar-footer">
        <LanguageSwitcher />
        <ProfileMenu ... />   <!-- same props/events as before -->
        <button class="collapse-btn" :aria-expanded="!collapsed" @click="collapsed = !collapsed">
          <span class="sr-only">Toggle sidebar width</span>
        </button>
      </div>
    </aside>

    <div class="drawer-backdrop" v-if="drawerOpen" @click="drawerOpen = false" />

    <div class="app-main">
      <header class="topbar">
        <button class="menu-btn" aria-label="Open navigation" @click="drawerOpen = true">...</button>
      </header>
      <FilterBar />
      <main class="content"><router-view /></main>
    </div>
  </div>
</template>
```

## Script notes

- `navItems` is a `computed` so labels re-translate when the language changes. Give each entry `to`, `label`, `icon` (SVG path data string).
- Active styling: `router-link` adds `router-link-active` (prefix match) and `router-link-exact-active`. Style `.router-link-active` for sections with nested routes, but for the root `/` link use `exact-active-class` or the `exact` approach, otherwise Overview is highlighted on every page. Vue Router sets `aria-current="page"` on exact-active links automatically.
- Persist `collapsed` in `localStorage` inside try/catch (private windows can throw). Default expanded.
- Close the drawer on route change (`@click` above or a `watch` on `route.path`) and on Escape (`keydown` listener added in `onMounted`, removed in `onUnmounted`).

## Layout CSS

```css
.app-shell {
  display: grid;
  grid-template-columns: var(--sidebar-width) minmax(0, 1fr); /* minmax(0) lets tables scroll instead of stretching the page */
  min-height: 100vh;
}
.app-shell.collapsed { grid-template-columns: var(--sidebar-width-collapsed) minmax(0, 1fr); }

.sidebar {
  position: sticky; top: 0; height: 100vh;
  display: flex; flex-direction: column; gap: var(--space-4);
  padding: var(--space-4) var(--space-3);
  background: var(--color-surface);
  border-right: 1px solid var(--color-border);
  overflow-y: auto;
}
.sidebar-nav { display: flex; flex-direction: column; gap: var(--space-1); flex: 1; }

.nav-item {
  display: flex; align-items: center; gap: var(--space-3);
  height: 40px; padding: 0 var(--space-3);
  border-radius: var(--radius-sm);
  color: var(--color-text-muted); font-size: var(--text-sm); font-weight: 500;
  text-decoration: none; transition: background var(--transition), color var(--transition);
}
.nav-item:hover { background: var(--color-surface-muted); color: var(--color-text); }
.nav-item.router-link-exact-active { background: var(--color-accent-soft); color: var(--color-accent); font-weight: 600; }
.nav-icon { width: 20px; height: 20px; flex-shrink: 0; }

.collapsed .nav-label, .collapsed .brand-text { display: none; } /* icon-only rail */

.content { padding: var(--space-6) var(--space-8); max-width: var(--content-max-width); width: 100%; margin: 0 auto; }
```

## Collapse and mobile drawer

```css
@media (max-width: 900px) {
  .app-shell, .app-shell.collapsed { grid-template-columns: minmax(0, 1fr); }
  .sidebar {
    position: fixed; inset: 0 auto 0 0; width: var(--sidebar-width);
    transform: translateX(-100%); transition: transform 200ms ease; z-index: 300;
  }
  .drawer-open .sidebar { transform: none; box-shadow: var(--shadow-lg); }
  .drawer-backdrop { position: fixed; inset: 0; background: rgba(15, 23, 42, 0.4); z-index: 290; }
  .collapse-btn { display: none; }
  .content { padding: var(--space-4); }
}
@media (min-width: 901px) { .menu-btn { display: none; } }
```

On mobile ignore the `collapsed` state (the drawer always shows labels). Make sure `.collapsed .nav-label { display: none }` is scoped to desktop, or the drawer will show icons only.

## z-index map

| Layer | z-index |
|---|---|
| Sticky table headers, topbar | 10-100 |
| Drawer backdrop | 290 |
| Sidebar drawer (mobile) | 300 |
| Dropdowns / profile menu popover | 400 |
| Modals and backdrops | 1000 |

Modals must stay at the top; check any existing modal z-index before assuming this map and raise or lower to match.

## Gotchas

- A profile-menu popover that used to open downward from the header must now open upward or sideways when it lives at the sidebar bottom, or it will be clipped by `overflow-y: auto`. Use `position: fixed` or open it upward.
- The old sticky header offset (`top: 70px`) on filter bars or table headers must become `top: 0` or `var(--topbar-height)`.
- Full-bleed charts sized from `window.innerWidth` ignore the sidebar; size from the container instead.
- Keep `<router-view />` inside a single scroll context (the page), not a nested scroll area, so browser back/scroll restoration still works.
- In a scoped `<style>`, `:global(.app-shell.collapsed) .x` inside an `@media` block can compile wrongly (one run hid the whole shell with `display:none`). Put collapsed-rail rules for child components in a second, unscoped `<style>` block prefixed with the component's root class.
- When several agents or tabs share one browser, screenshots can show the wrong page. For a route-by-route overflow check, load each route in a same-origin iframe at 390px and compare `documentElement.scrollWidth` to `clientWidth`; it is one call for all routes.
- Mobile filter bars that stack every field in one column eat a whole screen. Use a 2-column grid below 900px for short selects.
- A 5-item stat grid in a 4-column layout leaves an orphan tile on its own row; prefer `repeat(auto-fit, minmax(...))` sized so counts divide evenly, or cap at 3 or 5 columns.
