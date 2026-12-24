#!/bin/sh
# Syntax-check the inline game module and the audio module
cd "$(dirname "$0")/.." && T=$(mktemp -d) && python3 -c "
import re;s=open('index.html').read();open('$T/a.mjs','w').write(re.search(r'<script type=\"module\">(.*?)</script>',s,re.S).group(1))" && cp js/audio.js "$T/b.mjs" && node --check "$T/a.mjs" && node --check "$T/b.mjs" && echo "syntax ok"
