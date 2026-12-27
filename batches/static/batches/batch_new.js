"use strict";

(() => {
  const searchUrl = document.currentScript.dataset.searchUrl;
  const byId = (id) => document.getElementById(id);
  const [scanButton, camera, search, results, problem] =
    ["scan", "camera", "search", "results", "problem"].map(byId);
  let scanning = null;

  function choose(product) {
    byId("id_product").value = product.id;
    byId("selected").textContent = product.name;
    results.replaceChildren();
    problem.textContent = "";
    byId("id_expiry_date").focus();
  }

  async function find(query) {
    const response = await fetch(`${searchUrl}?q=${encodeURIComponent(query)}`);
    if (!response.ok) throw new Error(`Search failed: ${response.status}`);
    return (await response.json()).products;
  }

  // The number of the request keeps a slow old answer from replacing a newer one.
  let latest = 0;

  function showChoices(products) {
    results.replaceChildren(...products.map((product) => {
      const button = document.createElement("button");
      button.type = "button";
      button.className = "list-group-item list-group-item-action";
      button.textContent = product.name;
      button.addEventListener("click", () => choose(product));
      return button;
    }));
  }

  search.addEventListener("input", async () => {
    const request = ++latest;
    try {
      const products = await find(search.value);
      if (request !== latest) return;
      showChoices(products);
    } catch {
      problem.textContent = "Поиск не работает. Проверьте интернет.";
    }
  });

  scanButton.addEventListener("click", async () => {
    if (scanning) {
      scanning.abort();
      return;
    }
    scanning = new AbortController();
    scanButton.textContent = "Остановить";
    camera.hidden = false;
    problem.textContent = "";
    try {
      const code = await Scanner.scan(camera, scanning.signal);
      if (code) {
        // The code is used only if it is in the catalogue. The seller then checks the name.
        latest++;
        search.value = "";
        const products = (await find(code)).filter((item) => item.barcode === code);
        if (products.length === 1) choose(products[0]);
        else if (products.length > 1) {
          // Several dishes share this code. The earlier choice must not be saved by mistake.
          byId("id_product").value = "";
          byId("selected").textContent = "Выберите товар из списка выше";
          showChoices(products);
        } else problem.textContent = `Код ${code} не найден. Сканируйте ещё раз или введите название.`;
      }
    } catch {
      problem.textContent = "Камера не работает. Введите штрихкод или название.";
    } finally {
      scanning = null;
      scanButton.textContent = "Сканировать штрихкод";
      camera.hidden = true;
    }
  });
})();
