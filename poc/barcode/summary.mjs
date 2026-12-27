// Turns raw decode results into the numbers named in PROTOCOL.md.
export const REQUIRED = ["normal", "small", "blur", "dark", "rotated", "perspective", "glare"];
export const MIN_READ = 18;
export const MAX_MEDIAN_MS = 300;

export function median(values) {
  const sorted = [...values].sort((a, b) => a - b);
  const middle = Math.floor(sorted.length / 2);
  return sorted.length % 2 ? sorted[middle] : (sorted[middle - 1] + sorted[middle]) / 2;
}

export function summarise(rows) {
  return [...new Set(rows.map((r) => r.library))].map((library) => {
    const own = rows.filter((r) => r.library === library);
    const correct = {};
    for (const condition of [...REQUIRED, "combined"]) {
      correct[condition] = own.filter((r) => r.condition === condition && r.read === r.code).length;
    }
    // A covered code cannot be read honestly, so any text returned for it counts as wrong.
    const wrong = own.filter(
      (r) => r.read && (r.read !== r.code || r.condition === "covered")
    ).length;
    const medianMs = median(own.map((r) => r.ms));
    const passed =
      REQUIRED.every((c) => correct[c] >= MIN_READ) && wrong === 0 && medianMs <= MAX_MEDIAN_MS;
    return { library, correct, wrong, medianMs, maxMs: Math.max(...own.map((r) => r.ms)), passed };
  });
}

export function toCsv(rows) {
  const lines = rows.map((r) =>
    [r.library, r.condition, r.code, r.read, r.frames, r.ms.toFixed(1)].join(","));
  return ["library,condition,code,read,frames,ms_per_frame", ...lines].join("\n") + "\n";
}

export function toMarkdown(summary, browserVersion) {
  const names = summary.map((s) => s.library);
  const row = (title, value) => `| ${title} | ${summary.map(value).join(" | ")} |`;
  return [
    "# Barcode benchmark results", "",
    `Chromium ${browserVersion}, 20 codes in each condition.`, "",
    `| Measure | ${names.join(" | ")} |`,
    `|---|${names.map(() => "---").join("|")}|`,
    ...[...REQUIRED, "combined"].map((c) => row(`Read, ${c}`, (s) => `${s.correct[c]} of 20`)),
    row("Wrong codes", (s) => s.wrong),
    row("Median time per frame, ms", (s) => s.medianMs.toFixed(1)),
    row("Longest time per frame, ms", (s) => s.maxMs.toFixed(1)),
    row("Criterion met", (s) => (s.passed ? "Yes" : "No")), "",
  ].join("\n");
}
