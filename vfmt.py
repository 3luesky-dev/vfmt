"""Serve the vfmt interface on this device. All input stays in the browser."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HOST = "127.0.0.1"
PORT = 5000

PAGE = r"""<!doctype html>
<html lang="id">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>3luesky | vmt</title>
<style>
*{box-sizing:border-box}
body{margin:0;background:#0b1019;color:#f1f5ff;font:16px/1.5 system-ui,sans-serif}
main{max-width:700px;margin:auto;padding:24px 16px 48px}
header,.actions{display:flex;align-items:center;justify-content:space-between;gap:12px}
strong{font:bold 26px monospace;letter-spacing:-1px}
span{color:#61e5bf;font-size:14px}
h1{font-size:25px;margin:28px 0 4px}
h2{font-size:20px;margin:0}
p,small{color:#adbed5;margin:0 0 16px}
section{padding:18px;background:#141e2e;border:1px solid #293953;border-radius:18px;margin-top:16px}
label{font-weight:600;display:block}
input,textarea{display:block;width:100%;background:#090f19;color:inherit;border:1px solid #40506b;border-radius:10px;font:16px/1.6 monospace;padding:12px;margin:6px 0 16px}
textarea{resize:vertical}
[hidden]{display:none!important}
:focus-visible{outline:2px solid #61e5bf}
button{font:inherit;font-weight:650;border:0;border-radius:10px;padding:12px;color:inherit;background:#2b3950;cursor:pointer}
#check{flex:1;background:#61e5bf;color:#09241e}
#message{color:#ffc780}
#stats{display:grid;grid-template-columns:repeat(2,1fr);gap:8px;margin:12px 0}
#stats div{padding:10px;background:#0b1321;border-radius:10px;color:#adbed5;font-size:14px}
b{display:block;color:#fff;font-size:22px}
ul{padding:0;list-style:none;margin:0}
li{padding:9px 0;border-top:1px solid #293953;overflow-wrap:anywhere}
body{background:#070e20;background-image:radial-gradient(ellipse at 12% 0%,#35435c 0%,transparent 38%),radial-gradient(ellipse at 75% 8%,#28364e 0%,transparent 35%),radial-gradient(ellipse at 45% 20%,#18253d 0%,transparent 50%);background-attachment:fixed;min-height:100vh}
header{padding:20px 0 12px}header strong{font:700 25px system-ui,sans-serif;letter-spacing:-1px}header em{font-style:normal;color:#657b9e}header span{font-size:42px;color:#a3b2ca;line-height:1}
section{background:#101b30eF;border-color:#293b59;border-radius:16px}
input,textarea{background:#080f20;border-color:#344663}
.actions{display:grid;grid-auto-flow:column;grid-auto-columns:1fr;gap:8px}
button{background:#223450;border:1px solid #344967;font-size:13px;min-height:48px;padding:10px 5px;line-height:1.3}
#check{background:#4269aa;color:#fff;border-color:#6385bd}
#stats div{background:#0a1427}
:focus-visible{outline-color:#8eb5f5}
#copyStatus{margin:8px 0 0;font-size:13px;color:#a9c4ed}
#copyStatus:empty{display:none}
</style>
<main>
<header><strong>3luesky <em>|</em> vmt</strong><span>☁</span></header>
<h1>Validator</h1>
<section>
<label for="expiry">Expiry (MM/YY)</label>
<input id="expiry" placeholder="MM/YY" autocomplete="off" spellcheck="false">
<label for="rows">Data uji</label>
<small>Data sintetis · ID + label</small>
<textarea id="rows" rows="5" autocomplete="off" autocorrect="off" spellcheck="false" placeholder="ID label"></textarea>
<div id="message" role="alert"></div>
<div class="actions"><button id="demo" type="button">Data uji</button><button id="check">Validasi</button><button id="clear">Bersihkan</button></div>
</section>
<section id="result" hidden tabindex="-1">
<h2>Hasil validasi</h2>
<div id="stats"></div>

<div class="actions"><button id="copyOk">Salin Hasil Lolos</button><button id="copyDup">Salin Duplikat</button></div>
<p id="copyStatus" role="status"></p>
<textarea id="manualCopy" readonly hidden aria-label="Salinan hasil"></textarea>
<ul id="details"></ul>
</section>
</main>
<script>
'use strict';
const el = id => document.getElementById(id);
const fixtures = new Set(['0000000000000000|12/27|123','0000000000000018|12/27|456']);
let okCopy = [], dupCopy = [];
el('demo').onclick = () => {
  resetResult();
  el('expiry').value = '12/27';
  el('rows').value = '0000000000000000 123\n0000000000000018 456\n0000000000000000 123';
};
async function copyRows(rows) {
  if (!rows.length) { el('copyStatus').textContent = 'Tidak ada hasil.'; return; }
  const value = rows.join('\n');
  try {
    await navigator.clipboard.writeText(value);
    el('copyStatus').textContent = 'Berhasil disalin.';
  } catch {
    const field = el('manualCopy');
    field.hidden = false;
    field.value = value;
    field.focus();
    field.select();
    el('copyStatus').textContent = 'Pilih Salin pada menu browser.';
  }
}
el('copyOk').onclick = () => copyRows(okCopy);
el('copyDup').onclick = () => copyRows(dupCopy);
function exportRow(id, expiry, label, row) {
  const value = id + '|' + expiry + '|' + label;
  return fixtures.has(value) ? value : 'Baris ' + row + ' · •••• ' + id.slice(-4);
}
// Remove invisible formatting marks without joining fields or lines.
function cleanText(text) {
  return text.replace(/[\u00ad\u061c\u180e\u200b-\u200f\u202a-\u202e\u2060-\u2064\u2066-\u206f\ufeff]/g, '');
}
function cleanField(field) {
  const original = field.value;
  const cleaned = cleanText(original);
  if (original === cleaned) return;
  const start = cleanText(original.slice(0, field.selectionStart)).length;
  const end = cleanText(original.slice(0, field.selectionEnd)).length;
  field.value = cleaned;
  field.setSelectionRange(start, end);
}
for (const field of [el('expiry'), el('rows')]) {
  field.addEventListener('input', () => cleanField(field));
}
function luhn(id) {
  let sum = 0;
  for (let i = 0; i < id.length; i++) {
    let digit = Number(id[id.length - 1 - i]);
    if (i % 2) digit *= 2;
    sum += digit > 9 ? digit - 9 : digit;
  }
  return sum % 10 === 0;
}
function resetResult() {
  el('result').hidden = true;
  okCopy = []; dupCopy = [];
  el('manualCopy').value = ''; el('manualCopy').hidden = true;
  el('copyStatus').textContent = '';
  for (const id of ['stats', 'details', 'message']) el(id).replaceChildren();
}
function clearAll() {
  resetResult();
  el('expiry').value = el('rows').value = '';
}
window.addEventListener('pagehide', clearAll);
el('clear').onclick = () => { clearAll(); el('expiry').focus(); };
el('check').onclick = () => {
  resetResult();
  cleanField(el('expiry'));
  cleanField(el('rows'));
  if (!/^(0[1-9]|1[0-2])\/[0-9]{2}$/.test(el('expiry').value.trim())) {
    el('message').textContent = 'Masukkan expiry dalam format MM/YY.';
    el('expiry').focus();
    return;
  }
  const expiry = el('expiry').value.trim();
  const seen = new Map(), blocked = new Set(), notes = [];
  let total = 0, errors = 0, duplicates = 0, conflicts = 0;
  for (const raw of el('rows').value.split('\n')) {
    const line = raw.trim();
    if (!line) continue;
    if (line.toUpperCase() === 'END') break;
    total++;
    const parts = line.split(/\s+/);
    const [id, label] = parts;
    let issue = '';
    if (parts.length !== 2) issue = 'Perlu ID dan label';
    else if (!/^[0-9]{16}$/.test(id)) issue = 'ID harus 16 digit';
    else if (!luhn(id)) issue = 'Luhn gagal';
    else if (!/^[0-9]{3}$/.test(label)) issue = 'Label harus 3 digit';
    if (issue) {
      errors++;
      notes.push('Baris ' + total + ' · ' + issue);
    } else if (seen.has(id)) {
      const first = seen.get(id);
      if (first.label === label) { duplicates++; dupCopy.push(exportRow(id, expiry, label, total)); }
      else { conflicts++; blocked.add(id); }
      notes.push('Baris ' + total + (first.label === label ? ' · Duplikat baris ' : ' · Konflik dengan baris ') + first.row);
    } else seen.set(id, {label, row: total});
  }
  if (!total) {
    el('message').textContent = 'Masukkan setidaknya satu baris data.';
    el('rows').focus();
    return;
  }
  el('expiry').value = el('rows').value = '';
  const output = seen.size - blocked.size;
  for (const [name, value] of Object.entries({'Total input':total,'Total output':output,'ID unik':seen.size,'Format salah':errors,'Duplikat identik':duplicates,'Konflik':conflicts})) {
    const box = document.createElement('div'), count = document.createElement('b');
    count.textContent = value;
    box.append(count, name);
    el('stats').append(box);
  }
  function detail(text) {
    const li = document.createElement('li');
    li.textContent = text;
    el('details').append(li);
  }
  for (const [id, first] of seen) {
    if (!blocked.has(id)) {
      okCopy.push(exportRow(id, expiry, first.label, first.row));
      detail('Baris ' + first.row + ' · •••• ' + id.slice(-4) + ' · Lolos');
    }
  }
  notes.forEach(detail);
  el('result').hidden = false;
  el('result').focus();
};
</script>
</html>""".encode("utf-8")


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        if self.headers.get("Host") != f"{HOST}:{PORT}" or self.path != "/":
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy",
                         "default-src 'none'; script-src 'unsafe-inline'; "
                         "style-src 'unsafe-inline'; form-action 'none'; "
                         "frame-ancestors 'none'; base-uri 'none'")
        self.send_header("Content-Length", str(len(PAGE)))
        self.end_headers()
        self.wfile.write(PAGE)


if __name__ == "__main__":
    try:
        with ThreadingHTTPServer((HOST, PORT), Handler) as server:
            print(f"Buka http://{HOST}:{PORT}/ di browser HP. Ctrl+C untuk berhenti.", flush=True)
            server.serve_forever()
    except KeyboardInterrupt:
        pass
    except OSError as exc:
        raise SystemExit(f"Server tidak bisa berjalan di {HOST}:{PORT} ({exc}).")
