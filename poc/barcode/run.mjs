// Decodes the frames in Chromium and writes results/<name>_results.csv and <name>_summary.md.
// Usage: node run.mjs <name> [--single], where --single repeats the round 1 method.
import { createServer } from "node:http";
import { mkdir, readFile, writeFile } from "node:fs/promises";
import { dirname, extname, join, normalize } from "node:path";
import { fileURLToPath } from "node:url";
import { createRequire } from "node:module";
import { summarise, toCsv, toMarkdown } from "./summary.mjs";

const { chromium } = createRequire(import.meta.url)("playwright");
const folder = dirname(fileURLToPath(import.meta.url));
const root = join(folder, "../..");
const name = process.argv[2] || "local";
const pipeline = !process.argv.includes("--single");
const types = { ".html": "text/html", ".js": "text/javascript", ".wasm": "application/wasm",
  ".png": "image/png", ".json": "application/json" };

const server = createServer(async (request, response) => {
  try {
    const path = normalize(new URL(request.url, "http://localhost").pathname);
    const body = await readFile(join(root, path));
    response.writeHead(200, { "Content-Type": types[extname(path)] || "text/plain" });
    response.end(body);
  } catch {
    response.writeHead(404).end();
  }
});
await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));

const browser = await chromium.launch();
try {
  const page = await browser.newPage();
  await page.goto(`http://127.0.0.1:${server.address().port}/poc/barcode/bench.html`);
  const rows = await page.evaluate((mode) => runBenchmark(mode), pipeline);
  const summary = summarise(rows);
  await mkdir(join(folder, "results"), { recursive: true });
  await writeFile(join(folder, "results", `${name}_results.csv`), toCsv(rows));
  const markdown = toMarkdown(summary, browser.version());
  await writeFile(join(folder, "results", `${name}_summary.md`), markdown);
  console.log(markdown);
} finally {
  await browser.close();
  server.close();
}
