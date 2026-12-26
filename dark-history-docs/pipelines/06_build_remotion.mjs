// alignment.json + gorseller -> renders/mini_video.mp4 (sessiz)
import {spawnSync} from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import {fileURLToPath} from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const EP = path.join(ROOT, "episodes", "ep001_constantinople_what_if");
const REM = path.join(ROOT, "templates", "remotion");
const pub = path.join(EP, "renders", "public");
fs.mkdirSync(pub, {recursive: true});
const a = JSON.parse(fs.readFileSync(path.join(EP, "audio", process.env.TAG || "mini_pilot", "alignment.json"), "utf-8"));
const props = path.join(EP, "renders", "props.json");
fs.writeFileSync(props, JSON.stringify({...a, shots: JSON.parse(fs.readFileSync(path.join(EP, "shots.json"), "utf-8"))}), "utf-8");
const args = ["remotion", "render", "src/index.jsx", "Doc", path.join(EP, "renders", "mini_video.mp4"), `--props=${props}`, `--public-dir=${pub}`, "--muted", "--log=error", "--concurrency=4"];
const base = "/opt/pw-browsers";
if (fs.existsSync(base)) {
  const d = fs.readdirSync(base).find((n) => n.startsWith("chromium_headless_shell-"));
  const exe = d && ["chrome-linux/headless_shell", "chrome-headless-shell-linux64/chrome-headless-shell"].map((p) => path.join(base, d, p)).find(fs.existsSync);
  if (exe) args.push(`--browser-executable=${exe}`);
}
const win = process.platform === "win32";
const r = spawnSync(win ? "npx.cmd" : "npx", args, {cwd: REM, stdio: "inherit", shell: win});
process.exit(r.status ?? 1);
