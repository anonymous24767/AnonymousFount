const defaultText = "The night has teeth.";
const faces = new Map(collection.map(face => [face.slug, face]));
const faceSelect = document.querySelector("#face-select");
const themeSelect = document.querySelector("#theme-select");
const sample = document.querySelector(".sample");
const text = document.querySelector("#sample-text");
const sizeControl = document.querySelector("#size-control");
const grid = document.querySelector("#specimen-grid");
const desktopDownload = document.querySelector("#desktop-download");
const webDownload = document.querySelector("#web-download");

function showTheme() {
  const theme = faces.get(themeSelect.value);
  sample.dataset.palette = theme.slug;
  document.querySelector("#theme-name").textContent = theme.theme;
  const swatches = Object.entries(theme.colors).map(([role, color]) => {
    const chip = document.createElement("span");
    chip.className = "swatch";
    chip.setAttribute("role", "img");
    chip.setAttribute("aria-label", `${role} ${color}`);
    chip.title = `${role} ${color}`;
    chip.style.setProperty("--swatch", color);
    return chip;
  });
  sample.querySelector(".swatches").replaceChildren(...swatches);
}

function showFace() {
  const face = faces.get(faceSelect.value);
  text.dataset.face = face.slug;
  document.querySelector("#active-category").textContent = face.category;
  document.querySelector("#face-description").textContent = face.description;
  desktopDownload.href = `fonts/${face.slug}.ttf`;
  desktopDownload.setAttribute("aria-label", `Download ${face.name} as TTF`);
  webDownload.href = `fonts/${face.slug}.woff2`;
  webDownload.setAttribute("aria-label", `Download ${face.name} as WOFF2`);
  for (const card of grid.children) {
    card.setAttribute("aria-pressed", String(card.dataset.face === face.slug));
  }
}

function updateSize() {
  const size = Number(sizeControl.value);
  text.style.setProperty("--sample-size", `${size}px`);
  document.querySelector("#size-display").value = `${size} px`;
}

for (const face of collection) {
  faceSelect.add(new Option(face.name, face.slug));
  themeSelect.add(new Option(face.theme, face.slug));
  const card = document.createElement("button");
  card.type = "button";
  card.className = "specimen-card";
  card.dataset.face = face.slug;
  for (const [className, label] of [
    ["card-category", face.category], ["card-sample", "Aa 07"],
    ["card-name", face.name], ["card-theme", face.theme],
  ]) {
    const part = document.createElement("span");
    part.className = className;
    part.textContent = label;
    if (className === "card-sample") part.setAttribute("aria-hidden", "true");
    card.append(part);
  }
  card.addEventListener("click", () => {
    faceSelect.value = face.slug;
    themeSelect.value = face.slug;
    showFace();
    showTheme();
    faceSelect.focus({ preventScroll: true });
    document.querySelector("#type-tester").scrollIntoView();
  });
  grid.append(card);
}

faceSelect.addEventListener("change", showFace);
themeSelect.addEventListener("change", showTheme);
sizeControl.addEventListener("input", updateSize);
document.querySelector("#reset-text").addEventListener("click", () => {
  text.value = defaultText;
  text.focus();
});
showFace();
showTheme();
updateSize();
