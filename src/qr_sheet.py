import json, unicodedata, re
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.graphics.barcode import qr
from reportlab.graphics.shapes import Drawing
from reportlab.graphics import renderPDF
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
F='/usr/share/fonts/truetype/dejavu/'
pdfmetrics.registerFont(TTFont('C',F+'DejaVuSansCondensed.ttf'));pdfmetrics.registerFont(TTFont('CB',F+'DejaVuSansCondensed-Bold.ttf'))
BASE='https://nexploria.github.io/port-camargue-marinas/'
def norm(s):
    s=unicodedata.normalize('NFD',s); s=''.join(c for c in s if not unicodedata.combining(c)).lower()
    s=re.sub(r"['’\-–]",' ',s); s=re.sub(r'[^a-z0-9 ]','',s); return re.sub(r'\s+',' ',s).strip()
slug=lambda s:norm(s).replace(' ','-')
d=json.load(open('data/data.json'))
order='ABXYZ012345DEFGHIJKLMNOPQRSTUVW'
pons=sorted(d['pontoons'],key=lambda p:(order.index(p['n']) if p['n'] in order else 99,p['n']))
cards=[dict(big=p['n'],title='Ponton '+p['n'],sub=p['b'],url=BASE+'#ponton-'+slug(p['n']),kind='p') for p in pons]
mar=sorted([i for i in d['items'] if i['c']=='marina'],key=lambda i:norm(i['n']))
cards+=[dict(big=None,title=i['n'],sub=('Accès : '+i['r']) if i.get('r') else 'Port Camargue',url=BASE+'#'+slug(i['n']),kind='m') for i in mar]
json.dump([c['url'] for c in cards],open('data/qr_urls.json','w'))
W,H=A4; cols,rows=2,4; mx,my=12*mm,14*mm; cw=(W-2*mx)/cols; ch=(H-2*my-10*mm)/rows
NAVY=(13/255,43/255,69/255); ORANGE=(1,107/255,26/255)
c=canvas.Canvas('../print/QR-Port-Camargue-pontons-marinas.pdf',pagesize=A4); c.setTitle('QR codes – Pontons et marinas de Port Camargue')
def header(section,page):
    c.setFont('CB',11);c.setFillColorRGB(*NAVY);c.drawString(mx,H-my+1*mm,'Marinas de Port Camargue — QR codes '+section)
    c.setFont('C',8);c.drawRightString(W-mx,H-my+1*mm,'Page '+str(page)+' · découper le long des pointillés')
page=0;i=0
for sect,kind in [('pontons','p'),('marinas','m')]:
    sub=[x for x in cards if x['kind']==kind]
    for k,cd in enumerate(sub):
        if k%(cols*rows)==0:
            if page: c.showPage()
            page+=1;header(sect,page)
        n=k%(cols*rows);col=n%cols;row=n//cols
        x=mx+col*cw;y=H-my-8*mm-(row+1)*ch
        c.setDash(2,3);c.setStrokeColorRGB(.7,.7,.7);c.setLineWidth(.5);c.rect(x+2*mm,y+2*mm,cw-4*mm,ch-4*mm);c.setDash()
        s=36*mm;qx=x+cw-s-7*mm;qy=y+ch-6*mm-s
        q=qr.QrCodeWidget(cd['url'],barLevel='M');bb=q.getBounds()
        dr=Drawing(s,s,transform=[s/(bb[2]-bb[0]),0,0,s/(bb[3]-bb[1]),0,0]);dr.add(q);renderPDF.draw(dr,c,qx,qy)
        tx=x+8*mm;colw=qx-tx-3*mm
        def wrap(t,font,fs,w,maxl):
            out=[];cur=''
            for wd in t.split():
                tt=(cur+' '+wd).strip()
                if c.stringWidth(tt,font,fs)<=w: cur=tt
                else:
                    if cur: out.append(cur)
                    cur=wd
            if cur: out.append(cur)
            if len(out)>maxl: out=out[:maxl];out[-1]=out[-1].rstrip(',')+'…'
            return out
        if cd['big']:
            c.setFillColorRGB(*NAVY);by=y+ch-8*mm-22*mm;c.roundRect(tx,by,24*mm,22*mm,3*mm,fill=1,stroke=0)
            c.setFillColorRGB(1,1,1);fs=40 if len(cd['big'])<3 else 20
            c.setFont('CB',fs);c.drawCentredString(tx+12*mm,by+11*mm-fs*0.36,cd['big'])
            ty=by-6*mm
        else: ty=y+ch-12*mm
        c.setFillColorRGB(*NAVY);fs=15
        while c.stringWidth(max(cd['title'].split(),key=len),'CB',fs)>colw and fs>10: fs-=1
        for L in wrap(cd['title'],'CB',fs,colw,3): c.setFont('CB',fs);c.drawString(tx,ty,L);ty-=fs+2
        c.setFillColorRGB(.3,.4,.47)
        for L in wrap(cd['sub'],'C',8.5,colw,2): c.setFont('C',8.5);c.drawString(tx,ty-1,L);ty-=11
        c.setFillColorRGB(*ORANGE);c.setFont('CB',10.5);c.drawString(tx,y+12*mm,'Scannez pour vous y guider')
        c.setFillColorRGB(.3,.4,.47);c.setFont('C',7.5);c.drawString(tx,y+7.5*mm,'Plan, position GPS et itinéraire à pied ou en voiture')
c.save();print(page,'pages',len(cards),'QR')
