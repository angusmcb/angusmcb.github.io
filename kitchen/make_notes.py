"""Rebuilds notes.html from DESIGN.md. Needs: pip install markdown"""
import re,markdown
body=markdown.markdown(open('DESIGN.md').read(),extensions=['sane_lists'])
body=re.sub(r'<p>((?:<img[^>]*>\s*)+)</p>',lambda m:'<div class="pics">'+re.sub(r'<img alt="([^"]*)" src="([^"]*)" ?/?>',r'<figure><img src="\2" alt="\1" loading="lazy" width="1200" height="800"><figcaption>\1</figcaption></figure>',m[1])+'</div>',body)
open('notes.html','w').write('''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Kitchen design notes</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="Layout, decisions, references and open questions for a shaker kitchen and utility room.">
<link rel="alternate" type="text/markdown" href="DESIGN.md">
<style>
:root{color-scheme:light dark;--bg:light-dark(#f7f1ea,#231719);--ink:light-dark(#2b1a1c,#f3e8df);--red:light-dark(#8a2c38,#e79a9f);--line:light-dark(#d9c4b6,#4a3336)}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 "Gill Sans","Gill Sans Nova",Calibri,system-ui,sans-serif}
main{max-width:1080px;margin:auto;padding:32px 20px 64px}
h1{font-size:44px;line-height:1.05;margin:0 0 16px;color:var(--red)}
h2{font-size:26px;line-height:1.2;margin:48px 0 12px;padding-top:20px;border-top:1px solid var(--line);color:var(--red)}
p,li{max-width:68ch}li{margin:6px 0}ul{padding-left:20px}
a{color:var(--red);overflow-wrap:anywhere}
.pics{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,320px),1fr));gap:20px;margin:24px 0}
figure{margin:0}img{width:100%;height:auto;display:block;border-radius:4px}figcaption{font-size:15px;margin-top:6px}
</style></head><body><main>
'''+body+'\n</main></body></html>\n')
