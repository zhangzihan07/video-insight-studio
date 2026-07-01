from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from io import BytesIO
from pathlib import Path
import base64, json, os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

ROOT=Path(__file__).parent
PAPER=RGBColor(244,241,233); INK=RGBColor(22,32,23); GREEN=RGBColor(36,87,58); ORANGE=RGBColor(241,106,60); MUTED=RGBColor(95,108,98)
def box(slide,x,y,w,h,color):
    s=slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h)); s.fill.solid(); s.fill.fore_color.rgb=color; s.line.fill.background(); return s
def text(slide,value,x,y,w,h,size=18,color=INK,bold=False,align=None):
    tb=slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); p=tb.text_frame.paragraphs[0]; p.text=value; p.font.name='Microsoft YaHei'; p.font.size=Pt(size); p.font.bold=bold; p.font.color.rgb=color
    if align is not None:p.alignment=align
    return tb
def base(prs,title,n):
    s=prs.slides.add_slide(prs.slide_layouts[6]); s.background.fill.solid(); s.background.fill.fore_color.rgb=PAPER
    text(s,f'{n:02d}',.55,.28,.5,.25,9,ORANGE,True); text(s,title,.55,.65,11.8,.5,25,INK,True); box(s,.55,1.32,12.2,.012,RGBColor(216,215,205)); text(s,'映析 · VIDEO INSIGHT',.55,7.12,3,.15,7,MUTED); return s
def make_ppt(d):
    prs=Presentation(); prs.slide_width=Inches(13.333); prs.slide_height=Inches(7.5)
    s=prs.slides.add_slide(prs.slide_layouts[6]); s.background.fill.solid(); s.background.fill.fore_color.rgb=PAPER; box(s,0,0,4.2,7.5,GREEN)
    text(s,'视频内容\n分析报告',.65,1.4,3,1.6,31,RGBColor(255,255,255),True); text(s,d.get('type','内容分析'),.68,3.35,2,.3,12,RGBColor(220,235,221)); text(s,d['title'],4.85,2.05,7.5,1.2,27,INK,True); text(s,f"视频时长 {d['duration']}  ·  提取画面 {len(d['frames'])} 张",4.88,3.55,5,.3,12,MUTED)
    a=d['analysis']; s=base(prs,'主要内容',1); text(s,a['summary'],.65,1.75,11.8,3.2,20,INK)
    for i,k in enumerate(a['keys'][:6]): box(s,.65+i*1.75,5.35,1.5,.4,RGBColor(220,235,221)); text(s,k,.65+i*1.75,5.43,1.5,.2,10,GREEN,True,PP_ALIGN.CENTER)
    s=base(prs,'优点与可改进之处',2); text(s,'讲解优点',.7,1.65,3,.4,18,GREEN,True); text(s,'可改进之处',6.75,1.65,3,.4,18,RGBColor(165,63,37),True)
    for col,items in [(.75,a['strengths']),(6.8,a['weak'])]:
        for i,item in enumerate(items[:6]): box(s,col,2.35+i*.68,.12,.12,ORANGE); text(s,item,col+.27,2.23+i*.68,5.15,.5,14,INK)
    for start in range(0,len(d['frames']),4):
        s=base(prs,'演示画面',3+start//4)
        for j,f in enumerate(d['frames'][start:start+4]):
            x=.65+(j%2)*6.15; y=1.63+(j//2)*2.72; raw=base64.b64decode(f['data'].split(',',1)[1]); s.shapes.add_picture(BytesIO(raw), Inches(x), Inches(y), Inches(5.75), Inches(2.25)); box(s,x+.08,y+1.91,.7,.23,INK); text(s,f['time'],x+.08,y+1.94,.7,.13,7,RGBColor(255,255,255),False,PP_ALIGN.CENTER)
    out=BytesIO(); prs.save(out); return out.getvalue()
class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*a,**kw): super().__init__(*a,directory=str(ROOT),**kw)
    def do_POST(self):
        if self.path!='/api/pptx': self.send_error(404); return
        try:
            n=int(self.headers.get('Content-Length','0')); data=json.loads(self.rfile.read(n)); body=make_ppt(data); self.send_response(200); self.send_header('Content-Type','application/vnd.openxmlformats-officedocument.presentationml.presentation'); self.send_header('Content-Length',str(len(body))); self.end_headers(); self.wfile.write(body)
        except Exception as e: self.send_error(500,str(e))
    def log_message(self,fmt,*args): print(fmt%args)
if __name__=='__main__':
    os.chdir(ROOT)
    port=int(os.environ.get('PORT','4173'))
    host='0.0.0.0' if os.environ.get('PORT') else '127.0.0.1'
    print(f'映析已启动：http://{host}:{port}')
    ThreadingHTTPServer((host,port),Handler).serve_forever()
