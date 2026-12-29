cd /home/claude/insel && npx esbuild film.js --bundle --minify --target=es2020 --outfile=short/o.js --log-level=warning && python3 - <<'E'
j=open('short/o.js').read().replace('</script','<\\/script')
h=open('index_en.html').read().replace('/*JS*/',j)
h=h.replace('<head>','''<head><script>{let q=7;Math.random=()=>{q=(q*16807)%2147483647;return q/2147483647;};try{localStorage.clear();localStorage.setItem('boltisles-bild','3')}catch(e){}}</script>''',1)
open('short/film.html','w').write(h)
E
