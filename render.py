"""Pixel observation shared by agent and web dashboard."""
import io,math
from PIL import Image,ImageDraw,ImageFont
from engine import LEVEL,DIR,LESSON

BG='#101923';PANEL='#1d2c39';INK='#eff5fa';MUTED='#a7bac8'
COLORS={'r':'#ff696d','b':'#61adff','u':'#d7dfe6'}
CELL=54;OX=42;OY=121
LABELS={'belt':'BELT','cut':'CUT','turn':'CW','red':'RED','blue':'BLUE',
        'red_fast':'RED+','blue_fast':'BLUE+','fuse':'FUSE','stack':'STACK'}
def font(size):
    try:return ImageFont.truetype('DejaVuSans.ttf',size)
    except OSError:return ImageFont.load_default(size=size)

def icon(draw,x,y,code,r):
    for layer_i,layer in enumerate(code.split(':')):
        rad=r*(0.68**layer_i)
        for j in range(4):
            kind,color=layer[2*j:2*j+2]
            if kind=='-':continue
            start=math.pi+j*math.pi/2
            # NW, NE, SE, SW quadrants. Each sector is one quarter of a distinct silhouette.
            outline=[(x,y)]
            for i in range(21):
                theta=start+i*math.pi/40
                c,s=math.cos(theta),math.sin(theta)
                if kind=='R':length=rad/max(abs(c),abs(s))
                elif kind=='S':length=rad*(0.53+0.47*abs(math.cos(2*theta)))
                else:length=rad
                outline.append((x+length*c,y+length*s))
            draw.polygon(outline,fill=COLORS[color],outline='#293746')
def arrow(draw,x,y,d):
    dx,dy=DIR[d];a=(x+6*dx,y+6*dy)
    draw.polygon([a,(x-4*dx-5*dy,y-4*dy+5*dx),(x-4*dx+5*dy,y-4*dy-5*dx)],fill='#f7f9fb')
def label(draw,pos,txt,size=12,color=INK,anchor=None):
    draw.text(pos,txt,font=font(size),fill=color,anchor=anchor)

def frame(f,focus=None,report=None):
    width=OX+CELL*LEVEL['width']+20
    img=Image.new('RGB',(width,OY+CELL*LEVEL['height']+36),BG)
    d=ImageDraw.Draw(img);target=LEVEL['target']
    label(d,(16,10),f'BASIC  {LESSON}' if LESSON else 'SPLIT CROWN',23)
    if ':' in target:
        label(d,(16,47),'ORDER   bottom  +  top',14,MUTED)
        bot,top=target.split(':');icon(d,252,45,bot,21);icon(d,318,45,top,21)
        label(d,(252,74),'BASE',10,MUTED,'mm');label(d,(318,74),'TOP',10,MUTED,'mm')
    else:
        label(d,(16,47),'ORDER   single layer',14,MUTED)
    icon(d,392,45,target,25);label(d,(392,74),'DELIVER',10,MUTED,'mm')
    label(d,(470,15),f'TICK  {f.tick:04d}',18);label(d,(470,43),f'BUILD  {f.cost} / {LEVEL["budget"]}',16,MUTED)
    good=sum(part==target for _,part in f.deliveries)
    label(d,(470,68),f'GOOD {good}   WRONG {len(f.deliveries)-good}',13,MUTED)
    if f.deliveries:
        icon(d,width-41,45,f.deliveries[-1][1],18)
        label(d,(width-41,76),'LAST',10,MUTED,'mm')
    for x in range(LEVEL['width']):label(d,(OX+(x+.5)*CELL,OY-13),str(x),13,MUTED,'mm')
    for y in range(LEVEL['height']):
        label(d,(OX-17,OY+(y+.5)*CELL),str(y),13,MUTED,'mm')
        for x in range(LEVEL['width']):
            p=x,y;l=OX+x*CELL;t=OY+y*CELL;cx=l+CELL//2;cy=t+CELL//2
            fill=PANEL if (x+y)%2==0 else '#1b2935'
            if p in f.sources:fill='#225954'
            elif p==f.hub:fill='#684d28'
            elif p in f.fixed:fill='#36424a'
            elif p in f.layout:fill='#436079' if p not in f.jams else '#893e44'
            d.rounded_rectangle((l+1,t+1,l+CELL-2,t+CELL-2),4,fill=fill)
            if p in f.sources:
                direction,shape=f.sources[p];icon(d,cx,cy-3,shape,13)
                label(d,(cx,cy+17),'IN',10,INK,'mm');arrow(d,cx+17*DIR[direction][0],cy+17*DIR[direction][1],direction)
            elif p==f.hub:label(d,(cx,cy),'HUB',14,INK,'mm')
            elif p in f.fixed:
                for off in (0,10,20):d.line((l+9+off,t+36,l+21+off,t+13),fill='#64727a',width=2)
            elif p in f.layout:
                k,dr=f.layout[p];label(d,(cx,cy-12),LABELS[k],11,INK,'mm');arrow(d,cx+10,cy+8,dr)
                item=f.out.get(p)
                if item:icon(d,cx-11,cy+8,item[1],8)
    label(d,(OX,OY+CELL*LEVEL['height']+9),'IN = fixed raw feed     HUB = delivery     stripes = blocked     triangle = output direction',12,MUTED)
    if focus is not None or report is not None:
        panel=Image.new('RGB',(width,img.height+112),BG);panel.paste(img);py=img.height;img=panel
        d=ImageDraw.Draw(img)
        if focus is not None:
            pos=tuple(focus);l=OX+CELL*pos[0];t=OY+CELL*pos[1]
            d.rectangle((l,t,l+CELL-1,t+CELL-1),outline='#ffd166',width=3)
            label(d,(18,py+8),f'INSPECT   ({pos[0]}, {pos[1]})',17)
            samples=[('REAR / IN',f.inbox.get((pos,0))),('SIDE',f.inbox.get((pos,1))),
                     ('OUT',f.out.get(pos,(None,None))[1])]
            if pos in f.sources:samples=[('FEED',f.sources[pos][1])]
            if pos==f.hub:samples=[('LAST',f.deliveries[-1][1] if f.deliveries else None)]
            for i,(name,item) in enumerate(samples):
                xx=220+i*135
                label(d,(xx,py+13),name,12,MUTED,'mm')
                if item:icon(d,xx,py+66,item,31)
                else:label(d,(xx,py+65),'empty',13,MUTED,'mm')
        else:
            label(d,(18,py+6),'COLD TEST    '+('PASS' if report['passed'] else 'FAIL'),17)
            label(d,(18,py+38),f"Good / window   {report['correct']}       Wrong / window   {report['wrong']}",16)
            label(d,(18,py+69),f"Good / 100 ticks   {report['good_per_100_ticks']}       Build cost   {report['cost']}",16)
    b=io.BytesIO();img.save(b,'PNG');return b.getvalue()
