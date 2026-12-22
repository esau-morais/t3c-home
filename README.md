# t3c-home

A home dashboard, machine switcher and dithered look for the [T3 Code](https://github.com/pingdotgg/t3code) desktop app.

[![Home dashboard, switching machines, and sending a prompt in T3 Code](media/demo.webp)](media/demo.mp4)

<sub>Recorded with sample data. Click for full quality.</sub>

## What you get

- **Home dashboard** under the new-thread box: running agents, your GitHub PRs, CI failures, usage limits, activity, and the CPU, memory and disk of each machine. Hide any card with **Customize**.
- **Machine switcher** at the bottom of the sidebar. Shows once you have two machines connected.
- **Dithered backdrops** on home and in threads.
- **Small fixes**: messages fade out above the composer instead of showing under it, buttons have layered shadows, usage limits show below the thread composer, and the thread details panel starts closed.

It's a patch to the web app only. Your server, threads and settings stay as they are.

## Install

You need Git, Node, [Vite+](https://viteplus.dev) (`vp`), and the T3 Code desktop app at the version in [`T3CODE_VERSION`](T3CODE_VERSION). PR cards need the [GitHub CLI](https://cli.github.com) signed in on each machine.

```sh
git clone https://github.com/esau-morais/t3c-home
cd t3c-home
node install.mjs
```

Then, in T3 Code:

1. Open **View → Use Custom Frontend…** (tap <kbd>Alt</kbd> first on Windows and Linux).
2. Paste the `dist` path the installer printed and choose **Trust and Use**.
3. Pick **T3C Home** in **Settings → Appearance**.

To undo it, choose **View → Restore Bundled Frontend**.

> A custom frontend runs with your desktop permissions. Read the [patch](patches/t3c-home.patch) before you trust it.

## Use your own backdrop

The demo uses Glaze 1 from [Raycast Wallpapers](https://www.raycast.com/wallpapers), which isn't included here. Download any image, then dither it over the theme's image (needs Python and `pip install pillow`):

```sh
python art/dither_image.py wallpaper.png ~/.t3/userdata/themes/t3c-home.png --mono --colors 5 --spread 64
```

Add `--gamma 1.4` if it's too bright, or drop `--mono` to keep color.

For a different image on home, put a CSS file in `t3code/apps/web/src/components/home/personal/` that overrides the background from [`home.css`](patches/t3c-home.patch), then run `vp build` in `t3code/apps/web`.

## For agents

| Path | What it is |
| --- | --- |
| `T3CODE_VERSION` | T3 Code release tag the patch applies to |
| `patches/t3c-home.patch` | Every source change, all under `apps/web` |
| `install.mjs [dir]` | Clone, patch, build, add the theme. Never overwrites an existing checkout or theme |
| `theme/` | Theme JSON and its image, copied to `~/.t3/userdata/themes` |
| `art/` | Python scripts that made the images |

In the patched checkout, start at `apps/web/src/components/home/HomeDashboard.tsx` and `apps/web/src/components/sidebar/SidebarEnvironmentSwitcher.tsx`.

**To move to a newer T3 Code version:**

1. Clone the new tag and run `git apply --3way` with the patch. Fix any conflicts.
2. Run `vp i`, then `vp run check` on the changed files and `vp build` in `apps/web`. The three `ThreadDetailsPanel.browser` tests fail by design: they expect that panel to start open.
3. Save `git diff --binary <new-tag> -- apps/web` over the patch and update `T3CODE_VERSION`. Leave out `home/personal/`.

## License

[MIT](LICENSE), same as T3 Code. Not affiliated with T3 Tools.
