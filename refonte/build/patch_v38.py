# Passe 38 (1/12/2026) : le fond flouté du carrousel (passe 37) gagne l'image du journal, pour un traitement uniforme
# de toutes les images et vidéos (demande de Marin du 1/12). L'image entière sur un fond flouté tiré d'elle-même.
sub("        imgStyle: jsrc ? 'background-image:url(' + encodeURI(jsrc) + ')' : '',",
    "        imgStyle: jsrc ? '--bi:url(' + encodeURI(jsrc) + ')' : '',")
sub('</style>\n</helmet>', '''/* Passe 38 */
.jimg::before,.jimg::after{content:"";position:absolute;background-image:var(--bi);background-position:center;background-repeat:no-repeat}
.jimg::before{inset:-10%;background-size:cover;filter:blur(16px) brightness(.5) saturate(1.15)}
.jimg::after{inset:0;background-size:contain}
.jimg>span{z-index:1}
</style>
</helmet>''')
