import re,shutil,os
s=open('ui.html').read().replace('/*DATA*/',open('data.js').read())
open('assets/index.html','w').write(s)
os.makedirs('assets/veri',exist_ok=True);shutil.copytree('/home/claude/atlas/sekil','assets/sekil',dirs_exist_ok=True)
for f in('kutuphane','notlar','ekler'):shutil.copy(f'/home/claude/atlas/{f}.json','assets/veri/')
