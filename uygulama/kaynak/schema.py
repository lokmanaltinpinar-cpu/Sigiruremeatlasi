import re,asyncio
from playwright.async_api import async_playwright
core=open('core.js').read()
new='''const DEF=`<defs>
<filter id="wet" filterUnits="userSpaceOnUse" x="-10" y="-10" width="220" height="170" color-interpolation-filters="sRGB">
<feGaussianBlur in="SourceAlpha" stdDeviation="3.2" result="h"/><feTurbulence type="fractalNoise" baseFrequency=".09 .13" numOctaves="4" seed="7" result="n"/>
<feColorMatrix in="n" values="0 0 0 0 .25  0 0 0 0 .05  0 0 0 0 .05  .9 .5 0 0 -.48" result="v"/><feComposite in="v" in2="SourceAlpha" operator="in" result="v"/>
<feDiffuseLighting in="h" surfaceScale="5" diffuseConstant="1.25" lighting-color="#fff" result="d"><feDistantLight azimuth="235" elevation="52"/></feDiffuseLighting>
<feMerge result="g"><feMergeNode in="SourceGraphic"/><feMergeNode in="v"/></feMerge><feBlend in="g" in2="d" mode="multiply" result="m"/>
<feSpecularLighting in="h" surfaceScale="5" specularConstant=".55" specularExponent="26" lighting-color="#fff" result="s"><feDistantLight azimuth="235" elevation="48"/></feSpecularLighting>
<feComposite in="m" in2="s" operator="arithmetic" k2="1" k3=".75"/><feComposite in2="SourceAlpha" operator="in"/></filter>
<filter id="cell" filterUnits="userSpaceOnUse" x="-10" y="-10" width="220" height="170" color-interpolation-filters="sRGB">
<feGaussianBlur in="SourceAlpha" stdDeviation="4" result="h"/><feTurbulence type="fractalNoise" baseFrequency=".55" numOctaves="3" seed="3" result="n"/>
<feColorMatrix in="n" values="0 0 0 0 .12  0 0 0 0 .1  0 0 0 0 .06  1.6 1.2 0 0 -1.05" result="v"/><feComposite in="v" in2="SourceAlpha" operator="in" result="v"/>
<feDiffuseLighting in="h" surfaceScale="4" diffuseConstant="1.15" lighting-color="#fffbe8" result="d"><feDistantLight azimuth="225" elevation="60"/></feDiffuseLighting>
<feMerge result="g"><feMergeNode in="SourceGraphic"/><feMergeNode in="v"/></feMerge><feBlend in="g" in2="d" mode="multiply"/><feGaussianBlur stdDeviation=".25"/><feComposite in2="SourceAlpha" operator="in"/></filter>
<filter id="us" filterUnits="userSpaceOnUse" x="0" y="0" width="200" height="150" color-interpolation-filters="sRGB">
<feGaussianBlur in="SourceGraphic" stdDeviation="1.3" result="b"/><feTurbulence type="fractalNoise" baseFrequency=".28 .7" numOctaves="3" seed="11" result="n"/>
<feColorMatrix in="n" values="1.9 0 0 0 -.35 1.9 0 0 0 -.35 1.9 0 0 0 -.35 0 0 0 0 1" result="g"/><feComposite in="b" in2="g" operator="arithmetic" k1="1.15" k2=".3"/></filter>
<radialGradient id="bgm"><stop offset="0" stop-color="#e9ebdd"/><stop offset=".7" stop-color="#c9cdb8"/><stop offset="1" stop-color="#8e947f"/></radialGradient>
<radialGradient id="bgt"><stop offset="0" stop-color="#f4f1ee"/><stop offset="1" stop-color="#d5d0cb"/></radialGradient></defs>
<style>.wet>*{filter:url(#wet)}.cell>*{filter:url(#cell)}.us{filter:url(#us)}text{font:600 7px Roboto,sans-serif;fill:#1b2422}.w{fill:#fff}</style>`;
const S=(b,bg='#f9dfe0',t='')=>{const lab=[];b=b.replace(/<text class="l[\\s\\S]*?<\\/text>|<path class="l"[^>]*\\/>/g,m=>(lab.push(m),''));
const k=/graf|çizelge/.test(t)?'':bg=='#15181a'?'us':bg==MB||/Sperm/.test(t)?'cell':'wet';
return `<svg xmlns="http://www.w3.org/2000/svg" width="900" height="675" viewBox="0 0 200 150">${DEF}<rect width="200" height="150" fill="${k=='cell'?'url(#bgm)':k=='wet'&&bg!='#dcebf2'?'url(#bgt)':k=='us'?'#050607':k?bg:'#fff'}"/><g class="${k}">${b}</g>${lab.join('')}</svg>`};
'''
core=re.sub(r"const S=\(b.*?\n",lambda m:new,core,count=1)
for a,b in [("F='#c99a6b',D='#7d5332'","F='#b39a6a',D='#5f4a2a'"),("Z='#fdfaf3',ZS='#8b9a95'","Z='#eceadb',ZS='#6f7464'"),("'#eef3f0'","'#d9dac8'"),("'#f7ead8'","'#d8d0ae'"),("'#fbf3e6'","'#e3dfc6'"),("h='#3c5f9e'","h='#55606a'"),("g='#d5d9dc'","g='#a9aeb2'")]:core=core.replace(a,b)
svg='''<svg xmlns="http://www.w3.org/2000/svg" width="432" height="432" viewBox="0 0 108 108"><defs><linearGradient id="a" x2="0" y2="1"><stop stop-color="#0f6b62"/><stop offset="1" stop-color="#073f3b"/></linearGradient><radialGradient id="c" cx=".38" cy=".34"><stop stop-color="#ffd9a0"/><stop offset="1" stop-color="#d9822b"/></radialGradient></defs>
<rect width="108" height="108" fill="url(#a)"/><path d="M36 33C28 31 25 23 28 16C33 24 40 25 45 27M72 33C80 31 83 23 80 16C75 24 68 25 63 27" fill="#f1dfc0"/><path d="M37 38C27 32 17 34 13 40C18 50 29 51 37 47ZM71 38C81 32 91 34 95 40C90 50 79 51 71 47Z" fill="#fff"/><path d="M54 24C66 24 74 31 73 43C72 54 69 62 69 71C69 84 63 92 54 92C45 92 39 84 39 71C39 62 36 54 35 43C34 31 42 24 54 24Z" fill="#fff"/><path d="M54 24C66 24 74 31 73 43C72 50 70 55 69.5 60C63 58 60 50 61 41C61 34 58 28 54 24Z" fill="#0a4641"/><circle cx="45" cy="47" r="3.2" fill="#0a4641"/><circle cx="65" cy="47" r="3.2" fill="#fff"/><circle cx="54" cy="75" r="17.5" fill="#fbf3e2" stroke="#0a4641" stroke-width="2.4"/><g fill="url(#c)" stroke="#8a4a12" stroke-width="1"><circle cx="48.5" cy="69.5" r="6.3"/><circle cx="59.5" cy="69.5" r="6.3"/><circle cx="48.5" cy="80.5" r="6.3"/><circle cx="59.5" cy="80.5" r="6.3"/></g></svg>'''
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();pg=await b.new_page(viewport={'width':900,'height':675})
    pg.on('pageerror',lambda e:print('ERR',e))
    await pg.set_content("<body style='margin:0'><script>{const V='';"+core+";window.R=Object.fromEntries(A.flatMap(([k,r])=>r.filter(x=>x[3]).map(x=>[x[0],x[3]()])))}</script>")
    ids=await pg.evaluate('Object.keys(R)')
    for i in ids:
      await pg.evaluate("i=>{document.body.innerHTML=R[i];document.querySelectorAll('.wet>[transform],.cell>[transform]').forEach(e=>{const g=document.createElementNS('http://www.w3.org/2000/svg','g');e.replaceWith(g);g.append(e)})}",i)
      await pg.screenshot(path=f'assets/s/{i}.jpg',type='jpeg',quality=80)
    print(len(ids))
    g=await b.new_page(viewport={'width':432,'height':432});await g.set_content('<body style="margin:0">'+svg);await g.screenshot(path='/tmp/ic.png');await b.close()
asyncio.run(main())
from PIL import Image;import glob,os
os.makedirs('res/mipmap-xxhdpi',exist_ok=True)
Image.open('/tmp/ic.png').convert('RGB').resize((192,192),Image.LANCZOS).save('res/mipmap-xxhdpi/ic.png')
f=sorted(glob.glob('assets/s/*.jpg'));o=Image.new('RGB',(1800,1200))
for i,x in enumerate(f):o.paste(Image.open(x).resize((222,166)),(i%8*225,i//8*170))
o.save('/tmp/s.png')
