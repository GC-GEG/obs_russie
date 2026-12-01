# Production avant la v2 (1/12/2026) : le fond flouté du carrousel seul, repris de la passe 37 (même code), pour publier
# les médias livrés sans bandes avant le 16/12. Production = passes 2 à 32, 36 et ce fichier.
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

sub('</style>\n</helmet>', '''/* Carrousel : fond flouté (passe 37) */
.mbg{position:absolute;inset:-10%;background-size:cover;background-position:center;filter:blur(16px) brightness(.5) saturate(1.15);transform:translateZ(0)}
</style>
</helmet>''')
