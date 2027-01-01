import asyncio,re,json,sys
from playwright.async_api import async_playwright
U='http://127.0.0.1:8791/index.html'
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();cx=await b.new_context(viewport={'width':360,'height':760});pg=await cx.new_page()
    pg.on('pageerror',lambda e:print('ERR',e))
    await cx.route(re.compile('^https:'),lambda r:r.abort())
    async def go(h,w=40):
      await pg.evaluate("h=>{location.hash=h}",h);await pg.wait_for_timeout(w)
    await pg.goto(U);await pg.wait_for_selector('body[data-ok]');await pg.wait_for_timeout(500)
    for i,h in enumerate(['','kutup','ders-dahiliye','k-ketozis','takvim','kontrol','bolumler','blastosist','notlar','not-27']):
      if h.startswith('k-k') and not await pg.evaluate("document.querySelector('#nav')!=null"):pass
      await go('#'+h,500);await pg.screenshot(path=f'/tmp/p{i}.png')
    K=json.load(open('assets/veri/kutuphane.json'));E=json.load(open('assets/veri/ekler.json'))
    hs=['k-'+x['id'] for x in K['sayfalar']]+['ders-'+d['id'] for d in K['dersler']]+['not-%d'%i for i in range(1,32)]+['bolum-%d'%i for i in range(10)]+await pg.evaluate("[...document.querySelectorAll('x')]")+[f"gun-{g['tarih']}-{k}" for g in E['gunler'] for k in('makale','oneri','sinav') if k in g]
    import subprocess
    ids=re.findall(r"^'([a-z0-9-]+)':\('",open('veri.py').read(),re.M);hs+=re.findall(r"'([a-z0-9-]+)':\('[a-z0-9 ]+',\[",open('veri.py').read())
    bad=0
    for h in hs:
      await go('#'+h,0)
      r=await pg.evaluate("h=>new Promise(r=>requestAnimationFrame(()=>setTimeout(()=>{const t=document.querySelector('#m').innerText;r([decodeURIComponent(location.hash),document.documentElement.scrollWidth,t.length,/undefined|\\[object|\\[\\[|<b>|<a /.test(t),document.querySelector('.tl')!=null])},0)))",h)
      if r[1]>360 or r[2]<40 or r[3] or r[4]: bad+=1;print('BAD',h,r)
    print('sayfa',len(hs),'kotu',bad)
    # gezinme
    await pg.goto('about:blank');await pg.goto(U);await pg.wait_for_selector('body[data-ok]')
    H=lambda:pg.evaluate('location.hash')
    await pg.click('#nav a[data-t=kutup]');await pg.click('a[href="#ders-dahiliye"]');print('alt baslik',await pg.locator('.r').count())
    await pg.click('.r >> nth=2');h=await H();await pg.click('.r >> nth=1');t=await H();await pg.click('#bk');await pg.wait_for_timeout(50);print(h,t,'geri->',await H(),await H()==h)
    await pg.click('#bk');await pg.wait_for_timeout(50);print(await H());await pg.click('#bk');await pg.wait_for_timeout(50);print(await H())
    await go('#'+t[1:]);await pg.click('[data-k="0"]');await pg.fill('#kn','Dozu yanlış');await pg.click('#fv');await go('#kontrol',80);print((await pg.inner_text('#m'))[:160].replace('\n',' | '))
    await pg.goto('about:blank');await pg.goto(U);await pg.wait_for_selector('body[data-ok]');print('kalici',await pg.evaluate("[localStorage.fav,localStorage.kon]"))
    await go('#'+t[1:]);await pg.click('#bk');await pg.wait_for_timeout(50);print('dogrudan acilis geri',await H()==h)
    await go('#kutup',80);await pg.fill('#q','ketoz');print('arama',await pg.locator('#ls .r').count(),await pg.inner_text('#ls .r >> nth=0'))
    await go('#takvim',80);await pg.fill('#t_t','2027-01-05');await pg.wait_for_timeout(50);print(await pg.inner_text('#ts'))
    await pg.click('summary');await pg.fill('#t_g','999');print(await pg.inner_text('#tu'))
    await b.close()
asyncio.run(main())
