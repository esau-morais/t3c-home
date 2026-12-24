#!/usr/bin/env node
// Clones T3 Code at the pinned tag, applies the patch, builds the web app and adds the theme.
// Usage: node install.mjs [checkout-dir] [--openbot]   (default: ./t3code)
import { spawnSync } from "node:child_process";
import { copyFileSync, existsSync, mkdirSync, readFileSync } from "node:fs";
import { homedir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const root = dirname(fileURLToPath(import.meta.url));
const tag = readFileSync(join(root, "T3CODE_VERSION"), "utf8").trim();
const args = process.argv.slice(2);
const openbot = args.includes("--openbot");
const checkout = resolve(args.find((arg) => !arg.startsWith("--")) ?? join(root, "t3code"));
const patches = ["t3c-home.patch", ...(openbot ? ["t3c-openbot.patch"] : [])];

function run(command, args, cwd) {
  console.log(`\n> ${command} ${args.join(" ")}`);
  // `vp` is a .cmd shim on Windows, which needs a shell. Its arguments are all fixed words.
  const shell = process.platform === "win32" && command === "vp";
  const { status, error } = spawnSync(command, args, { cwd, stdio: "inherit", shell });
  if (error || status !== 0) {
    console.error(`\nFailed: ${command} ${args.join(" ")}${error ? ` (${error.message})` : ""}`);
    process.exit(1);
  }
}

if (openbot && process.platform === "win32") {
  console.error("Run this inside WSL: the OpenBot build and its connector don't run on Windows.");
  process.exit(1);
}

if (existsSync(checkout)) {
  console.error(`${checkout} already exists. Remove it or pass another folder.`);
  process.exit(1);
}

// autocrlf=false keeps the files byte-for-byte as the patch expects them.
run("git", ["clone", "-c", "core.autocrlf=false", "--depth", "1", "--branch", tag, "https://github.com/pingdotgg/t3code.git", checkout]);
for (const patch of patches) {
  run("git", ["apply", "--whitespace=nowarn", join(root, "patches", patch)], checkout);
}
run("vp", ["i"], checkout);
if (openbot) run("node", ["scripts/build-openbot-embed.mjs"], checkout);
run("vp", ["build"], join(checkout, "apps", "web"));

const themes = join(process.env.T3CODE_HOME ?? join(homedir(), ".t3"), "userdata", "themes");
mkdirSync(themes, { recursive: true });
for (const file of ["t3c-home.json", "t3c-home.png"]) {
  const target = join(themes, file);
  if (existsSync(target)) console.log(`Kept your existing ${target}`);
  else copyFileSync(join(root, "theme", file), target);
}

console.log(`
Done. In T3 Code:
  1. View > Use Custom Frontend... (tap Alt on Windows and Linux to show the menu)
  2. Paste: ${join(checkout, "apps", "web", "dist")}
  3. Trust and Use, then pick "T3C Home" in Settings > Appearance
`);
if (openbot) {
  console.log(`Start the OpenBot connector, which runs from this checkout:
  node ${join(checkout, "scripts", "install-openbot-proxy-agent.mjs")}
`);
}
