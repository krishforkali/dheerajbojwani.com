// One FLUX.2 picture with style references.
// Usage: node --env-file=.env _procedures/tools/flux2.mjs <model> <out> <width> <height> <prompt> [reference ...]
import { writeFile, readFile } from "node:fs/promises";
const [model, out, width, height, prompt, ...refs] = process.argv.slice(2);
const { CLOUDFLARE_ACCOUNT_ID: account, CLOUDFLARE_API_TOKEN: token } = process.env;
const fail = (m) => { console.error("flux2: " + m); process.exit(1); };
if (!account || !token) fail("set CLOUDFLARE_ACCOUNT_ID and CLOUDFLARE_API_TOKEN in .env");
const form = new FormData();
form.append("prompt", prompt);
form.append("width", width);
form.append("height", height);
for (const [i, ref] of refs.entries())
  form.append(`input_image_${i}`, new Blob([await readFile(ref)], { type: "image/jpeg" }), `ref${i}.jpg`);
const res = await fetch(`https://api.cloudflare.com/client/v4/accounts/${account}/ai/run/@cf/black-forest-labs/${model}`,
  { method: "POST", headers: { Authorization: `Bearer ${token}` }, body: form });
const json = await res.json().catch(() => fail(`HTTP ${res.status}`));
if (!json.result?.image) fail((json.errors ?? []).map((e) => e.message).join("; ") || `HTTP ${res.status}`);
await writeFile(out, Buffer.from(json.result.image, "base64"));
