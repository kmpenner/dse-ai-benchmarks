// BiblIndex quotation search, run INSIDE a www.biblindex.org tab (Claude in Chrome
// javascript_tool) after Cloudflare has been passed. Same-origin fetch reuses the
// clearance cookie; curl/requests cannot.
//
// Paste this whole file, then call e.g.:
//   await biblindexRef({book: 29, sc: 8, sv: 1, ec: 8, ev: 1})            // Isa 8:1
//   await biblindexRef({book: 29, sc: 8, sv: 1, ec: 8, ev: 4}, {bible: 3})  // LXX Isa 8:1-4
//   await biblindexFetch({'quotations_filters[keywords]': 'Hexapla', action: 'submit'})
// Results are kept in window.__bx; read them out in slices with biblindexSlice().

async function biblindexFetch(params, maxPages = 100) {
  const base = new URLSearchParams(params);
  base.delete('quotations_filters[scrollTop]');
  base.delete('page');
  const rows = [];
  let hdr, total = null;
  for (let pg = 1; pg <= maxPages; pg++) {
    // Page 1 needs action=submit; later pages use ?page=N without it (site's own links).
    if (pg > 1) { base.delete('action'); base.set('page', String(pg)); }
    const res = await fetch('/en/quotations/search?' + base);
    const d = new DOMParser().parseFromString(await res.text(), 'text/html');
    if (/Just a moment|challenge-platform/.test(d.title + d.body.innerHTML.slice(0, 2000)))
      throw new Error('Cloudflare challenge: ask the user to pass it in this tab, then retry');
    if (total === null) {
      const m = d.body.innerText.match(/(\d[\d ,.]*)\s+quotations?\b/i);
      total = m ? +m[1].replace(/\D/g, '') : 0;
    }
    const t = d.querySelector('table');
    if (!t) break;
    hdr = hdr || [...t.querySelectorAll('thead th')].map(x => x.innerText.trim().replace(/\s*[↑↓]$/, ''));
    [...t.querySelectorAll('tbody tr')]
      .map(tr => [...tr.querySelectorAll('td')].map(td => td.innerText.replace(/\s+/g, ' ').trim()))
      .filter(r => r.join('').trim())
      .forEach(r => rows.push(Object.fromEntries(hdr.map((h, i) => [h, r[i] ?? '']))));
    if (!d.querySelector('.pagination a[rel=next]')) break;
  }
  window.__bx = rows;
  return { total, count: rows.length, columns: hdr };
}

// One or more passages. refs: {book, sc, sv, ec, ev} or an array of them.
// bible: reference Bible id (omit = all Bibles). extra: any other quotations_filters[...] keys.
async function biblindexRef(refs, { bible, extra = {} } = {}) {
  const p = { action: 'submit', ...extra };
  if (bible) p['quotations_filters[bible]'] = String(bible);
  [].concat(refs).forEach((r, i) => {
    const k = f => `quotations_filters[sequences][${i}][${f}]`;
    p[k('book')] = String(r.book);
    if (r.sc != null) p[k('startChapter')] = String(r.sc);
    if (r.sv != null) p[k('startVerse')] = String(r.sv);
    p[k('endChapter')] = String(r.ec ?? r.sc ?? '');
    p[k('endVerse')] = String(r.ev ?? r.sv ?? '');
  });
  return biblindexFetch(p);
}

// Tool output is size-limited: pull rows out ~40 at a time as JSON.
function biblindexSlice(start = 0, n = 40) {
  return JSON.stringify((window.__bx || []).slice(start, start + n));
}
