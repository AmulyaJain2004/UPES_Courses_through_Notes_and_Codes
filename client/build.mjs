// Vercel build: renders the Django site in ../web to static HTML in dist/.
// Needs uv; installs it when the build machine does not have it.
import { execSync } from "node:child_process";
import { homedir } from "node:os";
import { join, resolve } from "node:path";

const WEB_DIRECTORY = resolve("..", "web");
const OUTPUT_DIRECTORY = resolve("dist");

function findUv() {
  try {
    execSync("uv --version", { stdio: "ignore" });
    return "uv";
  } catch {
    execSync("curl -LsSf https://astral.sh/uv/install.sh | sh", { stdio: "inherit" });
    return join(homedir(), ".local", "bin", "uv");
  }
}

function runInWeb(command) {
  execSync(command, {
    cwd: WEB_DIRECTORY,
    stdio: "inherit",
    env: { ...process.env, DJANGO_SETTINGS_MODULE: "config.settings.build" },
  });
}

const uv = findUv();
runInWeb(`${uv} sync --locked --no-dev`);
runInWeb(`${uv} run --no-sync python manage.py build_static_site --output "${OUTPUT_DIRECTORY}"`);
