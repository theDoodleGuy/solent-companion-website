// Turns out/*.html into PNGs at twice size, with clear corners.
const { chromium } = require("playwright"); const fs = require("fs"); const path = require("path");
(async () => {
  const dir = path.join(__dirname, "out");
  const b = await chromium.launch({ executablePath: process.env.CHROME || undefined });
  for (const f of fs.readdirSync(dir).filter((f) => f.endsWith(".html"))) {
    const p = await b.newPage({ viewport: { width: 460, height: 820 }, deviceScaleFactor: 2 });
    await p.goto("file://" + path.join(dir, f)); await p.evaluate(() => document.fonts.ready);
    await p.locator("body > div").first().screenshot({ path: path.join(dir, f.replace("html", "png")), omitBackground: true });
    await p.close();
  }
  await b.close();
})();
