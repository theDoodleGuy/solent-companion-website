// Everything here is an extra: the page reads and works without it.
document.documentElement.classList.replace("no-js", "js");

// Red light: the whole page in red, as the app does at night.
// There's a button in the header and another beside the words about it.
const lamps = document.querySelectorAll(".lamp");
for (const lamp of lamps) {
  lamp.addEventListener("click", () => {
    const on = document.documentElement.classList.toggle("night");
    for (const each of lamps) each.setAttribute("aria-pressed", String(on));
  });
}

// The boat sails the pencil line as you scroll.
const sheet = document.getElementById("sheet");
const boat = document.getElementById("boat");
const line = document.getElementById("track");
if (sheet && boat && line) {
  const points = line.getAttribute("d").slice(1).split("L").map((p) => p.split(" ").map(Number));
  const last = points[points.length - 1];
  let waiting = false;
  const sail = () => {
    waiting = false;
    const box = sheet.getBoundingClientRect();
    if (box.bottom < 0) return;
    const y = Math.min(Math.max(((innerHeight * 0.55 - box.top) / box.width) * 1720, points[0][1]), last[1]);
    const i = Math.max(1, points.findIndex((p) => p[1] >= y));
    const [a, b] = [points[i - 1], points[i]];
    const k = b[1] > a[1] ? Math.min(1, Math.max(0, (y - a[1]) / (b[1] - a[1]))) : 1;
    boat.setAttribute("transform", `translate(${a[0] + (b[0] - a[0]) * k} ${a[1] + (b[1] - a[1]) * k})`);
  };
  const soon = () => {
    if (!waiting) requestAnimationFrame(sail);
    waiting = true;
  };
  addEventListener("scroll", soon, { passive: true });
  addEventListener("resize", soon);
  sail();
}
