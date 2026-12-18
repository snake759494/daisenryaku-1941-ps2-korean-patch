"""패치 그림 확대 확인: python tools/seepic.py → work/s.png"""
from PIL import Image
K='work/kimg/';s=Image.new('RGB',(1300,1180),(120,90,110))
for n,f in enumerate(['2_000_sien05','3_000_sien06','4_000_sien07','5_000_sien08']):
    i=Image.open(K+'system_briefing.agp/%s.png'%f).convert('RGB').crop((0,0,640,104));s.paste(i.resize((1300,211),3),(0,n*213))
for j in (0,1): s.paste(Image.open(K+'map_name.ag/_00%d_name0%d.png'%(j,j+1)).convert('RGB').crop((500,70,640,200)).resize((350,325)),(352*j,852))
for i in range(1,5): s.paste(Image.open(K+'system_title.agp/%d_000_.png'%i).convert('RGB'),(710,852+i*50-50))
y=852
for q,b in (('map_option.ag/_008_option09',(36,0,196,48)),('map_option.ag/_002_option03',(36,0,196,48)),('system_aratio.agp/0_000_tassei01',(450,50,610,120)),('map_map.pck/0_004_com_a01',(0,90,270,120)),('system_opening.agp/4_000_new_game01',(220,290,430,360))):
    i=Image.open(K+q+'.png').convert('RGB').crop(b);i=i.resize((int(i.width*1.5),int(i.height*1.5)));s.paste(i,(910,y));y+=i.height+3
s.paste(Image.open(K+'battle_unit_133.agp/0_000_.png').convert('RGB'),(1180,852));s.save('work/s.png')
