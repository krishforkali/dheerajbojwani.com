// Builds the Vercel preview copy. The files in site/ are never changed.
import fs from "node:fs";
import path from "node:path";

fs.rmSync("dist", { recursive: true, force: true });
fs.cpSync("site", "dist", { recursive: true });
if (fs.existsSync("preview-only")) fs.cpSync("preview-only", "dist", { recursive: true });

// Full links to the main server become preview links, so reviewers stay on Vercel.
const live = /\b(href|src)(\s*=\s*)(["'])(?:https?:)?\/\/(?:www\.)?dheerajbojwani\.com(?:\/(?!\/)|(?=\3))/gi;
// Enquiry forms must not send real enquiries from the preview.
const guard =
  '<script>document.addEventListener("submit",function(e){e.preventDefault();e.stopImmediatePropagation();' +
  'alert("Preview site: forms are switched off here.")},true);' +
  'HTMLFormElement.prototype.submit=function(){alert("Preview site: forms are switched off here.")};</script>';

// The main server fills in <!--#include --> lines; do the same for the preview.
const include = /<!--\s*#include\s+(?:virtual|file)\s*=\s*"([^"]+)"\s*-->/gi;
function expand(text, dir, depth = 0) {
  if (depth > 5) return text;
  return text.replace(include, (_, ref) => {
    const file = path.join("dist", ref.startsWith("/") ? ref : path.posix.join("/", dir, ref));
    return fs.existsSync(file) ? expand(fs.readFileSync(file, "latin1"), dir, depth + 1) : "";
  });
}
const stamp = String(Math.floor(Date.now() / 1000));

let count = 0;
function walk(dir) {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const file = path.join(dir, entry.name);
    if (entry.isDirectory()) { walk(file); continue; }
    if (!/\.html?$/i.test(entry.name)) continue;
    // latin1 keeps every byte of the original file, whatever its encoding
    let text = fs.readFileSync(file, "latin1");
    text = expand(text, path.relative("dist", dir).split(path.sep).join("/"));
    text = text.replace(/<\?php\s+echo\s+time\(\);\s*\?>/gi, stamp);
    text = text.replace(/<(a|img|script|link|area|source|iframe)\b[^>]*>/gi, (tag) =>
      /rel\s*=\s*["']?(canonical|alternate)/i.test(tag) ? tag : tag.replace(live, "$1$2$3/"));
    text = /<head\b[^>]*>/i.test(text) ? text.replace(/<head\b[^>]*>/i, (h) => h + guard) : guard + text;
    fs.writeFileSync(file, text, "latin1");
    count++;
  }
}
walk("dist");

// Include fragments are already merged into the pages; do not serve .php files.
(function prune(dir) {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const file = path.join(dir, entry.name);
    if (entry.isDirectory()) prune(file);
    else if (/\.php$/i.test(entry.name)) fs.rmSync(file);
  }
})("dist");

// The links page and CSV show preview addresses. site/ keeps the main-server ones.
const preview = process.env.PREVIEW_URL || "https://dheerajbojwanicom.vercel.app";
for (const name of ["all-live-links.html", "for-krish.html", "all-live-links.csv", "for-krish.csv"]) {
  const file = path.join("dist", name);
  let text = fs.readFileSync(file, "utf8").replace(/https:\/\/www\.dheerajbojwani\.com\//g, preview + "/");
  // walk() already made the hrefs relative; show the full preview address there too
  text = text.replace(/(<a class="link" href=")\//g, "$1" + preview + "/");
  fs.writeFileSync(file, text, "utf8");
}
console.log("preview built:", count, "pages");
