# Passe 34 (1/12/2026) : améliorations visuelles validées par Marin pour la v2 (A, B, E de la revue du 1/12).
# A barres des semaines sous le chiffre d'ouverture, B petit graphique sous chaque chiffre clé, C intertitre par semaine dans le journal, E jauge du seuil d'attribution dans la fiche.
# Textes de C : chaînes existantes EL('Semaine du ', …) et PL(n, 'evt').
# Aucun texte nouveau : tout est aria-hidden, les chiffres restent lus tels quels.

# A : barres des semaines complètes sous « N événements » (la dernière en rouge), suivent les filtres comme le chiffre
sub('<span style="font-size: 15px; line-height: 1.35; color: #d6d3ce; max-width: 48ch;">{{heroLead.note}}</span></span>',
    '<span style="font-size: 15px; line-height: 1.35; color: #d6d3ce; max-width: 48ch;">{{heroLead.note}}</span><span class="hspark" aria-hidden="true"><sc-for list="{{wkSpark}}" as="w" hint-placeholder-count="0"><span style="{{w.style}}"></span></sc-for></span></span>')
# B : chiffres clés (calculés sur toute la base, comme les chiffres)
_kf = ['<span class="sr-only">{{nAll}}</span></span>', '<span class="sr-only">{{nPaysAll}}</span></span>', '<span class="sr-only">{{nAttr}}</span></span>', '<span class="sr-only">{{nWeeks}}</span></span>']
sub(_kf[0], _kf[0] + '<span class="kviz" aria-hidden="true"><span style="{{kfSeuil}}"></span></span>')
sub(_kf[1], _kf[1] + '<span class="kviz kdots" aria-hidden="true"><sc-for list="{{kfPays}}" as="d" hint-placeholder-count="0"><span style="{{d.style}}"></span></sc-for></span>')
sub(_kf[2], _kf[2] + '<span class="kviz" aria-hidden="true"><span style="{{kfAttr}}"></span></span>')
sub(_kf[3], _kf[3] + '<span class="kviz kcols" aria-hidden="true"><sc-for list="{{kfWeeks}}" as="w" hint-placeholder-count="0"><span style="{{w.style}}"></span></sc-for></span>')
sub("    const lw = NWC - 1, lwN = wCounts[lw] || 0, pwN = wCounts[lw - 1] || 0;\n",
    "    const lw = NWC - 1, lwN = wCounts[lw] || 0, pwN = wCounts[lw - 1] || 0;\n"
    "    const wkMax = Math.max(1, ...wCounts.slice(0, NWC));\n"
    "    const wkSpark = wCounts.slice(0, NWC).map((n, i) => ({ style: 'display:block;flex:1;min-width:3px;max-width:14px;height:' + Math.max(6, n / wkMax * 100).toFixed(1) + '%;background:' + (i === lw ? RED : '#4a4845') }));\n"
    "    const wkAll = Array.from({ length: NW }, (_, i) => EVN.filter(e => !e.passe && weekOf(e.date) === i).length), wkAllMax = Math.max(1, ...wkAll);\n"
    "    const kfWeeks = wkAll.map((n, i) => ({ style: 'display:block;flex:1;min-width:3px;max-width:14px;height:' + Math.max(6, n / wkAllMax * 100).toFixed(1) + '%;background:' + (i === lw ? RED : '#4a4845') + (i > lw ? ';opacity:.45' : '') }));\n"
    "    const kN = {}; EVN.forEach(e => { kN[e.seuil] = (kN[e.seuil] || 0) + 1; });\n"
    "    const kGrad = ids => { let a = 0; const tot = EVN.length || 1; return 'linear-gradient(90deg,' + SEUILS.map(sv => { const on = ids.includes(sv.id), b = a + (on ? (kN[sv.id] || 0) : 0) / tot * 100, r = (on ? sv.color : '#2a2a2d') + ' ' + a.toFixed(2) + '% ' + b.toFixed(2) + '%'; a = b; return r; }).join(',') + ',#2a2a2d ' + a.toFixed(2) + '% 100%)'; };\n"
    "    const kfSeuil = 'display:block;height:6px;background:' + kGrad(SEUILS.map(sv => sv.id));\n"
    "    const kfAttr = 'display:block;height:6px;background:' + kGrad(['Confirmé', 'Attribué']);\n"
    "    const kfPays = Array.from({ length: 30 }, (_, i) => ({ style: 'display:block;' + HEX + ';background:' + (i < nPaysAll ? '#dedbd6' : '#2a2a2d') }));\n")
sub("heroStyle, barStyle, heroDots,", "heroStyle, barStyle, heroDots, wkSpark, kfWeeks, kfSeuil, kfAttr, kfPays,")
# C : intertitre par semaine dans le journal (semaine, nombre d'événements de la semaine, barre proportionnelle)
sub('''      <div id="{{e.anchor}}" style="{{e.wrap}}">
        <button class="row jrow"''', '''      <div id="{{e.anchor}}" style="{{e.wrap}}">
        <sc-if value="{{e.wkOn}}" hint-placeholder-val="{{false}}"><div class="jwk"><span>{{e.wk}}</span><span class="jwkn">{{e.wkN}}</span><span class="jwkb"><span style="{{e.wkBar}}"></span></span></div></sc-if>
        <button class="row jrow"''')
sub("      const sameDay = idx > 0 && arr[idx - 1].date === e.date;\n",
    "      const sameDay = idx > 0 && arr[idx - 1].date === e.date;\n"
    "      const wkOf = x => x.passe ? -1 : weekOf(x.date), wi = wkOf(e), wkOn = idx === 0 || wkOf(arr[idx - 1]) !== wi, wkNj = wkOn ? sorted.filter(x => wkOf(x) === wi).length : 0, wkMaxJ = Math.max(1, ...wCounts);\n")
sub("        cat: L(e.cat), seuil: L(e.seuil), seuilStyle:",
    "        wkOn, wk: wi < 0 ? PL(wkNj, 'ant').trim() : EL('Semaine du ', wLab(wi)), wkN: wi < 0 ? '' : PL(wkNj, 'evt'), wkBar: wi < 0 ? 'display:none' : 'display:block;height:100%;width:' + Math.min(100, wkNj / wkMaxJ * 100).toFixed(1) + '%;background:#5a5854',\n"
    "        cat: L(e.cat), seuil: L(e.seuil), seuilStyle:")

# E : jauge du seuil dans la fiche (de non déterminé à confirmé)
sub('''              <span style="font-size: 13px; color: #a3a09a;">{{sel.cat}} - <span style="{{sel.seuilStyle}}">{{sel.seuil}}</span></span>''',
    '''              <span style="display: flex; flex-direction: column; gap: 10px; min-width: 0; flex: 1;"><span style="font-size: 13px; color: #a3a09a;">{{sel.cat}} - <span style="{{sel.seuilStyle}}">{{sel.seuil}}</span></span><span class="fscale" aria-hidden="true"><sc-for list="{{sel.scale}}" as="sc" hint-placeholder-count="0"><span style="{{sc.style}}"></span></sc-for></span></span>''')
sub("      nom: s.nom, cat: L(s.cat), seuil: L(s.seuil), desc: s.desc, passe: s.passe,\n",
    "      nom: s.nom, cat: L(s.cat), seuil: L(s.seuil), desc: s.desc, passe: s.passe,\n"
    "      scale: SEUILS.slice().reverse().map((sv, i, a) => { const k = a.findIndex(x => x.id === s.seuil); return { style: 'display:block;flex:1;height:4px;background:' + (i <= k && s.seuil !== 'Non déterminé' ? COLOR[s.seuil] : '#2a2a2d') + (i === k ? ';box-shadow:0 0 0 1px ' + COLOR[s.seuil] : '') }; }),\n")
sub('</style>\n</helmet>', '''/* Passe 34 */
.hspark{display:flex;align-items:flex-end;gap:3px;height:34px;width:min(260px,70vw);margin-top:6px}
.kviz{display:flex;align-items:flex-end;height:24px;margin:2px 0 4px;max-width:240px}
.kviz>span:only-child{flex:1}
.kdots{display:grid;grid-template-columns:repeat(15,9px);grid-auto-rows:10px;gap:3px;align-content:end;align-items:stretch}
.kcols{gap:3px}
.fscale{display:flex;gap:3px;max-width:180px}
.jwk{display:flex;align-items:center;gap:14px;padding:22px 0 10px;border-bottom:1px solid #262628;font-size:11px;letter-spacing:.16em;text-transform:uppercase;color:#a3a09a}
.jwkn{font-family:'IBM Plex Mono',monospace;letter-spacing:.04em;color:#dedbd6}
.jwkb{flex:0 1 160px;height:3px;background:#1c1c1e}
@media (max-width:760px){.kdots{grid-template-columns:repeat(15,7px);grid-auto-rows:8px;gap:2px}}
</style>
</helmet>''')
