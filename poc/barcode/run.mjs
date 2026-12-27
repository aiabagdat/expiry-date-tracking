// Decodes every frame in Chromium and writes results/results.csv and results/summary.md.
import { createServer } from "node:http";
import { mkdir, readFile, writeFile } from "node:fs/promises";
import { dirname, extname, join, normalize } from "node:path";
import { fileURLToPath } from "node:url";
import { createRequire } from "node:module";
import { summarise, toCsv, toMarkdown } from "./summary.mjs";

const { chromium } = createRequire(import.meta.url)("playwright");
const root = dirname(fileURLToPath(import.meta.url));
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
  await page.goto(`http://127.0.0.1:${server.address().port}/bench.html`);
  const rows = await page.evaluate(() => runBenchmark());
  const summary = summarise(rows);
  await mkdir(join(root, "results"), { recursive: true });
  await writeFile(join(root, "results", "results.csv"), toCsv(rows));
  const markdown = toMarkdown(summary, browser.version());
  await writeFile(join(root, "results", "summary.md"), markdown);
  console.log(markdown);
} finally {
  await browser.close();
  server.close();
}
