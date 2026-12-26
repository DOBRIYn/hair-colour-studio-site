// Studio Ansatz: Dauer, Preis, Nachwachsen, ein Jahr, freie Zeiten. Getestet in test.js
(function (g) {
  const node = typeof module !== 'undefined', K = node ? require('./gemeinsam/kit.js') : g.K, X = node ? require('./daten.js') : g.AN, R = {}; if (node) module.exports = R; else g.R = R;
  R.WACHS = .245; // cm je Woche
  R.leistung = (t, o) => { const [, m, p] = X.L[t], [, fm, fp] = X.LAENGE[o.len], plus = o.gef && t !== 'glossing' ? 15 : 0, min = K.hoch(m * fm * (o.dicht ? 1.15 : 1) + plus, 15), preis = K.nah(p * fp * (o.dicht ? 1.1 : 1) + plus, 5); return { min, preis, max: K.nah(preis * 1.15, 5) } };
  R.unterschied = o => o.grau ? 4 : Math.max(1, Math.abs(o.ziel - o.nat));
  R.ansatzWoche = (t, o) => { const w = X.L[t][3]; return w >= 1 ? 99 : Math.max(4, Math.floor(3 / (R.WACHS * R.unterschied(o) * (1 - w)))) };
  R.halt = (t, ton) => X.TON[ton][1] * (t === 'voll' ? 1.6 : 1);
  R.tonRest = (t, ton, w) => 100 * Math.exp(-w / R.halt(t, ton)); R.tonWoche = (t, ton) => Math.floor(-R.halt(t, ton) * Math.log(.55));
  R.folge = { voll: 'ansatz', ansatz: 'ansatz', straehnen: 'straehnen', balayage: 'balayage', glossing: 'glossing' };
  R.jahr = (t, o, ohneTon) => { const e = [{ w: 0, t, ...R.leistung(t, o) }], gross = Math.min(R.ansatzWoche(t, o), 26), ton = R.tonWoche(t, o.ton), f = R.folge[t], q = { ...o, gef: false }; let lg = 0, lt = 0; for (let w = 1; w < 52; w++) { if (w - lg >= gross) { e.push({ w, t: f, ...R.leistung(f, q) }); lg = lt = w } else if (!ohneTon && w - lt >= ton && gross - (w - lg) > 3) { e.push({ w, t: 'glossing', ...R.leistung('glossing', q) }); lt = w } } return { e, n: e.length, summe: e.reduce((s, x) => s + x.preis, 0), std: e.reduce((s, x) => s + x.min, 0) / 60 } };
  // nächster Besuch: was zuerst dran ist
  R.naechster = (t, o) => { const e = R.jahr(t, o).e[1]; return e || null };
  // Geht das online? sonst erst reden
  R.stopp = (t, o, p = {}) => { const h = o.ziel - o.nat; if (p.jung) return 'jung'; if (p.reakt) return 'reakt'; if (t === 'glossing') return ''; if (o.gef && h >= 2) return 'gefaerbt'; if (h >= 4) return 'weit'; return '' };
  R.sinn = (t, o) => (t === 'balayage' || t === 'straehnen') && o.ziel <= o.nat && !o.grau ? 'dunkler' : '';
  // ---- Öffnungszeiten und Stühle
  R.auf = d => { const w = d.getDay(); return w < 2 || K.feiertag(d) ? null : w === 6 ? [540, 900] : [540, 1080] };
  R.stuehle = d => { const a = R.auf(d); if (!a) return []; return [0, 1, 2].map(s => { const z = K.zufall('ansatz' + K.iso(d) + s), voll = z(), l = []; let t = a[0]; if (voll < .16) return l; while (t < a[1] - 60) { if (z() < .30) t += [30, 60, 90, 120][Math.floor(z() * 4)]; const m = [60, 90, 120, 165, 195][Math.floor(z() * 5)]; if (t + m + 10 > a[1]) break; const was = { 60: 'Glossing', 90: 'Ansatzfarbe', 120: 'Vollfarbe', 165: 'Strähnen', 195: 'Balayage' }[m]; l.push({ v: t, b: t + m, was }); t = Math.ceil((t + m + 10) / 30) * 30 } return l }) };
  R.passt = (d, t, min) => { const a = R.auf(d); if (!a || t < a[0] || t + min + 10 > a[1]) return -1; return R.stuehle(d).findIndex(l => l.every(x => t + min + 10 <= x.v || t >= x.b + 10)) };
  R.zeiten = (d, min) => { const a = R.auf(d), l = []; if (a) for (let t = a[0]; t + min + 10 <= a[1]; t += 30) if (R.passt(d, t, min) >= 0) l.push(t); return l };
  R.fenster = (min, ab = 1, n = 9) => { const l = []; for (let i = ab; i < ab + 42 && l.length < n; i++) { const d = K.plus(K.heute(), i), z = R.zeiten(d, min); if (z.length) l.push({ d, iso: K.iso(d), z }) } return l };
  R.dauer = m => { const h = Math.floor(m / 60), r = m % 60; return h ? `${h} Std.${r ? ` ${r} Min.` : ''}` : `${m} Min.` };
})(typeof window !== 'undefined' ? window : globalThis);
