// Runs the core workflow in a phone-size browser with a fake camera.
// Usage: node core_workflow.mjs <address of a server with demo data>
import assert from "node:assert/strict";
import { mkdir } from "node:fs/promises";
import { createRequire } from "node:module";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const { chromium, devices } = createRequire(import.meta.url)("playwright");
const folder = dirname(fileURLToPath(import.meta.url));
const address = process.argv[2] || "http://127.0.0.1:8000";
const pictures = join(folder, "tmp", "screenshots");
await mkdir(pictures, { recursive: true });

const browser = await chromium.launch({
  args: ["--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream",
    `--use-file-for-fake-video-capture=${join(folder, "tmp", "camera.mjpeg")}`],
});
try {
  const context = await browser.newContext({ ...devices["Pixel 7"], locale: "ru-RU",
    viewport: { width: 360, height: 740 }, permissions: ["camera"] });
  const page = await context.newPage();
  const errors = [];
  page.on("pageerror", (error) => errors.push(error.message));
  const picture = (name) => page.screenshot({ path: join(pictures, `${name}.png`), fullPage: true });

  await page.goto(address);
  await page.getByLabel("Логин").fill("seller1");
  await page.getByLabel("Пароль").fill("demo-pass-2027");
  await page.getByRole("button", { name: "Войти" }).click();
  await page.getByRole("heading", { name: /Магазин 1/ }).waitFor();
  await picture("daily_list");

  await page.getByRole("link", { name: "Принять товар" }).click();
  const start = Date.now();
  await page.getByRole("button", { name: "Сканировать штрихкод" }).click();
  await page.locator("#selected", { hasText: "Йогурт клубничный" }).waitFor({ timeout: 15000 });
  console.log(`Scanned from the fake camera in ${Date.now() - start} ms`);

  const tomorrow = await page.evaluate(() => {
    const date = new Date(Date.now() + 86400000);
    return date.toLocaleDateString("sv-SE", { timeZone: "Asia/Almaty" });
  });
  await page.getByLabel("Годен до").fill(tomorrow);
  await page.getByLabel("Количество").fill("7");
  await picture("batch_new");
  await page.getByRole("button", { name: "Сохранить" }).click();
  await page.getByText("Сохранено: Йогурт клубничный").waitFor();

  await page.goto(address);
  const card = page.locator(".card", { has: page.getByText("Осталось дней: 1", { exact: true }) });
  await card.getByText("Не успеет продаться").waitFor();
  await card.getByLabel("Количество").fill("7");
  await card.getByRole("button", { name: "Продано" }).click();
  await page.getByText("Записано: Йогурт клубничный").waitFor();
  assert.equal(await card.count(), 0);

  // One barcode on two dishes: the seller chooses the dish, and the earlier choice is cleared.
  await page.getByRole("link", { name: "Принять товар" }).click();
  await page.waitForLoadState("load");
  await page.getByLabel("Или введите штрихкод или название").fill("Кефир");
  await page.getByRole("button", { name: "Кефир 1 л" }).click();
  await page.evaluate(() => { Scanner.scan = async () => "2000000000053"; });
  await page.getByRole("button", { name: "Сканировать штрихкод" }).click();
  await page.getByRole("button", { name: "Салат Оливье" }).waitFor();
  assert.equal(await page.locator("#id_product").inputValue(), "");
  await picture("shared_barcode");
  await page.getByRole("button", { name: "Салат Цезарь" }).click();
  await page.getByLabel("Годен до").fill(tomorrow);
  await page.getByLabel("Количество").fill("4");
  await page.getByRole("button", { name: "Сохранить" }).click();
  await page.getByText("Сохранено: Салат Цезарь").waitFor();

  const overflow = await page.evaluate(
    () => document.documentElement.scrollWidth > document.documentElement.clientWidth);
  assert.equal(overflow, false, "the page scrolls sideways at 360 pixels");
  assert.deepEqual(errors, []);
  console.log("Core workflow passed");
} finally {
  await browser.close();
}
