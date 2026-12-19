from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parent)
for folder in ('../fonts','../docs','../svg'): Path(folder).mkdir(exist_ok=True)
from fontTools.ttLib import TTFont
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.svgLib.path import parse_path
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
from PIL import Image,ImageDraw,ImageFont
f=TTFont('base.otf')
from fontTools.ttLib.scaleUpem import scale_upem
scale_upem(f,2679)
f['head'].unitsPerEm=2002
f['OS/2'].sCapHeight=1500
f['OS/2'].sxHeight=1050
t=f['CFF '].cff.topDictIndex[0]
t.FontMatrix=[1/2002,0,0,1/2002,0,0]
cs=t.CharStrings
order=f.getGlyphOrder()[:]
original=TTFont('base.otf')
src=original.getGlyphSet()
k=1500/560
for n in order:
 adv=round(original['hmtx'][n][0]*k)
 pen=T2CharStringPen(adv-t.Private.nominalWidthX,src)
 src[n].draw(TransformPen(pen,(k,0,0,k,0,0)))
 char=pen.getCharString(t.Private,t.GlobalSubrs)
 cs.charStringsIndex[cs.charStrings[n]]=char
 bp=BoundsPen(None);char.draw(bp)
 f['hmtx'][n]=(adv,round(bp.bounds[0]) if bp.bounds else 0)
# 20 grid cells per capital. Coordinates measured from upper left.
from fontTools.pens.reverseContourPen import ReverseContourPen
paths={}
caps=''.join(map(chr,range(0x531,0x557)))
low=caps.lower()+'և'
letters=caps+low
widths=dict(zip(letters,[110,104,105,104,105,105,102,107,126,105,102,90,119,108,104,100,105,105,107,109,103,104,107,107,101,123,106,109,107,105,99,103,99,87,120,102,108,120,
128,90,96,93,90,95,87,90,117,93,90,64,125,94,90,90,92,91,94,91,49,91,86,90,80,128,87,93,90,91,128,90,94,68,128,96,90,113,92],strict=True))
for row in open('outlines.txt',encoding='utf8'):
 c,w,d=row.strip().split(' ',2)
 paths[c]=(widths[c],float(w),d)
assert set(paths)==set(letters)
for row in open('signs.txt',encoding='utf8'):
 c,advance,w,d=row.strip().split(' ',3)
 widths[c]=float(advance)*5
 paths[c]=(widths[c],float(w),d)
 letters+=c
assert len(letters)==83
for c,(a,w,d) in paths.items():
 n='uni%04X'%ord(c);adv=round(widths[c]*15);x=round((adv-w*75)/2)
 pen=T2CharStringPen(adv-t.Private.nominalWidthX,None)
 parse_path(d,TransformPen(ReverseContourPen(pen),(75,0,0,-75,x,1500)))
 char=pen.getCharString(t.Private,t.GlobalSubrs)
 if n in order:cs.charStringsIndex[cs.charStrings[n]]=char
 else:
  cs.charStrings[n]=len(cs.charStringsIndex);cs.charStringsIndex.append(char);order.append(n)
 f['hmtx'][n]=(adv,x)
 for table in f['cmap'].tables:
  if table.isUnicode() and table.format in (4,12):table.cmap[ord(c)]=n
 open('../svg/'+n+'.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -300 {adv} 2400"><path transform="translate({x} 0) scale(75)" d="{d}"/></svg>')
f.setGlyphOrder(order);t.charset=order;f['maxp'].numGlyphs=len(order)
# Armenian keyboard punctuation: reuse the existing Latin contours and metrics.
# Preserve the distinct Unicode code points, with identical outlines and metrics.
from fontTools.pens.svgPathPen import SVGPathPen
aliases = {'․': '.', '։': ':', '՚': "'"}
for c, source in aliases.items():
 n=f.getBestCmap()[ord(source)]
 for table in f['cmap'].tables:
  if table.isUnicode() and table.format in (4,12):table.cmap[ord(c)]=n
 gs=f.getGlyphSet()
 pen=SVGPathPen(gs);gs[n].draw(pen)
 adv=gs[n].width
 Path('../svg/uni%04X.svg'%ord(c)).write_text(
  f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -300 {adv} 2400"><path transform="translate(0 1500) scale(1 -1)" d="{pen.getCommands()}"/></svg>')

family='Armenian Road Sign Font'
t.FamilyName=t.FullName=family;f['CFF '].cff.fontNames=['ArmenianRoadSignFont-Regular']
for r in f['name'].names:
 v={1:family,2:'Regular',3:family+' 0.520',4:family,5:'Version 0.520',6:'ArmenianRoadSignFont-Regular'}.get(r.nameID)
 if v:r.string=v.encode(r.getEncoding())
f['name'].setName('https://creativecommons.org/licenses/by-sa/3.0/',14,3,1,1033)
credit='Armenian reconstruction and project initiator: pp115586. Russian Road Sign digitization: Alexander Sapozhnikov.'
t.Notice=credit+' CC BY-SA 3.0. https://github.com/shoorick/russian-road-sign-font'
t.version='0.520'
for key,value in {0:t.Notice,9:credit,10:'ARSF 0.520 Beta. Adapted from Russian Road Sign. Armenian letters rebuilt and extended, metrics rescaled. Armenian dot, full stop and apostrophe match Latin punctuation.',12:'https://github.com/pp115586',13:'Creative Commons Attribution-ShareAlike 3.0 Unported',14:'https://creativecommons.org/licenses/by-sa/3.0/'}.items():
 for platform,enc,lang in [(3,1,1033),(1,0,0)]:f['name'].setName(value,key,platform,enc,lang)
f['head'].fontRevision=0.52
f['OS/2'].recalcUnicodeRanges(f)
for c in letters:
 n=f.getBestCmap()[ord(c)];bp=BoundsPen(None);cs[n].draw(bp);f["hmtx"][n]=(f["hmtx"][n][0],round(bp.bounds[0]))
out='../fonts/ARSF-Regular.otf';f.save(out)
f=TTFont(out);g=f.getGlyphSet();cm=f.getBestCmap()
for n in g:g[n].draw(BoundsPen(g))
print(sum(f['hmtx'][cm[ord(c)]][0] for c in 'ԵՐԵՎԱՆ')/15)
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.fontBuilder import FontBuilder
glyphs={}
for n in order:
 pen=TTGlyphPen(None)
 g[n].draw(Cu2QuPen(pen,0.6))
 glyphs[n]=pen.glyph()
del f['CFF ']
f.sfntVersion='\0\1\0\0'
fb=FontBuilder(font=f,isTTF=True);fb.isTTF=True;fb.setupGlyf(glyphs);fb.setupMaxp();fb.setupPost()
for n in order:
 glyphs[n].recalcBounds(f['glyf']);f['hmtx'][n]=(f['hmtx'][n][0],glyphs[n].xMin)
f.save('../fonts/ARSF-Regular.ttf')
print(ImageFont.truetype('../fonts/ARSF-Regular.ttf',365).getbbox('ԵՐԵՎԱՆ'))
for ext in ('otf','ttf'):
 file='../fonts/ARSF-Regular.'+ext
 f=TTFont(file);cm=f.getBestCmap()
 print(len([i for i in cm if 0x531<=i<=0x58f]))
 gs=f.getGlyphSet()
 for c,source in aliases.items():
  assert cm[ord(c)]==cm[ord(source)], (ext,c)
  for table in f['cmap'].tables:
   if table.isUnicode() and table.format in (4,12):
    assert table.cmap[ord(c)]==table.cmap[ord(source)], (ext,c,table.format)
  ft=ImageFont.truetype(file,200)
  assert ft.getmask(c).size==ft.getmask(source).size and bytes(ft.getmask(c))==bytes(ft.getmask(source)), (ext,c)
  assert ft.getlength(c)==ft.getlength(source), (ext,c)
 for c in ".:'։":
  assert ord(c) in cm, (ext,c)
 for c in letters:
  n=cm[ord(c)];b=BoundsPen(gs);gs[n].draw(b)
  a=f['hmtx'][n][0]
  assert b.bounds and b.bounds[0]>0 and b.bounds[2]<a and abs(a/15-widths[c])<.1,c
 from itertools import product
 boxes={}
 for n in f.getGlyphOrder():
  b=BoundsPen(gs);gs[n].draw(b)
  if ext=='otf':assert f['CFF '].cff.topDictIndex[0].CharStrings[n].width==f['hmtx'][n][0],n
 for c in letters:
  n=cm[ord(c)];b=BoundsPen(gs);gs[n].draw(b)
  boxes[c]=(b.bounds[0],gs[n].width-b.bounds[2])
 gaps=[boxes[a][1]+boxes[b][0] for a,b in product(letters,repeat=2)]
 assert min(gaps)>0
 print(ext,len(gaps),min(gaps))
 for c in 'HНԼ':
  b=BoundsPen(gs);gs[cm[ord(c)]].draw(b);print(c,b.bounds)
import csv
with open('../docs/sizes.csv','w',encoding='utf-8-sig',newline='') as file:
 w=csv.writer(file);w.writerow(['Высота прописных (мм)','Кегль (pt)','ԵՐԵՎԱՆ (мм)','ԳՅՈՒՄՐԻ (мм)'])
 for h in [50,100,150,200,300,400,500]:
  w.writerow([h,round(h*2002/1500*72/25.4,3)]+[round(sum(gs[cm[ord(c)]].width for c in word)*h/1500,3) for word in ['ԵՐԵՎԱՆ','ԳՅՈՒՄՐԻ']])
