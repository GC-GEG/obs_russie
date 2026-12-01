# Passe 35 (1/12/2026) : carte plus lisible, validée par Marin. Sur téléphone, regroupements numérotés, plus petits et plus espacés (ne se chevauchent plus).
# Partout, aéronefs et frappes de navires non déterminés ou suspectés plus petits et à moitié transparents, sans halo (attribués et confirmés inchangés). Aucun texte nouveau.
sub("      const sz = nc ? Math.round(sz0 * 0.72) : sz0;\n",
    "      const deb = !sel && (e.cat === 'Aéronef' || e.cat === 'Frappes de navires') && (e.seuil === 'Non déterminé' || e.seuil === 'Suspecté');\n"
    "      const sz = nc || deb ? Math.round(sz0 * (deb ? 0.66 : 0.72)) : sz0;\n")
sub("        hex: 'position:absolute;inset:0;' + (nc ? HEXP : HEX) + (sel ? ';background:#ffffff' : ';--c:' + c + ';--f:' + FILL[e.seuil] + (sz >= 18 || e.passe ? '' : DOT(e.seuil))) + (nc && !sel ? ';opacity:.8' : ''),",
    "        hex: 'position:absolute;inset:0;' + (nc ? HEXP : HEX) + (sel ? ';background:#ffffff' : ';--c:' + c + ';--f:' + FILL[e.seuil] + (sz >= 18 || e.passe ? '' : DOT(e.seuil))) + (nc && !sel ? ';opacity:.8' : deb ? ';opacity:.5' : ''), n: '',")
sub("    const glows = pts.filter(o => GLOW[o.e.seuil] &&", "    const glows = pts.filter(o => GLOW[o.e.seuil] && !((o.e.cat === 'Aéronef' || o.e.cat === 'Frappes de navires') && o.e.seuil === 'Suspecté') &&")
sub("      const n = g.m.length, sz = Math.round(20 + 4.4 * Math.sqrt(n)),", "      const n = g.m.length, sz = Math.round(Math.min(38, 20 + 2.6 * Math.sqrt(n))),")
sub("        hex: 'position:absolute;inset:0;' + HEX + ';background:#cfcbc3',\n        core: 'position:absolute;inset:7%;' + HEX + ';background:linear-gradient(to top,' + bands.join(',') + ')'\n",
    "        hex: 'position:absolute;inset:0;' + HEX + ';background:#cfcbc3', n: String(n),\n        core: 'position:absolute;inset:7%;' + HEX + ';background:linear-gradient(to top,' + bands.join(',') + ');opacity:.85'\n")
sub("const G = [], DG = 24;", "const G = [], DG = 34;")
sub('<path d="{{p.g}}" fill-rule="evenodd"></path></svg></button>\n        </sc-for>\n        <div id="fx"', '<path d="{{p.g}}" fill-rule="evenodd"></path></svg><span class="ptn" aria-hidden="true">{{p.n}}</span></button>\n        </sc-for>\n        <div id="fx"')
sub('</style>\n</helmet>', '''.ptn{position:absolute;inset:0;display:grid;place-items:center;font-family:'IBM Plex Mono',monospace;font-size:12px;font-weight:600;color:#fff;text-shadow:0 0 3px #000,0 0 6px #000;pointer-events:none}
.ptn:empty{display:none}
.clu{filter:drop-shadow(0 0 5px rgba(0,0,0,.55))!important}
</style>
</helmet>''')
# Noms des pays les plus visés posés sur les hexagones (passe 33) : sans fond noir, qui faisait penser à un bouton (remarque de Marin du 1/12), seulement un halo sombre plus marqué
sub("(l.f ? ';z-index:6;padding:3px 4px 3px 6px;background:rgba(17,17,19,.86);color:#b9b6b0' : '')", "(l.f ? ';z-index:6;color:#c9c5bd;text-shadow:0 0 3px #111113,0 0 3px #111113,0 0 6px #111113,0 0 10px #111113' : '')")
