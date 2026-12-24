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

## Add OpenBot

Puts your [OpenBot](https://github.com/openbot-hub/openbot) agents above your threads, using [t3-openbot](https://github.com/MateuszJuszczyk/t3-openbot) by [@jooszczyk](https://x.com/jooszczyk).

![OpenBot agents in the T3 Code sidebar, with sample data](media/openbot.png)

This lives on the `openbot` branch, so `main` stays without it.

This version changes these things from t3-openbot:

- **Bots in threads work on WSL too.** Each connected machine has its own switch, instead of only the local one.
- **Pixel avatars.** Each bot gets a creature drawn from its OpenBot seed and color. The eyes blink while it works and dim when it fails.
- **T3 Code's own model picker.** Bots use the same picker as threads, with the provider rail, search, favorites and effort column.
- **Same look as threads.** The OpenBot home and bot chats get the dithered backdrops, and the home lists your bots in dashboard cards.

You also need [bun](https://bun.sh), and macOS, Linux or WSL with systemd. On Windows, run this inside WSL:

```sh
git clone --branch openbot https://github.com/esau-morais/t3c-home
cd t3c-home
node install.mjs --openbot
node t3code/scripts/install-openbot-proxy-agent.mjs
```

The second command starts a small local service that connects T3 Code to OpenBot. Add `--uninstall` to remove it.

Then:

1. On Windows, copy `t3code/apps/web/dist` from WSL to a Windows folder.
2. Choose that `dist` folder in **View → Use Custom Frontend…**.
3. In OpenBot, turn on **Server settings → Members → Publish this server**.
4. Choose **Connect OpenBot** in T3 Code's sidebar and sign in.
5. Pick machines under **@ bots in threads on**, in the sliders menu next to "OpenBot". The connector only reaches this computer and its WSL.

OpenBot is a separate app under its own [noncommercial license](https://github.com/openbot-hub/openbot/blob/main/LICENSE). The installer downloads its source to build the chat view.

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
| `patches/t3c-openbot.patch` | Optional OpenBot layer. Applies on top of `t3c-home.patch` |
| `install.mjs [dir] [--openbot]` | Clone, patch, build, add the theme. Never overwrites an existing checkout or theme |
| `theme/` | Theme JSON and its image, copied to `~/.t3/userdata/themes` |
| `art/` | Python scripts that made the images |

In the patched checkout, start at `apps/web/src/components/home/HomeDashboard.tsx` and `apps/web/src/components/sidebar/SidebarEnvironmentSwitcher.tsx`.

**To move to a newer T3 Code version:**

1. Clone the new tag and run `git apply --3way` with the patch. Fix any conflicts.
2. Run `vp i`, then `vp run check` on the changed files and `vp build` in `apps/web`. The three `ThreadDetailsPanel.browser` tests fail by design: they expect that panel to start open.
3. Save `git diff --binary <new-tag> -- apps/web` over the patch and update `T3CODE_VERSION`. Leave out `home/personal/`.
4. Stage that, apply `t3c-openbot.patch` with `git apply --3way`, and save only its own changes back to it.

## License

[MIT](LICENSE), same as T3 Code. The OpenBot patch is based on [t3-openbot](https://github.com/MateuszJuszczyk/t3-openbot), which has no license file. Not affiliated with T3 Tools or OpenBot.
