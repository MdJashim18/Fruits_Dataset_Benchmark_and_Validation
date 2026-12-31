import os, pandas as pd
from PIL import Image, ImageOps, ImageDraw
y=pd.read_csv('review_sheets2/review_list2.csv')
W,H,L=400,300,22
for s in range(0,len(y),16):
    sh=Image.new('RGB',(4*W,4*(H+L)),'white')
    dr=ImageDraw.Draw(sh)
    for k in range(s,min(s+16,len(y))):
        row=y.iloc[k]
        j=k-s
        cx,cy=(j%4)*W,(j//4)*(H+L)
        try:
            im=Image.open(row.relative_path.replace('\\',os.sep))
            im=ImageOps.exif_transpose(im).convert('RGB')
            im.thumbnail((W,H))
            sh.paste(im,(cx,cy+L))
        except Exception as e:
            dr.text((cx+5,cy+L+5),'ERR '+str(e)[:40],fill='red')
        dr.text((cx+4,cy+4),row.id+' g='+format(row.grey_block_fraction,'.4f'),fill='black')
    sh.save('review_sheets2/sheet_%02d.jpg'%(s//16+1),quality=85)
print(len(y))