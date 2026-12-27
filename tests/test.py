# 로그인 라이브러리는 tests/stub_supabase.js로 흉내 냄
# 실행: python3 tests/test.py  (playwright, pillow 필요). 실제 Supabase에는 접속하지 않고 가짜 서버를 씀
import base64, http.server, io, json, pathlib, threading, urllib.parse, sys
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parent.parent; OUT=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else '/tmp/lp'); OUT.mkdir(exist_ok=True)
def pic(i,w=1200,h=1500):
    c=[('#F7D6E3','#B24A78'),('#D9E8F7','#3E6FA8'),('#FBF0CF','#B98A1D'),('#DDF1E6','#2F8A66'),('#EADFF6','#7550A8')][i]; m=Image.new('RGB',(w,h),c[0]); d=ImageDraw.Draw(m); x,y=w//2,h//2
    d.ellipse((x-60,y-520,x+60,y-400),outline=c[1],width=16); d.line((x,y-400,x,y-250),fill=c[1],width=14)
    for k in range(3): d.ellipse((x-45,y-250+k*90,x+45,y-160+k*90),fill=['#fff',c[1],'#FFD21F'][k])
    d.rounded_rectangle((x-190,y+20,x+190,y+420),60,fill='#fff',outline=c[1],width=14); d.ellipse((x-90,y+130,x+90,y+310),fill=c[1]); b=io.BytesIO(); m.save(b,'JPEG'); return b.getvalue()
log=[]; SRV={'refresh':200,'n':1}; SB='https://jxliemfbdzmpehuoyyjn.supabase.co'; REC={'id':'r1','data':{'code':'R1','ver':1,'updatedAt':5,'safety':{'texture':'레진, 유리 비즈','origin':'대한민국','maker':'','use':'친구선물'},'data':{'name':'별빛 고양이 키링','category':'키링','size':'45×60mm','weight':'약 18g','colors':'핑크, 블루','tags':['고양이','별자리'],'memo':'<b>메모</b>','caution':'물에 젖지 않게 해 주세요.','photos':['ph_a1','ph_missing'],'lines':[{'matId':'m1'}]}}}
T={'lotlog_orders':[{'id':'o1','data':{'items':[{'name':'별 비즈','option':'8mm','thumbPath':'orders/a.webp'},{'name':'사진 없음','thumbPath':''}]}}],'lotmaker_recipes':[REC,{'id':'r2','data':{'code':'R2','data':{'name':'달 북마크','category':'북마크','photos':[]}}},{'id':'r3','data':{'gone':True}}],'lotmaker_runs':[{'id':'p1','data':{'code':'P-1','recipeId':'r1','data':REC['data']['data'],'mats':{},'photos':['ph_b2']}}],'lotmaker_goods':[{'id':'lot:p1','data':{'runId':'p1','code':'G-1','createdAt':9}}],'lotmaker_materials':[{'id':'m1','data':{'name':'고양이 파츠','texture':'레진'}}]}
MODE={'img':200,'web':200,'txt':200}; REQ=[]
COMP={'hero':'가방에 다는 별빛 ✨','cards':[{'title':f'다듬은 카드{i} 🎀','desc':'다듬은 설명입니다.'} for i in range(3)],'body':['다듬은 첫 문단입니다. 🌷','<img src=x onerror=alert(1)>','최고의 상품입니다.']}
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory=str(ROOT),**k)
    def log_message(*a): pass
    def out(s,c,b,t='application/json'):
        b=b if isinstance(b,bytes) else json.dumps(b).encode(); s.send_response(c); s.send_header('Content-Type',t); s.send_header('Content-Length',str(len(b))); s.end_headers(); s.wfile.write(b)
    def do_POST(s):
        n=s.rfile.read(int(s.headers.get('Content-Length') or 0)); j=json.loads(n or b'{}')
        if s.path=='/v1beta/interactions':
            REQ.append((dict(s.headers),j)); img=isinstance(j['input'],list); c=MODE['img'] if img else MODE['web'] if j.get('tools') else MODE['txt']
            if c!=200: return s.out(c,{'error':{'message':'x'}})
            return s.out(200,{'steps':[{'type':'thought'},{'type':'model_output','content':[{'type':'text','text':'```json\n'+json.dumps(COMP,ensure_ascii=False)+'\n```'}]}]})
        s.out(404,{})
    def do_GET(s):
        u=urllib.parse.urlparse(s.path)
        if u.path=='/v1beta/models': REQ.append((dict(s.headers),s.path)); return s.out(200,{'models':[{'name':'models/'+m} for m in ('gemini-3.8-flash','gemini-3.5-flash-lite','gemini-nano-banana-2.1','gemini-x-tts','imagen-4')]}) if s.headers.get('x-goog-api-key')=='AIzaGOOD' else s.out(400,{'error':{'message':'API key not valid'}})
        super().do_GET()
sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H); threading.Thread(target=sv.serve_forever,daemon=True).start(); U=f'http://127.0.0.1:{sv.server_port}/'
n=0
def fake(route):
    if SRV.get('off'): return route.abort()
    q=route.request; u=urllib.parse.urlparse(q.url); a=q.headers.get('authorization',''); cors={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*, authorization','Access-Control-Allow-Methods':'*'}
    def out(c,b,t='application/json'): route.fulfill(status=c,headers={**cors,'Content-Type':t},body=b if isinstance(b,bytes) else json.dumps(b))
    if q.method=='OPTIONS': return out(200,{})
    log.append((q.method,u.path,a))
    if u.path=='/auth/v1/logout': return out(200,{})
    if u.path=='/auth/v1/token':
        j=json.loads(q.post_data)
        if 'refresh' in u.query: good=SRV['refresh']==200
        else: good=j['password']=='pw'
        SRV['n']+=1; return out(200,{'access_token':f"t{SRV['n']}",'refresh_token':'r','expires_in':3600,'user':{'email':'a@shop.kr'}}) if good else out(400,{'error_code':'invalid_credentials','msg':'Invalid login credentials'})
    if u.path.startswith('/rest/v1/'): return out(200,T[u.path[9:]])
    return out(400,{'message':'x'}) if 'missing' in u.path else out(200,pic(1),'image/jpeg')
def gate(cx): cx.add_init_script(path=str(ROOT/'tests/stub_supabase.js')); cx.route(SB+'/**',fake)
def login(g): g.wait_for_selector('#lForm:not([hidden])'); g.fill('#lMail','a@shop.kr'); g.fill('#lPw','pw'); g.click('#lGo'); g.wait_for_selector('#f_name')
def ok(name,c,info=''):
    global n; print(('통과 ' if c else '실패 ')+name,info if not c else ''); n+=not c
with sync_playwright() as p:
    b=p.chromium.launch(); cx=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,accept_downloads=True); gate(cx); pg=cx.new_page(); err=[]; pg.on('pageerror',lambda e:err.append(str(e))); pg.on('console',lambda m:err.append(m.text) if m.type=='error' else None)
    pg.goto(U); pg.wait_for_selector('#lForm:not([hidden])'); pg.screenshot(path=OUT/'0_gate.png')
    ok('로그인 전에는 앱·초안·AI·서버 조회 없음',not pg.is_visible('#nav') and not pg.is_visible('main') and pg.locator('#f_name').count()==0 and pg.evaluate("d===null&&!db&&AI.key===''") and pg.evaluate("indexedDB.databases().then(a=>a.every(x=>x.name!=='lotpage'))") and not log)
    ok('비로그인 표·사진 조회 차단',pg.evaluate("(async()=>{const a=await sb.from('lotlog_orders').select('id');const b=await sb.storage.from('thumbnails').download('a.webp');return !!a.error&&!!b.error})()") and not log)
    pg.fill('#lMail','a@shop.kr'); pg.fill('#lPw','no'); pg.click('#lGo'); pg.wait_for_selector('#lErr:not([hidden])'); ok('틀린 비밀번호 안내','맞지 않아요' in pg.inner_text('#lErr') and not pg.is_visible('main')); pg.screenshot(path=OUT/'0_gate_err.png')
    cx.unroute(SB+'/**'); cx.route(SB+'/**',lambda q:q.abort()); pg.click('#lGo'); pg.wait_for_selector('#lErr >> text=연결하지 못했어요'); ok('네트워크 오류 안내',1); cx.unroute(SB+'/**'); cx.route(SB+'/**',fake); login(pg); ok('로그인하면 앱으로 전환',pg.is_visible('#nav') and not pg.is_visible('#login')); pg.screenshot(path=OUT/'1_empty.png')
    pg.set_input_files('#fileP',[{'name':f'{i}.jpg','mimeType':'image/jpeg','buffer':pic(i)} for i in range(5)]); pg.wait_for_function("document.querySelectorAll('.pic').length===5")
    for k,v in dict(name='별빛 고양이 키링',size='45×60mm',material='레진, 비즈',color='핑크, 블루',weight='약 18g',comp='키링 1개',kw='고양이, 별자리',mood='몽환적인',use='친구선물, 가방꾸미기').items(): pg.fill('#f_'+k,v)
    ok('컷 패널 표시',pg.is_visible('#shots'))
    for _ in range(3): pg.click('[data-a=ptAdd] >> nth=0')
    pg.wait_for_timeout(700); pg.screenshot(path=OUT/'2_write.png',full_page=True)
    ok('재질에 맞는 주의사항 자동 선택',pg.is_visible('label:has([data-n=resin]) .bd') and not pg.is_visible('label:has([data-n=acryl]) .bd') and pg.is_checked('[data-n=resin]') and pg.is_checked('[data-n=beads]') and not pg.is_checked('[data-n=acryl]'))
    pg.click('[data-a=photo] >> nth=0'); pg.wait_for_function("document.querySelector('.fo img').naturalWidth>0"); pg.fill('[data-cap]','앞면'); pg.click('.fo',position={'x':40,'y':40}); pg.screenshot(path=OUT/'3_photo.png'); ok('중심 위치',pg.evaluate('d.photos[0].x')<.4); pg.keyboard.press('Escape')
    pg.click('[data-v=view]'); pg.wait_for_timeout(500); ok('저장 카드가 맨 아래',pg.evaluate("document.querySelector('#pOut').lastElementChild.querySelector('h2').textContent")=='저장' and pg.evaluate("document.querySelector('[data-a=save]').getBoundingClientRect().top>document.querySelector('#sheet').getBoundingClientRect().bottom")); ok('빈 원산지 알림','원산지' in pg.inner_text('#miss')); pg.screenshot(path=OUT/'4_view.png')
    ok('탭 3개',pg.locator('#nav button').all_inner_texts()==['작성','미리보기·저장','설정'])
    ok('섹션 5개',pg.locator('#sheet canvas').count()==5)
    for th in ['white','pastel','beige']:
        pg.click(f'[data-a=theme][data-v={th}]'); pg.wait_for_timeout(300)
        with pg.expect_download() as D: pg.click('[data-a=save]')
        D.value.save_as(OUT/f'out_{th}.jpg'); im=Image.open(OUT/f'out_{th}.jpg'); ok(f'{th} 가로 860',im.width==860 and im.height==pg.evaluate("[...document.querySelectorAll('#sheet canvas')].reduce((a,c)=>a+c.height,0)"),im.size)
    pg.click('[data-a=scale][data-v="2"]'); pg.click('[data-a=fmt][data-v=png]'); L=[]; pg.on('download',lambda x:L.append(x)); pg.click('[data-a=saveSplit]'); pg.wait_for_timeout(4500)
    ok('섹션별 PNG 5장, 1720px',len(L)==5 and all(Image.open(x.path()).width==1720 for x in L),[x.suggested_filename for x in L]); ok('파일 이름',L[0].suggested_filename=='별빛-고양이-키링_01_대표사진과소개.png',L[0].suggested_filename)
    pg.uncheck('[data-b="1"]'); pg.wait_for_timeout(400); ok('블록 끄기',pg.locator('#sheet canvas').count()==4); pg.click('[data-a=blk][data-i="4"][data-v="-1"]'); ok('블록 순서',pg.evaluate("d.blocks.map(b=>b.k).join()")=='hero,point,body,spec,cuts,notice')
    pg.click('[data-v=write]'); N=[pg.input_value(f'#nm{i}') for i in range(3)]; print(N); ok('상품명 3안 서로 다름, 50자 이내',len(set(N))==3 and all(len(x)<=50 for x in N)); tg=pg.evaluate('tagState(d).on'); print(tg); ok('태그 10개',len(tg)==10 and len(set(tg))==10)
    pg.wait_for_timeout(300); pg.screenshot(path=OUT/'5_text.png',full_page=True)
    pg.click('.chips [aria-pressed=true] >> nth=0'); ok('태그 끄면 다음 후보가 채움',tg[0] not in pg.evaluate('tagState(d).on'))
    pg.fill('#nm0','x'*51); ok('글자 수 초과 표시','넘었' in pg.inner_text('#nc0')); pg.fill('#nm0','무료배송 키링'); ok('홍보 문구 표시','홍보' in pg.inner_text('#nc0'))
    pg.fill('#nm0','고양이 키링')
    C=pg.evaluate('autoCopy(d)'); print(C); ok('카피 3개',len(set(C))==3 and pg.evaluate('heroCopy(d)')==C[0]); pg.click('[data-a=cp][data-v="1"]'); ok('카피 선택이 이미지에 반영',pg.evaluate('heroCopy(d)')==C[1]); pg.type('#f_copy','직접 쓴 카피'); ok('직접 쓰기',pg.evaluate('heroCopy(d)')=='직접 쓴 카피' and pg.input_value('#f_copy')=='직접 쓴 카피'); pg.click('[data-a=cp][data-v="0"]')
    # 로고
    LG=Image.new('RGBA',(900,500),(0,0,0,0)); ImageDraw.Draw(LG).rectangle((150,200,749,349),fill=(20,90,200,255)); bb=io.BytesIO(); LG.save(bb,'PNG'); BLUE="(()=>{const c=document.querySelector('#sheet canvas'),p=c.getContext('2d').getImageData(0,0,860,300).data;let a=[860,300,-1,-1];for(let y=0;y<300;y++)for(let x=0;x<860;x++){const i=(y*860+x)*4;if(p[i]<60&&p[i+1]>60&&p[i+1]<120&&p[i+2]>170)a=[Math.min(a[0],x),Math.min(a[1],y),Math.max(a[2],x),Math.max(a[3],y)]}return a})()"
    pg.click('[data-v=set]'); pg.set_input_files('#fileL',{'name':'l.png','mimeType':'image/png','buffer':bb.getvalue()}); pg.wait_for_selector('.logo img'); pg.wait_for_timeout(500); g=pg.evaluate(BLUE); ok('로고: 여백 잘라 가운데, 비율·위 여백',abs(g[0]+g[2]-859)<=2 and abs((g[2]-g[0]+1)/(g[3]-g[1]+1)-4)<.15 and 102<=g[1]<=106 and 58<=g[3]-g[1]+1<=61,g)
    pg.evaluate("const e=document.querySelector('[data-logoh]');e.value=90;e.dispatchEvent(new Event('input',{bubbles:true}));0"); pg.wait_for_timeout(500); g=pg.evaluate(BLUE); ok('로고 크기 조절',88<=g[3]-g[1]+1<=91,g); pg.evaluate("const e=document.querySelector('[data-logoh]');e.value=60;e.dispatchEvent(new Event('input',{bubbles:true}));0"); pg.wait_for_timeout(400); pg.screenshot(path=OUT/'14_logo.png',full_page=True); pg.click('[data-v=view]'); pg.wait_for_timeout(300); pg.locator('#sheet canvas').first.screenshot(path=OUT/'14_hero.png'); pg.reload(); pg.wait_for_selector('.pic'); pg.wait_for_timeout(600); ok('새로고침 뒤 로고 유지',pg.evaluate(BLUE)[2]>0)
    pg.click('[data-v=set]'); pg.set_input_files('#fileL',{'name':'l.svg','mimeType':'image/svg+xml','buffer':b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 100"><script>window.hacked=1</script><rect width="400" height="100" fill="#145ac8"/></svg>'}); pg.wait_for_selector('.toast >> text=로고를 저장'); pg.wait_for_timeout(500); ok('SVG 로고',pg.evaluate(BLUE)[2]>0 and not pg.evaluate('window.hacked||false'),pg.evaluate(BLUE)); pg.set_input_files('#fileL',{'name':'l.gif','mimeType':'image/gif','buffer':b'GIF89a'}); pg.wait_for_selector('.toast.e >> text=PNG, SVG, JPG'); ok('다른 형식 거부',1)
    pg.click('[data-v=write]')
    # 문구 은행·말투
    BANKJS=r'''(()=>{const E=/\p{Extended_Pictographic}/u,full={...F,name:'달 키링',size:'1cm',material:'레진',color:'핑크',kw:'별'},bare={...F,name:'달 키링'};
      const each=(k,t)=>{const B=PHRASE_BANK[k][t];return [...B.hero,...(B.heroIf||[]).map(h=>h[1]),...B.cards.flatMap(c=>[c[1],c[2]]),...(B.body?B.body.flat():[...B.hook,...B.scene,...B.craft])]};
      if(E.test(JSON.stringify(PHRASE_CLOSE.plain)))return 'close';
      for(const [k,b] of Object.entries(PHRASE_BANK)){for(const p of ['hero','cards','hook','scene','craft','heroIf','body'])if((b.plain[p]||[]).length!==(b.cute[p]||[]).length||(b.plain[p]&&p!=='heroIf'&&b.plain[p].length<8))return k+p;
        b.plain.cards.forEach((c,i)=>{if(c[0]!==b.cute.cards[i][0]||!ICON[c[0]])throw Error(k+i)});
        for(const t of ['plain','cute'])for(const s of each(k,t)){for(const f of [full,bare]){const o=fillT(s,f);if(/[{}|¦]|\((은|이|을|과|으로)/.test(o))return o;if(t==='plain'&&E.test(o))return 'emoji '+o;if((o.match(/\p{Extended_Pictographic}/gu)||[]).length>1)return 'many '+o;}if(!fillT(s,full))return 'empty '+s}
        for(const t of ['plain','cute'])for(let i=0;i<bodyN(k);i++){const x={tone:t,f:bare,body:''},b=genBody(x,k+':'+i);if(b.split('\n\n').length<3||b.split('\n\n').some(p=>!p.trim()))return 'short '+k+i;}
        for(const t of ['plain','cute'])for(let i=0;i<PHRASE_BANK[k][t].cards.length;i++){const c=genCard({tone:t,f:bare},k+':'+i);if(!c.t||!c.d)return 'card '+k+i}
      }
      for(const n of Object.values(NOTICE))if(E.test(n[1]))return n[0];if(E.test(NOTICE.age[2])||E.test(NOTICE.metal[2]))return 'safety';return true})()'''
    B_=pg.evaluate(BANKJS); ok('문구 은행: 짝·개수·자리표시자·이모지 규칙',B_ is True,B_)
    V=pg.evaluate("(()=>{const s=new Set(),c=new Set(),h=new Set(),x=structuredClone(d);for(let i=0;i<10;i++){d.ph=d.cs=i;d.hg='';composeLocal(true);s.add(d.body);c.add(d.points.map(p=>p.t).join());h.add(autoCopy(d).join())}const r=[s.size,c.size,h.size];Object.assign(d,x);return r})()"); ok('키링: 10번 눌러도 본문·카피가 매번 다르고 특징도 9가지',V==[10,9,10],V)
    HJ='''async o=>{const T0=Sec.prototype.text,L=[],lg=logoIm;Sec.prototype.text=function(t,k){const y=this.y,r=T0.call(this,t,k);if(this.k==='hero')L.push([t,k.s,Math.round(y),Math.round(this.y)]);return r};const br=S.brand;try{if('brand' in o)S.brand=o.brand;logoIm=null;const x=structuredClone(d);x.f={...x.f,...o.f};x.cp=o.cp??0;x.hg='';x.photos=x.photos.map(p=>({...p,cap:''}));const s=(await build(x)).find(s=>s.k==='hero'),im=await imgOf(x.photos[0].id),ph=Math.round(Math.min(Math.max(860*im.naturalHeight/im.naturalWidth,860*.56),860*1.5));return {L,top:s.h-ph}}finally{Sec.prototype.text=T0;logoIm=lg;S.brand=br}}'''
    hh=lambda **k:pg.evaluate(HJ,k); R=hh(f={'copy':'짧은 카피'}); ok('히어로 순서: 브랜드→상품명→카피',[l[0] for l in R['L']]==['LITTLELOT','별빛 고양이 키링','짧은 카피'] and R['L'][1][1]>R['L'][2][1] and R['L'][0][2]==104 and 67<=R['top']-R['L'][2][3]<=69,R)
    R1=hh(f={'copy':''},cp=-1); R2=hh(f={'name':'','copy':'짧은 카피'}); R3=hh(brand='',f={'copy':'짧은 카피'}); R4=hh(brand='',f={'name':'','copy':''}); ok('빈 줄은 간격까지 빠짐',len(R1['L'])==2 and len(R2['L'])==2 and len(R3['L'])==2 and all(x['L'][0][2]==104 and 67<=x['top']-x['L'][-1][3]<=69 for x in (R1,R2,R3)) and R4['top']==0 and R1['top']<R['top'],[R1,R2,R3,R4])
    R5=hh(f={'name':'아주긴상품이름'*9,'copy':'길게 이어지는 한 줄 카피 문장 '*6}); ok('길어도 줄바꿈하고 사진과 겹치지 않음',67<=R5['top']-R5['L'][2][3]<=69 and R5['L'][2][2]>=R5['L'][1][3] and pg.evaluate("wrap('아주긴상품이름'.repeat(9),748,font(50,800)).every(l=>{mc.font=font(50,800);return mc.measureText(l).width<=748})"),R5)
    ok('조건 카피는 해당 상품에만',pg.evaluate("heroPool({...d,f:{...d.f,color:'블랙'}}).some(h=>h.t.includes('시크한 블랙'))&&!heroPool({...d,f:{...d.f,color:'핑크'}}).some(h=>h.t.includes('시크한 블랙'))"))
    ok('고른 카피는 정보를 더해도 유지',pg.evaluate("(()=>{const o=structuredClone(d);d.f.copy='';d.cp=0;d.hg=heroes(d)[1].g;const a=heroCopy(d);d.f.color='블랙, 실버';const b=heroCopy(d),c=autoCopy(d).includes(b);Object.assign(d,o);return a===b&&c})()"))
    ok('조사 자동 선택',pg.evaluate("[josa('달(은/는)'),josa('나비(은/는)'),josa('별(으로/로)'),josa('책(과/와)')].join()")=='달은,나비는,별로,책과')
    pg.evaluate('d.points=[];d.body="";d.ph=1;0'); pg.click('[data-a=compose]'); a1=pg.evaluate('JSON.stringify([d.points,d.body])'); ok('키·서버 없이 즉시 조합',not REQ and pg.evaluate("d.points.length===3&&d.body.includes('별빛 고양이 키링')&&d.body.includes('레진, 비즈')&&d.body.split('\\n\\n').length===3")); pg.wait_for_timeout(300); ok('본문 블록이 이미지에 들어감',pg.evaluate("build(d).then(L=>L.some(s=>s.k==='body'))")); pg.screenshot(path=OUT/'8_comp.png',full_page=True)
    pg.click('[data-a=tone][data-v=cute]'); ok('귀여운 말투로 즉시 전환',pg.evaluate("/\\p{Extended_Pictographic}/u.test(JSON.stringify(d.points)+d.body)&&/\\p{Extended_Pictographic}/u.test(heroCopy(d))&&d.body.includes('별빛 고양이 키링')&&noticeRows(d)[0].includes('있어요')")); pg.wait_for_timeout(500); pg.screenshot(path=OUT/'8_cute.png',full_page=True)
    with pg.expect_download() as D: pg.evaluate("S.scale=1;S.fmt='jpg';exportImg(false);0")
    D.value.save_as(OUT/'out_cute.jpg'); pg.click('[data-a=tone][data-v=plain]'); ok('담백한 말투로 돌아오면 같은 문구, 이모지 없음',pg.evaluate('JSON.stringify([d.points,d.body])')==a1 and not pg.evaluate("/\\p{Extended_Pictographic}/u.test(TEXTS.body[1](d)+TEXTS.tail[1](d))"))
    pg.click('[data-a=shuffle]'); a2=pg.evaluate('JSON.stringify([d.points,d.body])'); ok('다른 조합',a2!=a1); pg.click('[data-a=undoC]'); ok('되돌리기',pg.evaluate('JSON.stringify([d.points,d.body])')==a1)
    ok('특징 입력칸은 한 곳뿐, 순서',pg.locator('[data-pt=t]').count()==3 and pg.evaluate("['#f_name','#pics','#shots','#f_copy','#nm0','#tagI','#txD','[data-a=compose]','#pts','#ntc','#xList'].map(q=>document.querySelector(q)).every((e,i,a)=>!i||a[i-1].compareDocumentPosition(e)&4)")); pg.evaluate("document.querySelector('#txD').open=true")
    pg.fill('#pts [data-pt=t][data-i="0"]','직접 쓴 특징'); pg.fill('#bodyI','직접 쓴 본문'); ok('고친 문구가 복사용 문구에 바로 반영','직접 쓴 본문' in pg.inner_text('[data-tx=body]') and '직접 쓴 특징' in pg.inner_text('[data-tx=body]')); pg.click('[data-a=tone][data-v=cute]'); ok('직접 고친 문구는 말투를 바꿔도 유지',pg.evaluate("d.points[0].t==='직접 쓴 특징'&&d.body==='직접 쓴 본문'") and '그대로' in pg.inner_text('#xComp .note[role=status]')); pg.click('[data-a=tone][data-v=plain]'); pg.click('[data-a=compose]')
    pg.click('[data-v=write]'); pg.fill('#f_name','달빛 토끼 키링'); ok('상품명을 바꾸면 자동 문구도 갱신',pg.evaluate("d.body.includes('달빛 토끼 키링')")); pg.fill('#f_name','별빛 고양이 키링'); pg.click('[data-v=write]')
    pg.click('[data-a=refine]'); ok('키 없으면 설정 안내',not REQ and pg.is_visible('#xComp [data-a=goKey]')); pg.click('#xComp [data-a=goKey]'); ok('설정으로 이동, 키 칸은 비어 있음',pg.input_value('#aiK')=='' and pg.get_attribute('#aiK','type')=='password')
    pg.screenshot(path=OUT/'9_set.png',full_page=True); pg.click('[data-v=write]')
    pg.click('[data-a=dup]'); pg.wait_for_function('drafts.length===2')
    pg.click('[data-v=set]')
    with pg.expect_download() as D: pg.click('[data-a=backup]')
    D.value.save_as(OUT/'b.json'); B=json.loads((OUT/'b.json').read_text()); ok('백업에 초안 2개·사진 5장, 연결 정보 없음',len(B['drafts'])==2 and len(B['photos'])==5 and 'key' not in json.dumps(B['settings']) and B['logo']); pg.click('[data-v=write]')
    pg.wait_for_timeout(600); pg.reload(); pg.wait_for_selector('#f_name'); ok('새로고침 후 유지',pg.input_value('#f_name')=='별빛 고양이 키링' and pg.locator('.pic').count()==5)
    pg.evaluate('navigator.serviceWorker.ready.then(()=>1)'); cx.set_offline(True); pg.reload(); pg.wait_for_selector('.pic'); ok('오프라인 실행',pg.input_value('#f_name')=='별빛 고양이 키링'); cx.set_offline(False)
    # 다른 브라우저로 백업 가져오기
    c2=b.new_context(viewport={'width':1280,'height':860}); gate(c2); q=c2.new_page(); q.on('pageerror',lambda e:err.append(str(e))); q.goto(U); login(q); q.click('[data-v=set]'); q.set_input_files('#fileJ',str(OUT/'b.json')); q.check('#rs'); q.click('[data-ask="1"]'); q.wait_for_function('drafts.length===3'); q.wait_for_selector('.logo img'); ok('백업으로 로고 옮기기',1); q.click('[data-a=logoDel]'); q.click('[data-ask="1"]'); q.wait_for_selector('.logo',state='detached'); ok('로고 삭제하면 텍스트로',q.evaluate("!logoIm&&get('kv','logo').then(x=>!x)")); q.click('[data-v=write]'); q.click('[data-a=open] >> nth=1'); q.wait_for_timeout(700); q.screenshot(path=OUT/'6_pc.png'); ok('백업 가져오기',q.locator('.pic').count()==5)
    # Supabase
    q.evaluate("localStorage.setItem('lotmaker:supabase',JSON.stringify({url:'https://z.supabase.co',key:'zz'}))"); q.reload(); q.wait_for_selector('#f_name'); ok('AI 키를 미리 채우지 않음',q.evaluate('AI.key')=='')
    q.click('[data-a=import]'); ok('랏메이커 DB를 만들지 않음',q.evaluate("indexedDB.databases().then(a=>a.every(x=>x.name!=='lotmaker'))")); q.click('[data-a=lmLoad]'); q.wait_for_selector('[data-a=lmUse]'); q.screenshot(path=OUT/'7_import.png'); ok('완성품 1 + 레시피 1',q.locator('[data-a=lmUse]').count()==2,q.inner_text('#lmB'))
    q.click('[data-a=lmUse] >> nth=0'); q.wait_for_function("!document.querySelector('#dlg').open"); ok('자동 채움',q.input_value('#f_material')=='레진, 유리 비즈' and q.input_value('#f_origin')=='대한민국' and q.input_value('#f_kw')=='고양이, 별자리'); ok('사진 2장, 못 받은 사진 건너뜀',q.locator('.pic').count()==2)
    m0=len(log); w=q.evaluate("(async()=>{const r=[];for(const [m,p] of [['POST','/rest/v1/lotlog_orders'],['PATCH','/rest/v1/lotmaker_goods'],['DELETE','/storage/v1/object/thumbnails/x'],['POST','/auth/v1/signup'],['POST','/rest/v1/rpc/lotmaker_push'],['PUT','/auth/v1/user']])try{await guardFetch(SB_URL+p,{method:m,headers:{Authorization:'Bearer t2'}});r.push(1)}catch(e){r.push(0)}return r})()"); ok('쓰기 요청 모두 차단',sum(w)==0 and len(log)==m0)
    q.click('[data-a=importLog]'); q.wait_for_selector('[data-a=llUse]'); ok('랏로그 사진 목록',q.locator('[data-a=llUse]').count()==1); q.click('[data-a=llUse]'); q.wait_for_function('d.photos.length===3'); q.keyboard.press('Escape')
    # 실사용 컷 프롬프트 복사
    c2.grant_permissions(['clipboard-read','clipboard-write']); CB='navigator.clipboard.readText()'
    ok('키링 추천 6개 + 공통 2개, 첫 추천 선택',q.locator('[data-a=life]').count()==8 and q.locator('.life').first.locator('button').count()==6 and q.locator('[data-a=life][aria-pressed=true]').inner_text().startswith('가방 착용')); q.select_option('#f_cat','책갈피'); ok('책갈피 추천으로 바뀜','책 끼움 컷' in q.inner_text('#shots') and '가방 착용' not in q.inner_text('#shots')); q.select_option('#f_cat','팔찌'); ok('팔찌 추천','손목 착용 컷' in q.inner_text('#shots')); q.select_option('#f_cat','키링')
    ok('만들기·요금·미리보기 상자 없음',q.locator('#shots textarea,#shots [data-a=lifeStop],#shots [data-a=reShot]').count()==0 and '요금' not in q.inner_text('#shots') and '만들기' not in q.inner_text('#lifeGo')); ok('버튼 문구',q.inner_text('#lifeGo')=='고른 1컷 프롬프트 복사하기')
    q.click('[data-v=k_bag]'); q.click('#lifeGo'); ok('아무것도 안 고르면 안내',q.is_visible('#lifeMsg') and '하나 이상' in q.inner_text('#lifeMsg') and q.inner_text('#lifeGo')=='프롬프트 복사하기')
    q.click('[data-v=k_bag]'); ok('고르면 안내 사라짐',not q.is_visible('#lifeMsg')); q.click('#lifeGo'); q.wait_for_selector('.toast >> text=복사됐어요. 제미나이·GPT 앱에 제품 사진과 함께 붙여넣어 주세요.'); X=q.evaluate(CB); ok('한 컷 프롬프트',X.startswith('첨부한 제품 사진을') and '실사용 컷 이미지를 만들어' in X and all(k in X for k in ('SUBJECT LOCK','same count, order','metallic finish','Product name: 별빛 고양이 키링','Real size: 45×60mm','레진, 유리 비즈','핑크, 블루','가방 착용 컷: The product hangs','[STYLING]','First analyze the attached product','washed denim, metallic silver','Do not fall back on a plain beige canvas','Trust the photo','f/2.8','negative space')) and 'collage' not in X and '손에 든 컷' not in X,X)
    q.click('[data-v=k_hand]'); q.click('[data-v=clean]'); q.fill('#f_cust','데님 에코백에 달고 "햇살" 비치는 카페'); q.click('[data-v=window]'); ok('4컷까지만',q.evaluate('picked().length')==4 and q.inner_text('#lifeGo')=='고른 4컷 프롬프트 복사하기'); q.click('#lifeGo'); q.wait_for_timeout(200); X=q.evaluate(CB); ok('여러 컷과 직접 입력',all(k in X for k in ('이미지 4장','4 separate','1. 가방 착용 컷','데님 에코백에 달고 햇살 비치는 카페','Never show a face'))); print(X)
    q.evaluate("Object.defineProperty(navigator,'clipboard',{value:{writeText:()=>Promise.reject(Error('x'))},configurable:true});window.CP='';document.addEventListener('copy',()=>{window.CP=getSelection().toString()||document.activeElement.value});0"); q.click('#lifeGo'); q.wait_for_timeout(200); ok('복사 권한이 막혀도 예비 방식으로 복사',q.evaluate('window.CP')==X and q.locator('body > textarea').count()==0); q.evaluate('delete navigator.clipboard;0')
    AB=lambda **k:q.evaluate("o=>autoBag({...F,...o})",k); ok('자동 무드',[AB(name='블랙 락시크 키링'),AB(name='별빛 고양이 키링',color='핑크'),AB(name='파스텔 리본 키링'),AB(name='튤립 키링',color='아이보리'),AB(name='우드 이니셜 키링'),AB(name='가락지 키링')]==['hip','hip','lovely','lovely','',''],[AB(name='블랙 락시크 키링'),AB(name='별빛 고양이 키링',color='핑크'),AB(name='파스텔 리본 키링'),AB(name='튤립 키링',color='아이보리'),AB(name='우드 이니셜 키링'),AB(name='가락지 키링')])
    ok('자동 안내','제품 사진을 보고' in q.inner_text('#bagAuto')); W=dict(hip='faux-leather shoulder',street='nylon messenger',minimal='structured cream',lovely='pastel quilted pouch')
    for k,w in W.items(): q.click(f'[data-a=bag][data-v={k}]'); P_=q.evaluate("lifePrompt(d,['k_bag','k_hand'])"); ok('무드 '+k,w in P_ and not any(v in P_ for z,v in W.items() if z!=k) and 'SUBJECT LOCK' in P_ and 'First analyze' not in P_ and 'This mood comes first' in P_ and not q.is_visible('#bagAuto'))
    AU=q.evaluate("Object.keys(LIFE).filter(k=>k[1]==='_'&&k[0]==='k').map(k=>lifePrompt({...d,bag:'auto'},[k]))"); ok('자동: 키링 6종 모두 사진 분석 후 선택, 무드 고정 없음',len(AU)==6 and all('First analyze' in p and 'Choose' in p and 'This mood comes first' not in p and 'dynamic diagonal' in p and 'undefined' not in p for p in AU) and all(k in AU[2] for k in ('matte black nylon','stainless steel cafe table','lip balm','pouch zipper'))); ok('힌트 없으면 생략','hints at' not in q.evaluate("lifePrompt({...d,bag:'auto',f:{...F,name:'우드 키링'}},['k_pouch'])")); print(AU[2])
    MX=q.evaluate("Object.keys(BAG).map(b=>['k_key','k_cafe','k_phone'].map(p=>lifePrompt({...d,bag:b},[p])))"); ok('새 프리셋 3종 × 무드 4종 모두 다르고 상품 고정 포함',len({p for m in MX for p in m})==12 and all('SUBJECT LOCK' in p and 'undefined' not in p and 'f/2.8' in p for m in MX for p in m) and 'key fob' in MX[0][0] and 'stainless steel' in MX[0][1] and 'mirror selfie' in MX[3][2])
    ok('PC 3열, 모바일 2열',len({round(b['x']) for b in [q.locator('.life').first.locator('button').nth(i).bounding_box() for i in range(6)]})==3); q.set_viewport_size({'width':360,'height':800}); BX=[q.locator('.life').first.locator('button').nth(i).bounding_box() for i in range(6)]; ok('모바일 2열 3줄, 넘침 없음',len({round(b['x']) for b in BX})==2 and len({round(b['y']) for b in BX})==3 and q.evaluate('document.documentElement.scrollWidth')<=360); q.locator('.life').first.screenshot(path=OUT/'15_life.png'); q.set_viewport_size({'width':1280,'height':860})
    ok('스튜디오 클린만 고르면 무드 없음','[STYLING' not in q.evaluate("lifePrompt(d,['clean'])") and 'does not apply' in q.evaluate("lifePrompt(d,['clean','k_bag'])")); q.wait_for_timeout(600); ok('무드 저장',q.evaluate("get('drafts',d.id).then(x=>x.bag)")=='lovely'); q.click('[data-a=bag][data-v=auto]')
    q.evaluate("d._f={...d.f};d.f.size=d.f.material=d.f.color='';0"); ok('빈 상품 정보는 뺌',not any(k in q.evaluate("lifePrompt(d,['clean'])") for k in ('Real size','Material:','Color:'))); q.evaluate('Object.assign(d.f,d._f);delete d._f;0'); q.fill('#f_cust',''); ok('이미지 요청 없음',not REQ)
    q.click('[data-a=edit][data-v=detail]'); q.wait_for_function("document.querySelector('#edC')?.width>300"); q.evaluate("const e=document.querySelector('[data-ed=w]');e.value=30;e.dispatchEvent(new Event('input',{bubbles:true}))"); q.wait_for_timeout(200); q.screenshot(path=OUT/'10_edit.png'); q.click('[data-a=edSave]'); q.wait_for_function('d.shots.length===2'); ok('기기 보정 창, 자동으로 끼워 넣지 않음',q.evaluate("d.shots.map(s=>s.k+s.ai).join()")=='origfalse,detailfalse' and q.evaluate('d.photos.length')==3)
    # AI 키
    q.click('[data-v=set]'); q.click('#pSet details summary'); q.fill('#aiB','https://evil.example/v1'); q.fill('#aiK','AIzaBAD'); q.click('[data-s=ai] .btn.p'); ok('공식 주소가 아니면 저장 안 함','googleapis.com' in q.inner_text('#pSet .note.err') and q.evaluate("localStorage.getItem('lotpage:ai')") is None)
    q.evaluate("document.querySelector('#pSet details').open=true"); q.fill('#aiB',U+'v1beta'); q.click('[data-a=aiTest]'); q.wait_for_selector('#pSet .note.err >> text=맞지 않거나'); ok('틀린 키 안내',1); q.fill('#aiK','AIzaGOOD'); q.evaluate("document.querySelector('#pSet details').open=true"); q.click('[data-a=eye][data-v=aiK]'); ok('키 보기',q.get_attribute('#aiK','type')=='text'); q.click('[data-a=aiTest]'); q.wait_for_selector('#pSet .note.good >> text=모델을 목록에'); ok('연결 테스트와 모델 목록',q.locator('#aiT option').count()==2); q.click('[data-s=ai] .btn.p'); ok('키 저장',q.evaluate('AI.key')=='AIzaGOOD')
    q.click('[data-v=write]'); q.click('[data-a=useShot][data-v=hero] >> nth=1'); ok('보정 컷을 대표로',q.evaluate('d.photos[0].id===d.shots[1].id'))
    with q.expect_download() as D: q.click('[data-a=dlShot] >> nth=1')
    ok('컷 다운로드',D.value.suggested_filename.endswith('.jpg'))
    q.evaluate("d.shots.push({id:d.shots[1].id,k:'life',ai:true,pr:'k_bag',cp:'',src:''});touch();0"); q.wait_for_timeout(700); q.reload(); q.wait_for_selector('#shots .sh'); ok('예전에 만든 AI 컷도 유지','가방 착용 컷 · AI' in q.inner_text('#shots')); q.evaluate("scrollTo(0,document.querySelector('#shots').offsetTop-70)"); q.wait_for_timeout(300); q.screenshot(path=OUT/'11_shots.png',full_page=True)
    n2=len(REQ); q.click('[data-v=write]'); q.click('[data-a=compose]'); ok('즉시 조합은 AI를 부르지 않음',len(REQ)==n2); q.click('[data-a=refine]'); q.wait_for_function("!compBusy&&d.points[0].t.startsWith('다듬은')"); j_=REQ[-1][1]; ok('AI 다듬기: 검색 없음, 말투 전달, 이모지·홍보 문구 제거',len(REQ)==n2+1 and 'tools' not in j_ and '격식체' in j_['input'] and q.evaluate("d.points[0].t==='다듬은 카드0'&&d.body.startsWith('다듬은 첫 문단입니다.')&&!d.body.includes('🌷')&&!d.body.includes('최고')&&heroCopy(d)==='가방에 다는 별빛'")); q.screenshot(path=OUT/'12_ai.png',full_page=True)
    q.click('[data-a=tone][data-v=cute]'); q.click('[data-a=compose]'); q.click('[data-a=refine]'); q.wait_for_function("!compBusy&&d.points[0].t.includes('🎀')"); ok('귀여운 말투 전달','해요체' in REQ[-1][1]['input'] and q.evaluate("d.body.includes('🌷')")); b1=q.evaluate('d.body'); MODE['txt']=500; q.click('[data-a=refine]'); q.wait_for_function("!compBusy&&compErr"); ok('AI 실패면 문구 유지','바빠요' in q.inner_text('#xComp .note.err') and q.evaluate('d.body')==b1); q.click('[data-a=tone][data-v=plain]')
    q.click('[data-v=set]'); q.click('[data-a=aiDel]'); q.click('[data-ask="1"]'); q.wait_for_function("!AI.key"); ok('키 삭제',q.evaluate("localStorage.getItem('lotpage:ai')") is None); ok('서버가 받은 요청은 로그인과, 로그인한 계정의 읽기뿐',all(p=='/auth/v1/token' or (m=='GET' and a.startswith('Bearer t')) for m,p,a in log),log)
    q.click('header [data-a=newDraft]'); q.wait_for_function("d.f.name===''"); q.fill('#f_name','달빛 북마크'); ok('상품명으로 카테고리 자동 선택',q.input_value('#f_cat')=='책갈피')
    q.fill('#f_copy','가'); q.fill('#f_copy',''); q.fill('#f_copy','임시'); q.click('[data-a=cp][data-v="0"]'); ok('직접 쓴 카피를 지우면 칸도 비움',q.input_value('#f_copy')=='')
    q.click('#f_name'); q.keyboard.type(' 추가'); ok('상품명 입력 중 커서 유지, 후보 즉시 갱신',q.evaluate("document.activeElement.id")=='f_name' and '추가' in q.text_content('#xTx'))
    # 최소 입력·긴 글·작은 화면
    q.click('header [data-a=newDraft]'); q.wait_for_function("d.f.name===''"); q.fill('#f_name','긴이름'*40); q.fill('#f_size','<img src=x onerror=alert(1)>'); q.set_viewport_size({'width':320,'height':640}); q.click('[data-v=write]'); ok('320px 가로 넘침 없음',q.evaluate('document.documentElement.scrollWidth')<=320); q.click('[data-v=view]'); q.wait_for_timeout(1200); ok('사진 없이도 이미지 생성',q.locator('#sheet canvas').count()>=2,[q.locator('#sheet canvas').count(),q.evaluate('JSON.stringify([d.blocks,d.f.name.length,d.f.size,vN])'),q.inner_text('#dim'),q.evaluate('build(d).then(L=>L.map(s=>[s.k,s.h]))'),err])
    # 로그아웃·만료
    q.set_viewport_size({'width':1280,'height':860}); q.click('[data-v=write]'); q.fill('#f_name','로그아웃 직전에 쓴 이름'); q2=c2.new_page(); q2.goto(U); q2.wait_for_selector('#f_name'); ok('새 탭에서도 로그인 유지',1)
    q.click('[data-v=set]'); ok('설정에 이메일 표시',q.inner_text('#sMail')=='a@shop.kr'); q.screenshot(path=OUT/'13_account.png'); q.click('[data-a=sbOut]'); q.wait_for_selector('#lForm:not([hidden])'); ok('로그아웃하면 로그인 화면, 메모리 비움',q.evaluate('d===null&&!sess&&drafts.length===0') and '로그아웃했어요' in q.inner_text('#lMsg') and q.evaluate("localStorage.getItem('sb-jxliemfbdzmpehuoyyjn-auth-token')") is None)
    q2.wait_for_selector('#lForm:not([hidden])'); ok('다른 탭도 함께 잠김',not q2.is_visible('main')); login(q); q2.wait_for_selector('#f_name'); ok('다른 탭도 함께 열림',1); ok('로그아웃 직전 내용 보존',q.evaluate("drafts.some(x=>x.f.name==='로그아웃 직전에 쓴 이름')")); q2.close()
    EXP="const k='sb-jxliemfbdzmpehuoyyjn-auth-token',s=JSON.parse(localStorage.getItem(k));s.expires_at=1;localStorage.setItem(k,JSON.stringify(s))"
    q.evaluate(EXP); q.reload(); q.wait_for_selector('#f_name'); ok('만료된 토큰은 자동 연장',1)
    SRV['off']=1; c2.set_offline(True); q.evaluate(EXP); q.reload(); q.wait_for_selector('#lRetry:not([hidden])'); ok('오프라인에 만료면 안내와 다시 시도',not q.is_visible('main')); SRV['off']=0; c2.set_offline(False); q.click('#lRetry'); q.wait_for_selector('#f_name')
    SRV['refresh']=400; q.evaluate(EXP); q.evaluate('checkSession()'); q.wait_for_selector('#lForm:not([hidden])'); ok('세션이 끝나면 로그인 화면',not q.is_visible('main') and '다시 로그인' in q.inner_text('#lMsg'))
    login(q); SRV['off']=1; c2.set_offline(True); q.click('[data-v=set]'); q.click('[data-a=sbOut]'); q.wait_for_selector('#lRetry:not([hidden])'); ok('오프라인 로그아웃도 로그인 정보 삭제',q.evaluate("localStorage.getItem('sb-jxliemfbdzmpehuoyyjn-auth-token')") is None); c2.set_offline(False)
    err=[e for e in err if not any(c in e for c in ('400','429','500','sbErr','한도','바빠요','Error:','ERR_FAILED','ERR_INTERNET'))]; ok('콘솔 오류 없음',not err,err); b.close()
print('실패',n); sys.exit(bool(n))
