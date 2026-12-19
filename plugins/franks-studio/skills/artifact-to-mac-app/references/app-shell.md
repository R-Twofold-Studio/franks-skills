# Wiring an artifact page as a desktop app

The `desktop` capability's full types: `describe_capabilities(capability="desktop", types=true)`. Read them if you need anything beyond what's here. Facts this file relies on:

- `await claude.use("desktop")` gives the full API only inside the installed app's window. Everywhere else it gives an object holding just `install`, or `null`. So check `desktop?.app` (or the module you need), never just `desktop`.
- App name = the page's `<title>`, cut to 50 chars. A name that looks like another app's gets " (Artifact)" added.
- `desktop.app.dock.setIcon(pngDataUrl)`: a square PNG, 16 to 1024 px, under 256 KB, called while the page loads. Claude uses it exactly as drawn.
- `window.setOptions(...)` must get *identical* options on every load. Different options rebuild the window and reload the page, which would loop forever.
- Menus, Dock badge, icon and window options need no permission. Global shortcuts, the menu bar/tray item, notifications, overlays and file/command access do (see "Extras").
- Permission prompts only work from a user action (a click). Never call a permission-needing API bare on load.

## 1. Manifest tag (only if extras need permissions)
Put it in `<head>` and list exactly the permissions the page calls:
```html
<script type="application/json" id="claude-artifacts-manifest">{"permissions": ["shortcuts"]}</script>
```
With no extras, leave the tag out.

## 2. The app shell script
Add one module script near the end of `<body>`. Adapt the names; keep the structure.
```html
<script type="module">
// icon from icon_tool.py export (data:image/png;base64,...)
const APP_ICON = "data:image/png;base64,...";

// browser tab icon too, so the page and the app look like one thing
const fav = Object.assign(document.createElement("link"), { rel: "icon", href: APP_ICON });
document.head.appendChild(fav);

const desktop = await claude.use("desktop");

if (desktop?.app) {
  // inside the installed app
  document.documentElement.classList.add("in-app");
  desktop.app.dock.setIcon(APP_ICON).catch(console.error);

  // same options every load, or the window reload-loops
  desktop.window.setOptions({
    titleBarStyle: "hiddenInset", dragHeight: 40,
    width: 1000, height: 700, minWidth: 640, minHeight: 480,
    backgroundColor: "#ffffff"          // match the page background (no white flash)
  }).catch(console.error);

  // app menu: keep editMenu so Cmd+C/V/X work; add only real commands
  desktop.Menu.setApplicationMenu([
    { role: "editMenu" },
    // { label: "View", submenu: [{ label: "Refresh", accelerator: "CmdOrCtrl+R", click: refresh }] },
    { role: "windowMenu" }
  ]).catch(console.error);
} else {
  // browser / Claude panel: offer Install or Open
  const btn = document.getElementById("app-install");
  const offer = (state) => {
    if (!btn || state === "opened" || state === "cancelled") return;
    const open = state === "installed" && desktop.install.open;
    if (open || state === "available") {
      btn.hidden = false;
      btn.textContent = open ? "Open app" : "Install as app";
      btn.onclick = () => desktop.install[open ? "open" : "request"]().then(offer, console.error);
    } else {
      btn.hidden = true;
    }
  };
  offer(await desktop?.install.state());
}
</script>
```
Put the button in the page's existing header or toolbar, styled like the page's own secondary buttons:
```html
<button id="app-install" hidden>Install as app</button>
```

## 3. Mac-style window CSS
With `hiddenInset`, the traffic lights sit over the page's top-left corner. Only in the app, give the top bar room and make it draggable:
```css
.in-app .topbar {               /* the page's own header element */
  padding-left: 80px;           /* clear the traffic lights */
  min-height: 40px;
  app-region: drag; -webkit-app-region: drag;
}
.in-app .topbar button, .in-app .topbar input, .in-app .topbar a, .in-app .topbar select {
  app-region: no-drag; -webkit-app-region: no-drag;
}
```
If the page has no header, add a thin empty `.in-app`-only drag strip at the top. Don't redesign the page.

Translucent background: add `vibrancy: "sidebar"` (or `"under-window"`) to the options **only** if the page has a sidebar or a plain neutral background that can be transparent (`.in-app body { background: transparent }`). Otherwise keep `backgroundColor`. `visualEffectState` needs `vibrancy`.

## 4. Dock badge (only when meaningful)
If the app tracks a count the user cares about (unread, due today, items in an inbox), show it and keep it updated:
```js
desktop?.app?.dock.setBadge(count ? String(count) : "");
```
It only shows while the app runs from its Dock tile. Skip it for apps with no natural count.

## 5. Extras (ask first; each needs a permission)
| Extra | Permission | API | Note |
|---|---|---|---|
| Global hotkey | `shortcuts` | `globalShortcut.register("Alt+Shift+K", fn)` | 2+ modifiers + key |
| Menu bar item | `menu-bar` | `tray.set({icon, menu})` | icon: black-on-transparent template PNG, 18 pt high; set on every load |
| Notifications | `notifications` | `notification.show({body})` | plain text ≤300 chars |
| Floating widget | `overlay` | `setOptions({frame:false, transparent:true, alwaysOnTop:true})` | — |
| Files / commands | `full-access` | `fs`, `childProcess`, `shell` | Only works on artifacts from the person's own org. Warn the user: once allowed, the page can change files and run commands without asking. Prefer `shell.trashItem` over `fs.rm`, and have the page show what it will delete or run, then wait for a button press first. |

Request permissions behind a button (`desktop.permissions.request([...])` from a click), check `desktop.permissions.state(name)` before use, and show what the app can't do if one is `"denied"`, with a button calling `desktop.permissions.manage()`.

## 6. Declaration and publishing order
- `read_declaration(slug)` → take the existing `capabilities` object and add `desktop: {}` (keep everything else; the argument replaces the whole declaration).
- Existing artifact gaining the capability: `declare_capabilities` **first**, then publish the page code.
- Brand-new artifact: publish first, then declare.
- Publish with `edit_version` for a small change (pass `shared_live` if `read` isn't `owner`), or `publish_version` with the whole page. For a multi-file artifact, edit `index.html` with `path`.
