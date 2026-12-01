# Passe 37 (1/12/2026) : pistes 1 à 5 validées par Marin (« ok pour les 5 »).
# 1 chronologie : ligne de moyenne en pointillé. 2 « Pays les plus visés » : le survol d'un pays allume son contour sur la carte.
# 3 carrousel : image entière sur un fond flouté tiré d'elle-même (les images livrées sans bandes noires en profitent pleinement).
# 4 journal : les événements ajoutés depuis sept jours ont la date en rouge et un petit hexagone. 5 ouverture : la dernière semaine allumée sur la carte de fond.
# IT et ES : nouvelles chaînes dans refonte/i18n/i18n_production.py.

# 1. Moyenne en pointillé dans la chronologie (moyenne par jour au pas d'un jour, par semaine au pas d'une semaine)
sub("const slotGrid = 'display:grid;", "const slotGrid = 'position:relative;display:grid;")
sub("    const wLab = i => { const d = dateOfDay(weekStartDay(i)); return d.getDate() + ' ' + MOIS[d.getMonth()]; };\n",
    "    const avgW = fullW.reduce((a, b) => a + b, 0) / Math.max(1, fullW.length), avgC = byDay ? avgW / 7 : avgW;\n"
    "    const avgLine = avgW > 0 ? 'bottom:' + (5 + (byDay && slotW >= 21 ? 19 : 0) + Math.max(0, avgC / perRow * (HXC + 4) - 2)).toFixed(1) + 'px' : 'display:none';\n"
    "    const avgLabS = avgW > 0 ? (scD ? 'left:auto;right:8px' : '') : 'display:none';\n"
    "    const avgLab = 'Moyenne : ' + avgC.toFixed(1).replace('.', ',') + (byDay ? ' par jour' : ' par semaine');\n"
    "    const wLab = i => { const d = dateOfDay(weekStartDay(i)); return d.getDate() + ' ' + MOIS[d.getMonth()]; };\n")
sub('''          </div>
        </sc-for>
      </div>
      <div id="sk-wk"''', '''          </div>
        </sc-for>
        <span class="cavg" aria-hidden="true" style="{{avgLine}}"></span><span class="cavg-l" aria-hidden="true" style="{{avgLabS}}">{{avgLab}}</span>
      </div>
      <div id="sk-wk"''')
sub("chronoStats, slots, slotGrid,", "chronoStats, slots, slotGrid, avgLine, avgLab, avgLabS,")

# 2. Survol d'un pays du classement : son contour s'allume sur la carte (souris et clavier, sans changer le cadrage)
sub('''<path d="{{occ}}" fill="url(#hatchM)" stroke="#dd203c" stroke-opacity=".8" stroke-width=".9" vector-effect="non-scaling-stroke"></path>
        </svg>''', '''<path d="{{occ}}" fill="url(#hatchM)" stroke="#dd203c" stroke-opacity=".8" stroke-width=".9" vector-effect="non-scaling-stroke"></path>
          <path class="chov" d="M0,0" fill="#dd203c" fill-opacity=".12" stroke="#ea4d62" stroke-width="1.6" stroke-linejoin="round" vector-effect="non-scaling-stroke"></path>
        </svg>''')
sub('<button class="row" sc-camel-on-click="{{r.pick}}" aria-pressed="{{r.on}}" style="{{r.style}}">',
    '<button class="row rkrow" data-cn="{{r.name}}" sc-camel-on-click="{{r.pick}}" aria-pressed="{{r.on}}" style="{{r.style}}">')
sub('''  componentDidMount() {
''', '''  componentDidMount() {
    // Classement des pays : le survol (souris) ou le focus (clavier) d'un pays allume son contour sur la carte
    const cHov = el => {
      const p = document.querySelector('#carte .chov'), D = this.state.data;
      if (!p) return;
      const l = el && D ? paysLabels(D).find(x => x.name === el.getAttribute('data-cn')) : null;
      if (l && l.rings && l.rings.length) { p.setAttribute('d', l.rings.map(q => 'M' + q.r.map(c => c[0] + ',' + c[1]).join('L') + 'Z').join('')); p.classList.add('on'); }
      else p.classList.remove('on');
    };
    document.addEventListener('pointerover', e => { if (e.pointerType === 'mouse') cHov(e.target && e.target.closest ? e.target.closest('.rkrow[data-cn]') : null); });
    document.addEventListener('focusin', e => { const el = e.target && e.target.closest ? e.target.closest('.rkrow[data-cn]') : null; cHov(el && el.matches(':focus-visible') ? el : null); });
''')

# 3. Carrousel : l'image entière (contain) sur un fond flouté tiré d'elle-même, plus d'aplats noirs
sub('''            <img src="{{m.src}}" alt="{{m.alt}}" loading="lazy" style="position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; display: block;">''',
    '''            <img src="{{m.src}}" alt="{{m.alt}}" loading="lazy" style="position: absolute; inset: 0; width: 100%; height: 100%; object-fit: contain; display: block;">''')
sub('''<video class="lazyv" data-src="{{m.src}}" data-poster="{{m.poster}}" aria-label="{{m.alt}}" muted loop playsinline preload="none" style="position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; display: block;">''',
    '''<video class="lazyv" data-src="{{m.src}}" data-poster="{{m.poster}}" aria-label="{{m.alt}}" muted loop playsinline preload="none" style="position: absolute; inset: 0; width: 100%; height: 100%; object-fit: contain; display: block;">''')
sub('''        <span style="position: relative; display: block; width: 100%; aspect-ratio: 9 / 10; background: #161618; overflow: hidden;">
          <sc-if value="{{m.isImg}}"''', '''        <span style="position: relative; display: block; width: 100%; aspect-ratio: 9 / 10; background: #161618; overflow: hidden;">
          <span class="mbg" aria-hidden="true" style="{{m.bg}}"></span>
          <sc-if value="{{m.isImg}}"''')
sub("        isImg: !vid, isVideo: vid, src: md.src, alt: md.alt || e.nom,\n",
    "        isImg: !vid, isVideo: vid, src: md.src, alt: md.alt || e.nom,\n"
    "        bg: (u => u ? 'background-image:url(\"' + u + '\")' : 'display:none')(vid ? ((mx => mx ? 'https://image.mux.com/' + mx[1] + '/thumbnail.webp?width=360&time=1' : '')(/stream\\.mux\\.com\\/([^/?#.]+)/.exec(md.src || ''))) : md.src),\n")

# 4. Journal : événements ajoutés depuis sept jours (même fenêtre que le bouton de la carte), date en rouge et petit hexagone
sub("        dateStyle: 'width:92px;flex:none;font-family:\\'IBM Plex Mono\\',monospace;font-size:12.5px;color:#a3a09a;opacity:' + (sameDay ? 0 : 1),",
    "        dateStyle: 'width:92px;flex:none;font-family:\\'IBM Plex Mono\\',monospace;font-size:12.5px;color:' + (FRESH.has(e.id) ? '#ea4d62' : '#a3a09a') + ';opacity:' + (sameDay ? 0 : 1),\n        fr: FRESH.has(e.id) ? 'jfresh' : '', frT: FRESH.has(e.id) ? 'Nouveau : ' : '',")
sub('<button class="row jrow" sc-camel-on-click="{{e.pick}}"', '<button class="row jrow {{e.fr}}" sc-camel-on-click="{{e.pick}}"')
sub('<span class="jmain"><span class="jtitle">{{e.nom}}</span>', '<span class="jmain"><span class="jtitle"><span class="sr-only">{{e.frT}}</span>{{e.nom}}</span>')

# 5. Ouverture : les événements de la dernière semaine complète s'allument sur la carte de fond, les autres s'éteignent
sub('<span class="hdot" style="{{h.style}}">', '<span class="{{h.cls}}" style="{{h.style}}">')
sub("      return { style: 'left:' + xy[0] + '%;top:' + xy[1] + '%;background:radial-gradient(closest-side,' + c + '3a,'",
    "      const hot = !e.passe && weekOf(e.date) === NWC - 1;\n      return { cls: hot ? 'hdot hot' : 'hdot cold', style: 'left:' + xy[0] + '%;top:' + xy[1] + '%;background:radial-gradient(closest-side,' + c + (hot ? 'b0,' : '3a,')")

sub('</style>\n</helmet>', '''/* Passe 37 */
.cavg{position:absolute;left:0;right:0;height:0;border-top:1px dashed rgba(243,241,236,.5);pointer-events:none;z-index:2}
.cavg-l{position:absolute;left:8px;top:6px;z-index:2;display:flex;align-items:center;gap:8px;pointer-events:none;font-family:'IBM Plex Mono',monospace;font-size:10.5px;letter-spacing:.06em;color:#c9c5bd;white-space:nowrap;text-shadow:0 0 3px #0b0b0c,0 0 6px #0b0b0c}
.cavg-l::before{content:"";width:22px;border-top:1px dashed rgba(243,241,236,.6)}
#carte .chov{opacity:0;transition:opacity .2s;pointer-events:none}
#carte .chov.on{opacity:1}
.mbg{position:absolute;inset:-10%;background-size:cover;background-position:center;filter:blur(16px) brightness(.5) saturate(1.15);transform:translateZ(0)}
.jfresh .jdot{box-shadow:0 0 0 3px rgba(221,32,60,.28)}
.jfresh .jtitle::before{content:"";display:inline-block;width:7px;height:7px;margin:0 10px 4px 0;background:#dd203c;clip-path:polygon(25% 0,75% 0,100% 50%,75% 100%,25% 100%,0 50%);vertical-align:middle}
.hdot.hot{z-index:2;width:64px;height:64px;margin:-32px 0 0 -32px}
.hdot.hot>span{inset:24px}
.hdot.cold{filter:saturate(.3) brightness(.45)}
@media (max-width:760px){.hdot.hot{width:44px;height:44px;margin:-22px 0 0 -22px}.hdot.hot>span{inset:16px}}
</style>
</helmet>''')
