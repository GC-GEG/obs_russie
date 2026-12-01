# Passe 33 (1/12/2026) : sept corrections visuelles validées par Marin pour la v2.
# 1 date sur chaque ligne du journal sur téléphone, 2 filtres par type sur une ligne qui défile (téléphone),
# 3 ligne « Seuil d'attribution » retirée de la légende sous la carte (doublon du panneau des filtres),
# 4 barres « Pays les plus visés » découpées par seuil, 5 noms des pays les plus visés toujours portés sur la carte,
# 6 « N événements au JJ.MM.AAAA » dans la chronologie (chaîne existante PL(n, 'evt')), 7 pictogramme du type dans le journal.

# 3 : la première ligne de légende (seuils) est retirée du balisage
sub('''      <div style="display: flex; flex-wrap: wrap; align-items: center; gap: 8px 20px; margin-top: 12px; font-size: 12.5px; color: #dedbd6;">
        <span class="lg-h" style="font-size: 10.5px; letter-spacing: .18em; text-transform: uppercase; color: #a3a09a;">Seuil d'attribution</span>
        <sc-for list="{{legend}}" as="l" hint-placeholder-count="4">
          <span style="display: inline-flex; align-items: center; gap: 8px;"><span style="{{l.gw}}"><span class="hx" style="{{l.sw}}"></span></span>{{l.label}}</span>
        </sc-for>
      </div>
      <div class="lg-types" style="display: flex; flex-wrap: wrap; align-items: center; gap: 8px 18px; margin-top: 8px;''', '''      <div class="lg-types" style="display: flex; flex-wrap: wrap; align-items: center; gap: 8px 18px; margin-top: 12px;''')

# 7 : pictogramme du type devant la catégorie, dans le journal
sub('<span class="jmeta"><span>{{e.cat}}</span>', '<span class="jmeta"><span class="jcat"><svg class="jgly" sc-camel-view-box="0 0 24 24" aria-hidden="true" style="{{e.gs}}"><path d="{{e.g}}" fill-rule="evenodd"></path></svg>{{e.cat}}</span>')
sub("        cat: L(e.cat), seuil: L(e.seuil), seuilStyle: 'color:' + (e.seuil === 'Non déterminé' ? '#b9b6b0' : c),\n",
    "        cat: L(e.cat), seuil: L(e.seuil), seuilStyle: 'color:' + (e.seuil === 'Non déterminé' ? '#b9b6b0' : c),\n"
    "        g: (GLYPH[CATKEY[e.cat]] || GLYPH.nc)[0], gs: (GLYPH[CATKEY[e.cat]] || GLYPH.nc)[1] ? 'fill:none;stroke:#8f8c86;stroke-width:2.4;stroke-linecap:round;stroke-linejoin:round' : 'fill:#8f8c86;stroke:none',\n")

# 4 : barres des pays découpées par seuil (mêmes couleurs que les hexagones)
sub("    base.filter(inWeek).forEach(e => paysOf(e).forEach(p => m.set(p, (m.get(p) || 0) + 1)));\n",
    "    const mS = new Map();\n"
    "    base.filter(inWeek).forEach(e => paysOf(e).forEach(p => { m.set(p, (m.get(p) || 0) + 1); const o = mS.get(p) || {}; o[e.seuil] = (o[e.seuil] || 0) + 1; mS.set(p, o); }));\n")
sub("        bar: 'display:block;height:100%;width:' + (n / rmax * 100) + '%;background:' + (on ? RED : '#8a8884') + ';transition:width .5s cubic-bezier(.2,.7,.2,1),background-color .2s',\n",
    "        bar: 'display:block;height:100%;width:' + (n / rmax * 100) + '%;background:' + (on ? RED : (o => { let a = 0; return 'linear-gradient(90deg,' + SEUILS.filter(s => o[s.id]).map(s => { const b = a + o[s.id] / n * 100, r = s.color + ' ' + a.toFixed(2) + '% ' + b.toFixed(2) + '%'; a = b; return r; }).join(',') + ')'; })(mS.get(name) || {})) + ';transition:width .5s cubic-bezier(.2,.7,.2,1)',\n")

# 5 : un pays parmi les plus visés garde son nom même sans place libre : posé sur son repère, sur un fond sombre, au-dessus des hexagones
sub("          return null; // aucune place libre : l'étiquette attend le zoom plutôt que d'être à moitié cachée\n",
    "          // pays parmi les cinq plus visés : posé sur son repère, sur fond sombre, si aucune autre étiquette n'y est\n"
    "          if (rk.slice(0, 5).some(r => r[0] === l.name) && !placed.some(q => Math.abs(q[0] - x) < w2 + q[2] + 6 && Math.abs(q[1] - y) < 15)) { placed.push([x, y, w2]); this.labBoxes.push([x - w2, y - 8, x + w2, y + 8]); return { name: l.name, x: x / wPx * 100, y: y / hPx * 100, f: true }; }\n"
    "          return null; // aucune place libre : l'étiquette attend le zoom plutôt que d'être à moitié cachée\n")
sub("mapLabels.push({ name: l.name, style: 'left:' + x.toFixed(2) + '%;top:' + y.toFixed(2) + '%' }); });",
    "mapLabels.push({ name: l.name, style: 'left:' + x.toFixed(2) + '%;top:' + y.toFixed(2) + '%' + (l.f ? ';z-index:6;padding:3px 4px 3px 6px;background:rgba(17,17,19,.86);color:#b9b6b0' : '') }); });")
sub("      const lkey = key + '|' + ASP.toFixed(3);\n", "      const lkey = key + '|' + ASP.toFixed(3) + '|' + rk.slice(0, 5).map(r => r[0]).join(',');\n")

# 6 : « 126 événements au 29.11.2026 »
sub("    const cumLabel = doneN + EL(' au ',", "    const cumLabel = PL(doneN, 'evt') + EL(' au ',")

# 1, 2, 7 : styles
sub('</style>\n</helmet>', '''/* Passe 33 */
.jcat{display:inline-flex;align-items:center;gap:6px}
.jgly{width:12px;height:12px;flex:none}
@media (max-width:760px){
  .jrow .jd{opacity:1!important}
  .tnav{flex-wrap:nowrap!important;overflow-x:auto;overscroll-behavior-x:contain;scrollbar-width:none;-webkit-overflow-scrolling:touch;-webkit-mask-image:linear-gradient(90deg,#000 calc(100% - 36px),transparent);mask-image:linear-gradient(90deg,#000 calc(100% - 36px),transparent);padding-right:28px!important}
  .tnav::-webkit-scrollbar{display:none}
  .navbtn{flex:none;white-space:nowrap}
}
</style>
</helmet>''')
