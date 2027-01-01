import re, os, io, html, math, subprocess
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
FD='node_modules/@fontsource/'; OUT='assets/'; os.makedirs(OUT,exist_ok=True)
PREP=r'''
const {optimize}=require('svgo'),fs=require('fs');fs.mkdirSync('icons',{recursive:true});
const run=(k,f,p=2)=>fs.writeFileSync(`icons/${k}.svg`,optimize(fs.readFileSync(f,'utf8'),{multipass:true,floatPrecision:p,plugins:['preset-default','convertStyleToAttrs',{name:'inlineStyles',params:{onlyMatchedOnce:false}},{name:'prefixIds',params:{prefix:k,delim:'_'}}]}).data);
const alias={cpp:'cplusplus',js:'javascript',ts:'typescript',html:'html5',css:'css3',sklearn:'scikitlearn',hf:'huggingface',colab:'googlecolab',windows:'windows11'};
for(const k of 'python java c cpp js ts php html css pytorch tensorflow keras sklearn hf numpy pandas matplotlib seaborn plotly jupyter colab kaggle anaconda flask bootstrap mysql sqlalchemy selenium opengl android git github vscode pycharm eclipse linux apple windows linkedin latex'.split(' ')){const n=alias[k]||k;run(k,`node_modules/devicon/icons/${n}/${n}-original.svg`,k=='linux'?0:2)}
for(const [k,n] of [['scipy','scipy'],['xampp','xampp'],['mathematica','wolframmathematica']])run(k,`node_modules/simple-icons/icons/${n}.svg`);
'''
subprocess.run(['node','-e',PREP],check=True)
class F:
    def __init__(s,key,fam,w):
        t=TTFont(f'{FD}{fam}/files/{fam}-latin-{w}-normal.woff2'); t.flavor=None
        b=io.BytesIO(); t.save(b); s.t=TTFont(io.BytesIO(b.getvalue())); s.key=key
        s.f=hb.Font(hb.Face(b.getvalue())); s.upm=s.t['head'].unitsPerEm; s.gs=s.t.getGlyphSet(); s.order=s.t.getGlyphOrder()
    def shape(s,txt):
        b=hb.Buffer(); b.add_str(txt); b.guess_segment_properties(); hb.shape(s.f,b,{'liga':False})
        for i in b.glyph_infos: assert i.codepoint, f'missing glyph in {txt!r}'
        return [(i.codepoint,p.x_advance,p.x_offset) for i,p in zip(b.glyph_infos,b.glyph_positions)]
D8=F('d','unbounded',700); D5=F('e','unbounded',500)
T4=F('r','onest',400); T5=F('m','onest',500); T6=F('b','onest',600)

WHITE='#ffffff'; SOFT='#d3e4ea'; MUTE='#a9c3cd'; AQUA='#8ff5e4'; PEACH='#ffc4ab'
ORB={'teal':('#7dfbe3','#12b8ad','#04525e'),'blue':('#8fc2ff','#2f6df6','#12245f'),'coral':('#ffd0b8','#ff6a4d','#8c1f2c'),'amber':('#fff0b8','#ffb52e','#a8530a')}

class Card:
    def __init__(s,w,h,r=30,label=''):
        s.w,s.h,s.r=w,h,r; s.defs=[]; s.b=[]; s.css=set(); s.gl={}; s.n=0; s.orbs=[]; s.label=label; s.icons={}
    def uid(s): s.n+=1; return f'i{s.n}'
    def add(s,x): s.b.append(x)
    def width(s,t,f,size): return sum(a for _,a,_ in f.shape(t))*size/f.upm
    def text(s,x,y,t,f,size,fill=WHITE,anchor='start'):
        g=f.shape(t); k=size/f.upm; W=s.width(t,f,size)
        if anchor=='middle': x-=W/2
        if anchor=='end': x-=W
        out=[];cx=0
        for gid,a,xo in g:
            key=f'{f.key}{gid}'
            if key not in s.gl:
                p=SVGPathPen(f.gs,ntos=lambda v:str(round(v))); f.gs[f.order[gid]].draw(p); s.gl[key]=p.getCommands()
            if s.gl[key]: out.append(f'<use href="#{key}" x="{round(cx+xo)}"/>')
            cx+=a
        s.add(f'<g fill="{fill}" transform="translate({x:.1f} {y:.1f}) scale({k:.5f} {-k:.5f})">{"".join(out)}</g>')
        return W
    def wrap(s,t,f,size,maxw):
        L=[];cur=''
        for w in t.split():
            n=(cur+' '+w).strip()
            if s.width(n,f,size)>maxw and cur: L.append(cur);cur=w
            else: cur=n
        return L+[cur]
    def para(s,x,y,t,f,size,maxw,fill=SOFT,lh=1.45,maxlines=9):
        L=s.wrap(t,f,size,maxw); assert len(L)<=maxlines,(t,len(L))
        for i,l in enumerate(L): s.text(x,y+i*size*lh,l,f,size,fill)
        return y+len(L)*size*lh
    def grad(s,kind,stops,attrs):
        i=s.uid(); s.defs.append(f'<{kind} id="{i}" {attrs}>'+''.join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o,c,a in stops)+f'</{kind}>'); return i
    def bg(s,orbs):
        """crisp spheres; frosted panes repaint them blurred"""
        g=s.grad('linearGradient',[(0,'#0b2430',1),(.55,'#08161f',1),(1,'#0d1c33',1)],'x1="0" y1="0" x2="1" y2="1"')
        c=s.uid(); s.defs.append(f'<clipPath id="{c}"><rect width="{s.w}" height="{s.h}" rx="{s.r}"/></clipPath>')
        s.outer=c; s.add(f'<g clip-path="url(#{c})"><rect width="{s.w}" height="{s.h}" fill="url(#{g})"/>')
        s.css.add('drift')
        for i,(x,y,r,col) in enumerate(orbs):
            a,b,d=ORB[col]; gg=s.grad('radialGradient',[(0,a,1),(.45,b,1),(1,d,1)],'cx=".34" cy=".28" r=".8"')
            s.add(f'<g class="o{i%3}"><circle cx="{x}" cy="{y}" r="{r}" fill="url(#{gg})"/><ellipse cx="{x-r*.33:.1f}" cy="{y-r*.48:.1f}" rx="{r*.3:.1f}" ry="{r*.16:.1f}" fill="#fff" opacity=".35" transform="rotate(-32 {x-r*.33:.1f} {y-r*.48:.1f})"/></g>')
            s.orbs.append((x,y,r,b,i%3))
    def pane(s,x,y,w,h,r,sheen=True,tint=.36):
        c=s.uid(); s.defs.append(f'<clipPath id="{c}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"/></clipPath>')
        s.add(f'<rect x="{x}" y="{y+10}" width="{w}" height="{h}" rx="{r}" fill="#020a10" opacity=".32"/>')
        s.add(f'<g clip-path="url(#{c})"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#0c202b"/>')
        for ox,oy,R,col,k in s.orbs:
            g=s.grad('radialGradient',[(0,col,.62),(.45,col,.42),(.78,col,.13),(1,col,0)],'')
            s.add(f'<g class="o{k}"><circle cx="{ox}" cy="{oy}" r="{R*1.75:.0f}" fill="url(#{g})"/></g>')
        s.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#07141c" opacity="{tint}"/>')
        v=s.grad('linearGradient',[(0,'#fff',.2),(.35,'#fff',.07),(1,'#fff',.03)],'x1="0" y1="0" x2=".6" y2="1"')
        s.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#{v})"/>')
        if sheen:
            s.css.add('sheen'); q=s.grad('linearGradient',[(0,'#fff',0),(.5,'#fff',.16),(1,'#fff',0)],'')
            s.add(f'<g transform="translate({x-260} {y}) skewX(-20)"><rect class="sh" width="150" height="{h}" fill="url(#{q})" style="--d:{w+700}px"/></g>')
        s.add('</g>')
        e=s.grad('linearGradient',[(0,'#fff',.75),(.3,'#fff',.2),(.7,'#fff',.08),(1,'#fff',.4)],'x1="0" y1="0" x2="1" y2="1"')
        s.add(f'<rect x="{x+.6}" y="{y+.6}" width="{w-1.2}" height="{h-1.2}" rx="{r-.6}" fill="none" stroke="url(#{e})" stroke-width="1.2"/>')
    def tile(s,x,y,w,h,r,fill=.08):
        if not hasattr(s,'tg'): s.tg=s.grad('linearGradient',[(0,'#fff',.2),(1,'#fff',.05)],'x1="0" y1="0" x2="0" y2="1"'); s.ts=s.grad('linearGradient',[(0,'#fff',.5),(1,'#fff',.08)],'x1="0" y1="0" x2="1" y2="1"')
        s.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="url(#{s.tg})" stroke="url(#{s.ts})"/>')
    def icon(s,name,x,y,size):
        if name not in s.icons:
            t=open(f'icons/{name}.svg').read().replace('xlink:href','href'); R={'apple':None,'latex':None,'github':('#181616','#fff'),'flask':('#010101','#fff'),'pandas':('#130754','#e9eefc'),'sqlalchemy':('#333','#dfe7ea'),'java':('#0074bd','#58b2ec'),'mysql':('#00618a','#5cc4ea'),'sklearn':('#010101','#fff'),'opengl':('#5586a4','#8fc7ea')}
            root={'apple':'#fff','latex':'#fff','mathematica':'#ff5a45','scipy':'#8caae6','xampp':'#fb7a24'}.get(name)
            if R.get(name): t=t.replace(*R[name])
            vb=re.search(r'viewBox="([^"]+)"',t)[1]; inner=re.sub(r'^<svg[^>]*>|</svg>$','',t); inner=re.sub(r'<title>.*?</title>','',inner)
            rule=' fill-rule="evenodd"' if name=='opengl' else ''
            s.defs.append(f'<symbol id="k_{name}" viewBox="{vb}"><g{f" fill=\"{root}\"" if root else ""}{rule}>{inner}</g></symbol>'); s.icons[name]=1
        s.add(f'<use href="#k_{name}" x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size}"/>')
    def dbicon(s,x,y,z):
        k=z/48; s.add(f'<g transform="translate({x:.1f} {y:.1f}) scale({k:.3f})"><path d="M6 11v26c0 4 8 7 18 7s18-3 18-7V11z" fill="#1aa6a0"/><path d="M6 20c0 4 8 7 18 7s18-3 18-7M6 29c0 4 8 7 18 7s18-3 18-7" fill="none" stroke="#06323a" stroke-width="2.4"/><ellipse cx="24" cy="11" rx="18" ry="7" fill="#8ff5e4"/></g>')
    def chip(s,x,y,t,size=15,h=34,fill=WHITE,f=T5,px=15):
        w=s.width(t,f,size)+2*px; s.tile(x,y,w,h,h/2); s.text(x+px,y+h/2+size*.35,t,f,size,fill); return w
    def chips(s,x,y,items,maxw,size=15,h=34,gap=9,fill=WHITE):
        cx=x
        for t in items:
            w=s.width(t,T5,size)+30
            if cx+w>x+maxw+.5 and cx>x: cx=x; y+=h+gap
            s.chip(cx,y,t,size,h,fill); cx+=w+gap
        return y+h
    def save(s,name,pad=0):
        css=''
        if 'drift' in s.css: css+='.o0{animation:a 17s ease-in-out infinite alternate}.o1{animation:b 21s ease-in-out infinite alternate}.o2{animation:c 25s ease-in-out infinite alternate}@keyframes a{to{transform:translate(26px,14px)}}@keyframes b{to{transform:translate(-30px,18px)}}@keyframes c{to{transform:translate(18px,-22px)}}'
        if 'sheen' in s.css: css+='.sh{animation:s 9s ease-in-out infinite}@keyframes s{0%,35%{transform:translateX(0)}75%,to{transform:translateX(var(--d))}}'
        if 'bob' in s.css: css+='.bo{animation:f 5s ease-in-out infinite alternate}@keyframes f{from{transform:translateY(5px)}to{transform:translateY(-7px)}}'
        if 'glow' in s.css: css+='.gl{opacity:0;animation:g 6s linear infinite}@keyframes g{0%,28%,to{opacity:0}10%{opacity:1}}.ic{animation:p 6s ease-in-out infinite}@keyframes p{0%,26%,to{transform:translateY(0)}11%{transform:translateY(-5px)}}'
        if 'rot' in s.css: css+='.q{opacity:0;animation:q 16s infinite}.q0{animation-delay:-.6s}.q1{animation-delay:3.4s}.q2{animation-delay:7.4s}.q3{animation-delay:11.4s}@keyframes q{0%{opacity:0;transform:translateY(7px)}3%,22%{opacity:1;transform:none}25%,to{opacity:0;transform:translateY(-7px)}}'
        css+='@media (prefers-reduced-motion:reduce){*{animation:none!important}.q0{opacity:1}}'
        gl=''.join(f'<path id="{k}" d="{d}"/>' for k,d in s.gl.items() if d)
        t=f'<svg xmlns="http://www.w3.org/2000/svg" width="{s.w}" height="{s.h+2*pad}" viewBox="0 {-pad} {s.w} {s.h+2*pad}" role="img" aria-label="{html.escape(s.label)}"><title>{html.escape(s.label)}</title><style>{css}</style><defs>{"".join(s.defs)}{gl}</defs>{"".join(s.b)}</svg>'
        open(OUT+name+'.svg','w').write(t); print(f'{name:22}{len(t)//1024:4} KB')
    def end(s): s.add('</g>')
    def bubble(s,name,cx,cy,r,delay):
        s.css.add('bob')
        if not hasattr(s,'bg1'):
            s.bg1=s.grad('radialGradient',[(0,'#fff',.1),(.7,'#fff',.1),(.93,'#fff',.3),(1,'#fff',.55)],'')
            s.bg2=s.grad('linearGradient',[(0,'#fff',.85),(1,'#fff',0)],'x1="0" y1="0" x2="0" y2="1"')
        s.add(f'<g class="bo" style="animation-delay:-{delay}s"><circle cx="{cx}" cy="{cy}" r="{r}" fill="#0a1f2b" opacity=".5"/><circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#{s.bg1})"/><circle cx="{cx}" cy="{cy}" r="{r-.6}" fill="none" stroke="#fff" stroke-opacity=".45"/>')
        z=r*1.02
        s.icon(name,cx-z/2,cy-z/2,round(z,1))
        s.add(f'<ellipse cx="{cx-r*.2:.1f}" cy="{cy-r*.72:.1f}" rx="{r*.48:.1f}" ry="{r*.15:.1f}" fill="url(#{s.bg2})" opacity=".75" transform="rotate(-14 {cx-r*.2:.1f} {cy-r*.72:.1f})"/></g>')
    def rotator(s,x,y,lines,f,size,fill):
        s.css.add('rot')
        for i,l in enumerate(lines): s.add(f'<g class="q q{i}">'); s.text(x,y,l,f,size,fill); s.add('</g>')

INTERESTS=['Agentic AI: efficient, secure, reliable','Retrieval-augmented generation','NLP for Bangla, English and code-mixed text','Neuro-symbolic reasoning and vision']
def hero(m):
    lab="Hi, I'm Md Fardin Rahman Ami. Adjunct Lecturer in Computer Science and Engineering at BRAC University, Dhaka. Working on agentic AI, retrieval-augmented generation, NLP and neuro-symbolic vision."
    if not m:
        c=Card(880,400,34,lab); c.bg([(70,352,96,'teal'),(842,62,92,'coral'),(560,8,58,'blue'),(700,392,70,'amber')])
        c.pane(34,36,812,328,30,tint=.3); x=76
        c.text(x,104,"Hi, I'm",T5,22,AQUA)
        c.text(x,160,'Md Fardin',D8,46); c.text(x,216,'Rahman Ami',D8,46)
        c.text(x,258,'Adjunct Lecturer, Computer Science & Engineering',T5,18.5,WHITE)
        c.text(x,284,'BRAC University, Dhaka, Bangladesh',T4,16.5,SOFT)
        c.tile(x-2,308,412,38,19); c.add(f'<circle cx="{x+18}" cy="327" r="4.5" fill="{PEACH}"/>'); c.rotator(x+34,332.5,INTERESTS,T5,16,WHITE)
        for n,cx,cy,r,d in [('python',668,148,54,0),('java',772,120,40,1.3),('pytorch',570,110,30,2.2),('cpp',576,212,40,3.1),('js',684,262,38,4.2),('latex',778,226,46,.7),('hf',594,312,28,1.8),('linux',762,318,30,2.7)]: c.bubble(n,cx,cy,r,d)
    else:
        c=Card(440,590,30,lab); c.bg([(40,548,76,'teal'),(410,50,68,'coral'),(190,10,40,'blue'),(392,420,62,'amber')])
        c.pane(20,26,400,538,26,tint=.3); x=46
        c.text(x,84,"Hi, I'm",T5,21,AQUA); c.text(x,130,'Md Fardin',D8,40); c.text(x,178,'Rahman Ami',D8,40)
        c.text(x,222,'Adjunct Lecturer,',T5,19); c.text(x,247,'Computer Science & Engineering',T5,19); c.text(x,277,'BRAC University, Dhaka, Bangladesh',T4,17,SOFT)
        c.tile(38,300,364,42,21); c.add(f'<circle cx="58" cy="321" r="4.5" fill="{PEACH}"/>'); c.rotator(71,327,INTERESTS,T5,15.4,WHITE)
        for n,cx,cy,r,d in [('python',110,420,48,0),('java',214,404,36,1.3),('cpp',306,424,42,3.1),('pytorch',374,386,24,2.2),('js',76,504,30,4.2),('latex',172,498,38,.7),('hf',258,502,28,1.8),('linux',344,504,34,2.7)]: c.bubble(n,cx,cy,r,d)
    c.end(); c.save('hero'+('-m' if m else ''))

COURSES=['Data Structures','Database Systems','Automata & Computability','Intro to CS','Programming Language II']
def about(m):
    lab="Teaching: Adjunct Lecturer at BRAC University since May 2024. Courses: Data Structures, Database Systems, Automata and Computability, Programming Language II, Introduction to Computer Science. Excellence in Teaching Award 2026. Studying: M.Sc. in CSE, 2024 to present, CGPA 3.95 of 4.00, thesis in progress on vulnerabilities and loop behaviour in agentic AI systems. B.Sc. in CSE, 2020 to 2023, CGPA 3.94 of 4.00. Vice-Chancellor's List 7 times, Dean's List 3 times, performance-based scholarship of 75 to 100 percent."
    def teach(x,y,w):
        c.text(x,y,'Teaching',D5,21); y+=34
        c.text(x,y,'Adjunct Lecturer, BRAC University',T6,17.5); y+=25
        c.text(x,y,'May 2024 to present',T4,16,MUTE); y+=20
        y=c.chips(x,y,COURSES,w,15.5,35,8); y+=32
        star=f'<path transform="translate({x} {y-16}) scale(.84)" fill="{PEACH}" d="M12 1.8l3.1 6.5 7.1.9-5.2 4.9 1.3 7.1L12 17.8l-6.3 3.4L7 14.1 1.800 9.2l7.1-.9z"/>'
        c.add(star); c.text(x+29,y,'Excellence in Teaching Award, 2026',T5,16.5,PEACH); return y
    def study(x,y,w):
        c.text(x,y,'Studying',D5,21); y+=34
        c.text(x,y,'M.Sc. in CSE',T6,17.5); c.text(x+w,y,'3.95 / 4.00',T6,17.5,AQUA,'end'); y+=25
        c.text(x,y,'BRAC University, 2024 to present',T4,16,MUTE); y+=25
        y=c.para(x,y,'Thesis in progress: vulnerabilities and loop behaviour in agentic AI systems.',T4,16,w); y+=14
        c.text(x,y,'B.Sc. in CSE',T6,17.5); c.text(x+w,y,'3.94 / 4.00',T6,17.5,AQUA,'end'); y+=25
        c.text(x,y,'BRAC University, 2020 to 2023',T4,16,MUTE); return y
    S=[('7×',"Vice-Chancellor's List"),('3×',"Dean's List"),('75–100%','Scholarship')]
    if not m:
        c=Card(880,462,34,lab); c.bg([(40,60,74,'blue'),(440,250,86,'coral'),(858,420,92,'teal'),(250,458,46,'amber')])
        c.pane(28,30,402,296,26); c.pane(450,30,402,296,26); teach(54,76,352); study(476,76,350)
        for i,(a,b) in enumerate(S):
            x=28+i*281; c.pane(x,346,262,86,22,False); w=c.text(x+22,398,a,D5,25 if i<2 else 20)
            c.text(x+22+w+14,397,b,T5,15.5,SOFT) if c.width(b,T5,15.5)+w+50<262 else [c.text(x+22+w+14,390 if j==0 else 410,l,T5,15.5,SOFT) for j,l in enumerate(c.wrap(b,T5,15.5,262-w-50))]
    else:
        c=Card(440,780,30,lab); c.bg([(30,40,66,'blue'),(418,350,74,'coral'),(20,730,70,'teal'),(400,762,48,'amber')])
        c.pane(20,22,400,310,26); teach(44,68,352); c.pane(20,350,400,268,26); study(44,396,352)
        for i,(a,b) in enumerate([S[0],S[1],('75–100%','Scholarship')]):
            x=20+i*136; c.pane(x,636,128,116,22,False); c.text(x+64,688,a,D5,24 if i<2 else 17.5,WHITE,'middle')
            L={0:['VC’s List'],1:['Dean’s List'],2:['Scholarship']}[i]; c.text(x+64,720,L[0],T5,16,SOFT,'middle')
    c.end(); c.save('about'+('-m' if m else ''))

G=[('Languages',[('python','Python'),('java','Java'),('c','C'),('cpp','C++'),('js','JavaScript'),('ts','TypeScript'),('php','PHP'),('DB','SQL'),('html','HTML5'),('css','CSS3'),('latex','LaTeX'),('mathematica','Mathematica')]),
('AI, ML and data',[('pytorch','PyTorch'),('tensorflow','TensorFlow'),('keras','Keras'),('sklearn','scikit-learn'),('hf','Hugging Face'),('numpy','NumPy'),('pandas','pandas'),('scipy','SciPy'),('matplotlib','Matplotlib'),('seaborn','Seaborn'),('plotly','Plotly'),('jupyter','Jupyter'),('colab','Colab'),('kaggle','Kaggle'),('anaconda','Anaconda'),('selenium','Selenium')]),
('Web, systems and tools',[('flask','Flask'),('bootstrap','Bootstrap'),('mysql','MySQL'),('sqlalchemy','SQLAlchemy'),('opengl','OpenGL'),('android','Android'),('xampp','XAMPP'),('git','Git'),('github','GitHub'),('vscode','VS Code'),('pycharm','PyCharm'),('eclipse','Eclipse'),('linux','Linux'),('apple','macOS'),('windows','Windows')])]
def big_(g): return g=='Languages'
def stack(m):
    lab='Languages and tools from my B.Sc. and M.Sc. '+' '.join(f"{g}: {', '.join(n for _,n in it)}." for g,it in G)
    W=440 if m else 880; inset=20 if m else 28; pad=16 if m else 26; px=inset+pad; iw=W-2*px
    rows=[]; y=(66 if m else 76)+ (34 if not m else 52)
    plan=[]
    for gi,(g,it) in enumerate(G):
        cols=(3 if m else 6) if gi==0 else (4 if m else (8 if gi==1 else 5))
        if gi==2 and m: cols=3
        gap=9 if m else 10; tw=(iw-gap*(cols-1))/cols; big=gi==0
        th=(118 if m else 122) if big else (98 if m else 98)
        if gi==2 and not m: th=64
        plan.append((g,it,cols,gap,tw,th,y)); y+=22+math.ceil(len(it)/cols)*(th+gap)+ (34 if m else 36)
    H=round(y-(34 if m else 36)+pad+inset-10)
    c=Card(W,H,34 if not m else 30,lab); hh=H
    c.bg([(16,hh*.16,70 if m else 84,'coral'),(W-14,hh*.36,76 if m else 96,'teal'),(20,hh*.68,70 if m else 88,'blue'),(W-60,hh-14,60 if m else 76,'amber'),(W*.55,6,40 if m else 52,'blue')])
    c.pane(inset,inset+2,W-2*inset,H-2*inset-4,26,tint=.36)
    c.text(px,66 if m else 76,'Languages & tools',D5,21 if m else 24)
    if m: c.text(px,92,'From my B.Sc. and M.Sc. years',T4,16,MUTE)
    else: c.text(W-px,75,'From my B.Sc. and M.Sc. years',T4,16.5,MUTE,'end')
    c.css.add('glow'); gg=c.grad('linearGradient',[(0,'#8ff5e4',.55),(1,'#ffc4ab',.3)],'x1="0" y1="0" x2="1" y2="1"')
    for g,it,cols,gap,tw,th,y0 in plan:
        c.text(px,y0+6,g,T6,17,AQUA); y=y0+22
        for i,(k,n) in enumerate(it):
            r,col=divmod(i,cols); x=px+col*(tw+gap); yy=y+r*(th+gap); dl=(y0/H*3.2+r*.28+col*.16)
            c.tile(round(x,1),yy,round(tw,1),th,18)
            c.add(f'<rect class="gl" style="animation-delay:{dl:.2f}s" x="{x:.1f}" y="{yy}" width="{tw:.1f}" height="{th}" rx="18" fill="url(#{gg})"/>')
            wide=th==64; z=30 if wide else (58 if cols in(6,3) and g=='Languages' else 42)
            fs=15 if (m or big_(g)) else 14.2
            while c.width(n,T5,fs)>tw-8: fs-=.25
            c.add(f'<g class="ic" style="animation-delay:{dl:.2f}s">')
            ix,iy=(x+16,yy+17) if wide else (x+tw/2-z/2, yy+(18 if z==58 else 15))
            c.dbicon(ix,iy,z) if k=='DB' else c.icon(k,ix,iy,z)
            c.add('</g>')
            if wide:
                fw=16
                while c.width(n,T5,fw)>tw-66: fw-=.25
                c.text(x+54,yy+37.5,n,T5,fw)
            else: c.text(x+tw/2,yy+th-(17 if z==58 else 15),n,T5,fs if z!=58 else min(fs+1,16),WHITE,'middle')
    c.end(); c.save('stack'+('-m' if m else ''))

R=[('Selective neuro-symbolic visual QA','CNN perception plus symbolic reasoning. It answers when calibrated uncertainty allows and abstains when it does not.','Under review'),
('Secure Banking for All','Usability and security across 13 mobile financial service apps in Bangladesh: registration, PIN recovery and MFA.','Working paper, 2025'),
('Restaurant picks from review sentiment','64,000+ reviews in English, Bangla and code-mixed text, with fine-tuned BERT, BanglaBERT and XLM-RoBERTa.','B.Sc. thesis, 2023'),
('Hotel review analysis with GloVe','515,000 Booking.com reviews and 11 ML and DL models compared. RNN-LSTM came out best at 96.02% accuracy.','Research project, 2023')]
def research(m):
    lab='Research. '+' '.join(f'{a} ({t}): {b}' for a,b,t in R)
    W=440 if m else 880
    if not m:
        H=478; c=Card(W,H,34,lab); c.bg([(70,20,70,'amber'),(850,210,100,'blue'),(30,420,84,'coral'),(600,474,58,'teal')]); c.pane(28,30,824,418,26,tint=.4)
        c.text(56,78,'Research',D5,24)
        pw=377
        for i,(a,b,t) in enumerate(R):
            x=56+(i%2)*(pw+14); y=102+(i//2)*166; c.tile(x,y,pw,154,20)
            c.text(x+20,y+32,t,T6,15,PEACH); yy=c.para(x+20,y+57,a,T6,16.8,pw-36,WHITE,1.3,1); c.para(x+20,yy+3,b,T4,15.3,pw-38,SOFT,1.42,3)
    else:
        hs=[]; d=Card(1,1)
        for a,b,t in R: hs.append(32+len(d.wrap(a,T6,18,332))*23.5+len(d.wrap(b,T4,16,332))*23+27)
        H=round(86+sum(hs)+12*3+24+20); c=Card(W,H,30,lab); c.bg([(60,14,54,'amber'),(420,H*.35,80,'blue'),(16,H*.62,72,'coral'),(390,H-10,60,'teal')]); c.pane(20,22,400,H-44,26,tint=.4)
        c.text(40,66,'Research',D5,21); y=86
        for (a,b,t),h in zip(R,hs):
            c.tile(36,y,368,h,20); c.text(54,y+32,t,T6,16,PEACH); yy=c.para(54,y+59,a,T6,18,332,WHITE,1.3); c.para(54,yy+2,b,T4,16,332,SOFT,1.44); y+=h+12
    c.end(); c.save('research'+('-m' if m else ''))

P=[('project-vqa','Reliable Neuro-Symbolic VQA','Checks that answers stay correct and calibrated when images are corrupted.',['python','pytorch','hf'],[(390,20,54,'coral'),(20,200,50,'blue')]),
('project-penalty','Penalty Shoot-out Game','A football game drawn in OpenGL, with a goalkeeper bot that dives at random.',['python','opengl','numpy'],[(14,20,52,'teal'),(400,190,58,'amber')]),
('project-grooming','Post-Grad Grooming Platform','A full-stack web app that helps students prepare for postgraduate study.',['flask','mysql','bootstrap'],[(380,200,60,'blue'),(40,4,44,'amber')]),
('project-airpods','AirPods for Android','A native app that reads AirPods battery levels over Bluetooth LE. No root needed.',['java','android'],[(404,40,56,'teal'),(24,196,54,'coral')])]
def projects():
    for n,t,d,ic,o in P:
        c=Card(412,212,28,f'{t}. {d}'); c.bg(o); c.pane(16,16,380,180,22,tint=.3)
        c.text(36,54,t,T6,20); c.para(36,82,d,T4,16,340,SOFT,1.42,2)
        for i,k in enumerate(ic): c.tile(36+i*52,132,44,44,14); c.icon(k,44+i*52,140,28)
        c.text(376,160,'View code',T6,16,AQUA,'end'); c.end(); c.save(n,5)
def button(n,t,ico,col):
    d=Card(1,1); w=round(d.width(t,T6,17)+74); c=Card(w,52,26,t); c.bg([(w-18,8,24,col),(16,48,22,'blue' if col!='blue' else 'teal')]); c.pane(3,3,w-6,46,23,tint=.4)
    if ico in('linkedin',): c.icon(ico,20,15,22)
    else: c.add(f'<g transform="translate(20 15)" fill="none" stroke="#fff" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">{ico}</g>')
    c.text(52,32,t,T6,17); c.end(); c.save(n,4)
for m in(0,1): hero(m);about(m);stack(m);research(m)
projects()
button('link-portfolio','Portfolio','<circle cx="11" cy="11" r="9"/><path d="M2 11h18M11 2c5 5 5 13 0 18M11 2c-5 5-5 13 0 18"/>','teal')
button('link-linkedin','LinkedIn','linkedin','blue')
button('link-email','Email','<rect x="1.500" y="4" width="19" height="14" rx="3"/><path d="M2.500 6l8.500 6.500L19.500 6"/>','coral')
