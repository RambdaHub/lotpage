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
COMP={'hero':['가방 곁을 지키는 작은 고양이','별빛을 담은 하루','최고의 키링'],'cards':[{'icon':'spark','title':f'카드{i}','desc':'설명 [1]'} for i in range(4)],'bullets':['본문 문장이에요.','<img src=x onerror=alert(1)>'],'care':['물에 젖지 않게 해 주세요.']}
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
            if img: return s.out(200,{'steps':[{'type':'thought'},{'type':'model_output','content':[{'type':'image','mime_type':'image/jpeg','data':base64.b64encode(pic(3,900,1200)).decode()}]}]})
            return s.out(200,{'steps':[{'type':'google_search_result','result':[{'search_suggestions':'<div>제안</div><script>top.x=1</script>'}]},{'type':'model_output','content':[{'type':'text','text':'```json\n'+json.dumps(COMP,ensure_ascii=False)+'\n```','annotations':[{'type':'url_citation','url':'https://shop.example/a','title':'<b>예시</b>'},{'type':'url_citation','url':'javascript:alert(1)','title':'x'}]}]}]})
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
    ok('재질에 맞는 주의사항 자동 선택',pg.is_checked('[data-n=resin]') and pg.is_checked('[data-n=beads]') and not pg.is_checked('[data-n=acryl]'))
    pg.click('[data-a=photo] >> nth=0'); pg.wait_for_function("document.querySelector('.fo img').naturalWidth>0"); pg.fill('[data-cap]','앞면'); pg.click('.fo',position={'x':40,'y':40}); pg.screenshot(path=OUT/'3_photo.png'); ok('중심 위치',pg.evaluate('d.photos[0].x')<.4); pg.keyboard.press('Escape')
    pg.click('[data-v=view]'); pg.wait_for_timeout(500); ok('저장 카드가 맨 아래',pg.evaluate("document.querySelector('#pOut').lastElementChild.querySelector('h2').textContent")=='저장' and pg.evaluate("document.querySelector('[data-a=save]').getBoundingClientRect().top>document.querySelector('#sheet').getBoundingClientRect().bottom")); ok('빈 원산지 알림','원산지' in pg.inner_text('#miss')); pg.screenshot(path=OUT/'4_view.png')
    ok('섹션 5개',pg.locator('#sheet canvas').count()==5)
    for th in ['white','pastel','beige']:
        pg.click(f'[data-a=theme][data-v={th}]'); pg.wait_for_timeout(300)
        with pg.expect_download() as D: pg.click('[data-a=save]')
        D.value.save_as(OUT/f'out_{th}.jpg'); im=Image.open(OUT/f'out_{th}.jpg'); ok(f'{th} 가로 860',im.width==860 and im.height==pg.evaluate("[...document.querySelectorAll('#sheet canvas')].reduce((a,c)=>a+c.height,0)"),im.size)
    pg.click('[data-a=scale][data-v="2"]'); pg.click('[data-a=fmt][data-v=png]'); L=[]; pg.on('download',lambda x:L.append(x)); pg.click('[data-a=saveSplit]'); pg.wait_for_timeout(4500)
    ok('섹션별 PNG 5장, 1720px',len(L)==5 and all(Image.open(x.path()).width==1720 for x in L),[x.suggested_filename for x in L]); ok('파일 이름',L[0].suggested_filename=='별빛-고양이-키링_01_대표사진과소개.png',L[0].suggested_filename)
    pg.uncheck('[data-b="1"]'); pg.wait_for_timeout(400); ok('블록 끄기',pg.locator('#sheet canvas').count()==4); pg.click('[data-a=blk][data-i="4"][data-v="-1"]'); ok('블록 순서',pg.evaluate("d.blocks.map(b=>b.k).join()")=='hero,point,cuts,notice,spec')
    pg.click('[data-v=text]'); N=[pg.input_value(f'#nm{i}') for i in range(3)]; print(N); ok('상품명 3안 서로 다름, 50자 이내',len(set(N))==3 and all(len(x)<=50 for x in N)); tg=pg.evaluate('tagState(d).on'); print(tg); ok('태그 10개',len(tg)==10 and len(set(tg))==10)
    pg.wait_for_timeout(300); pg.screenshot(path=OUT/'5_text.png',full_page=True)
    pg.click('.chips [aria-pressed=true] >> nth=0'); ok('태그 끄면 다음 후보가 채움',tg[0] not in pg.evaluate('tagState(d).on'))
    pg.fill('#nm0','x'*51); ok('글자 수 초과 표시','넘었' in pg.inner_text('#nc0')); pg.fill('#nm0','무료배송 키링'); ok('홍보 문구 표시','홍보' in pg.inner_text('#nc0'))
    pg.fill('#nm0','고양이 키링')
    C=pg.evaluate('autoCopy(d)'); print(C); ok('카피 3개',len(set(C))==3 and pg.evaluate('heroCopy(d)')==C[0]); pg.click('[data-a=cp][data-v="1"]'); ok('카피 선택이 이미지에 반영',pg.evaluate('heroCopy(d)')==C[1]); pg.type('#f_copy','직접 쓴 카피'); ok('직접 쓰기',pg.evaluate('heroCopy(d)')=='직접 쓴 카피' and pg.input_value('#f_copy')=='직접 쓴 카피'); pg.click('[data-a=cp][data-v="0"]')
    pg.click('[data-a=compose]'); ok('키 없으면 기본 문구와 설정 안내',pg.is_visible('[data-a=goKey]') and pg.locator('[data-c^=c]').count()==3); pg.screenshot(path=OUT/'8_comp.png',full_page=True); pg.click('[data-a=compUse]'); ok('기본 문구 적용',pg.evaluate('d.points.length')==3 and '벌어질' in pg.evaluate('d.f.caution')); pg.click('[data-a=goKey]'); ok('설정으로 이동, 키 칸은 비어 있음',pg.input_value('#aiK')=='' and pg.get_attribute('#aiK','type')=='password')
    pg.screenshot(path=OUT/'9_set.png',full_page=True); pg.click('[data-v=text]')
    pg.click('[data-a=dup]'); pg.wait_for_function('drafts.length===2')
    pg.click('[data-v=set]')
    with pg.expect_download() as D: pg.click('[data-a=backup]')
    D.value.save_as(OUT/'b.json'); B=json.loads((OUT/'b.json').read_text()); ok('백업에 초안 2개·사진 5장, 연결 정보 없음',len(B['drafts'])==2 and len(B['photos'])==5 and 'key' not in json.dumps(B['settings'])); pg.click('[data-v=write]')
    pg.wait_for_timeout(600); pg.reload(); pg.wait_for_selector('#f_name'); ok('새로고침 후 유지',pg.input_value('#f_name')=='별빛 고양이 키링' and pg.locator('.pic').count()==5)
    pg.evaluate('navigator.serviceWorker.ready.then(()=>1)'); cx.set_offline(True); pg.reload(); pg.wait_for_selector('.pic'); ok('오프라인 실행',pg.input_value('#f_name')=='별빛 고양이 키링'); cx.set_offline(False)
    # 다른 브라우저로 백업 가져오기
    c2=b.new_context(viewport={'width':1280,'height':860}); gate(c2); q=c2.new_page(); q.on('pageerror',lambda e:err.append(str(e))); q.goto(U); login(q); q.click('[data-v=set]'); q.set_input_files('#fileJ',str(OUT/'b.json')); q.click('[data-ask="1"]'); q.wait_for_function('drafts.length===3'); q.click('[data-v=text]'); q.click('[data-a=open] >> nth=1'); q.wait_for_timeout(700); q.screenshot(path=OUT/'6_pc.png'); ok('백업 가져오기',q.locator('.pic').count()==5)
    # Supabase
    q.evaluate("localStorage.setItem('lotmaker:supabase',JSON.stringify({url:'https://z.supabase.co',key:'zz'}))"); q.reload(); q.wait_for_selector('#f_name'); ok('AI 키를 미리 채우지 않음',q.evaluate('AI.key')=='')
    q.click('[data-a=import]'); ok('랏메이커 DB를 만들지 않음',q.evaluate("indexedDB.databases().then(a=>a.every(x=>x.name!=='lotmaker'))")); q.click('[data-a=lmLoad]'); q.wait_for_selector('[data-a=lmUse]'); q.screenshot(path=OUT/'7_import.png'); ok('완성품 1 + 레시피 1',q.locator('[data-a=lmUse]').count()==2,q.inner_text('#lmB'))
    q.click('[data-a=lmUse] >> nth=0'); q.wait_for_function("!document.querySelector('#dlg').open"); ok('자동 채움',q.input_value('#f_material')=='레진, 유리 비즈' and q.input_value('#f_origin')=='대한민국' and q.input_value('#f_kw')=='고양이, 별자리'); ok('사진 2장, 못 받은 사진 건너뜀',q.locator('.pic').count()==2)
    m0=len(log); w=q.evaluate("(async()=>{const r=[];for(const [m,p] of [['POST','/rest/v1/lotlog_orders'],['PATCH','/rest/v1/lotmaker_goods'],['DELETE','/storage/v1/object/thumbnails/x'],['POST','/auth/v1/signup'],['POST','/rest/v1/rpc/lotmaker_push'],['PUT','/auth/v1/user']])try{await guardFetch(SB_URL+p,{method:m,headers:{Authorization:'Bearer t2'}});r.push(1)}catch(e){r.push(0)}return r})()"); ok('쓰기 요청 모두 차단',sum(w)==0 and len(log)==m0)
    q.click('[data-a=importLog]'); q.wait_for_selector('[data-a=llUse]'); ok('랏로그 사진 목록',q.locator('[data-a=llUse]').count()==1); q.click('[data-a=llUse]'); q.wait_for_function('d.photos.length===3'); q.keyboard.press('Escape')
    # 사진 컷: 키 없음 → 기기 보정
    q.click('[data-a=shots3]'); q.wait_for_function('!shotBusy&&d.shots.length===4'); ok('키 없이 세 컷과 설정 안내',q.is_visible('#shots [data-a=goKey]') and not REQ and q.evaluate("d.shots.map(s=>s.k+s.ai).join()")=='origfalse,studiofalse,moodfalse,detailfalse'); ok('빈자리만 채움 (최대 5장)',q.evaluate('d.photos.length')==5)
    q.click('[data-a=aiShot] >> nth=0'); ok('AI 버튼은 키 안내만',not REQ and q.is_visible('#shots [data-a=goKey]'))
    q.click('.sh >> nth=3 >> text=대표'); ok('컷을 대표로',q.evaluate('d.photos[0].id===d.shots[3].id&&d.photos.length<=5'))
    q.click('[data-a=edit][data-v=detail]'); q.wait_for_function("document.querySelector('#edC')?.width>300"); q.evaluate("const e=document.querySelector('[data-ed=w]');e.value=30;e.dispatchEvent(new Event('input',{bubbles:true}))"); q.wait_for_timeout(200); q.screenshot(path=OUT/'10_edit.png'); q.click('[data-a=edSave]'); q.wait_for_function('d.shots.length===5'); ok('기기 보정 창',1)
    # AI 키
    q.click('[data-v=set]'); q.click('details summary'); q.fill('#aiB','https://evil.example/v1'); q.fill('#aiK','AIzaBAD'); q.click('[data-s=ai] .btn.p'); ok('공식 주소가 아니면 저장 안 함','googleapis.com' in q.inner_text('#pSet .note.err') and q.evaluate("localStorage.getItem('lotpage:ai')") is None)
    q.evaluate("document.querySelector('details').open=true"); q.fill('#aiB',U+'v1beta'); q.click('[data-a=aiTest]'); q.wait_for_selector('#pSet .note.err >> text=맞지 않거나'); ok('틀린 키 안내',1); q.fill('#aiK','AIzaGOOD'); q.evaluate("document.querySelector('details').open=true"); q.click('[data-a=eye][data-v=aiK]'); ok('키 보기',q.get_attribute('#aiK','type')=='text'); q.click('[data-a=aiTest]'); q.wait_for_selector('#pSet .note.good >> text=모델을 목록에'); ok('연결 테스트와 모델 목록',q.locator('#aiT option').count()==2 and q.locator('#aiI option').count()==1); q.click('[data-s=ai] .btn.p'); ok('키 저장',q.evaluate('AI.key')=='AIzaGOOD')
    n0=len(REQ); q.click('[data-v=write]'); q.click('[data-a=aiShot][data-v=mood]'); q.wait_for_function('!shotBusy&&d.shots.length===6'); h,j=REQ[-1]; ok('AI 컷',q.evaluate('d.shots[5].ai') and h.get('X-Goog-Api-Key',h.get('x-goog-api-key'))=='AIzaGOOD' and j['store'] is False and len(REQ)==n0+1)
    MODE['img']=429; q.click('[data-a=aiShot][data-v=studio]'); q.wait_for_function('!shotBusy&&d.shots.length===7'); ok('한도 초과면 안내하고 기기 보정','한도' in q.inner_text('#shots .note.err') and not q.evaluate('d.shots[6].ai')); q.evaluate("scrollTo(0,document.querySelector('#shots').offsetTop-70)"); q.wait_for_timeout(300); q.screenshot(path=OUT/'11_shots.png',full_page=True)
    q.click('[data-v=text]'); q.click('[data-a=compose]'); q.wait_for_function('!compBusy&&comp'); ok('AI 문구: 홍보 문구·출처 번호·위험한 링크 제거',q.evaluate("comp.src==='ai'&&comp.hero.length===2&&comp.cards[0].d==='설명'&&comp.links.length===1&&!window.x")); q.click('[data-a=heroAi] >> nth=0'); q.click('[data-a=compUse]'); ok('AI 문구 적용',q.evaluate("d.points[0].t==='카드0'&&d.points.length===3&&heroCopy(d).startsWith('가방 곁')&&TEXTS.body[1](d).includes('본문 문장')")); q.screenshot(path=OUT/'12_ai.png',full_page=True)
    MODE['web']=429; q.click('[data-a=compose]'); q.wait_for_function("!compBusy&&comp.note==='noweb'"); ok('검색 불가면 검색 없이',1); MODE['txt']=500; q.click('[data-a=compose]'); q.wait_for_function("!compBusy&&comp.src==='bank'"); ok('AI 실패면 기본 문구','바빠요' in q.inner_text('#pText .note.err'))
    q.click('[data-v=set]'); q.click('[data-a=aiDel]'); q.click('[data-ask="1"]'); q.wait_for_function("!AI.key"); ok('키 삭제',q.evaluate("localStorage.getItem('lotpage:ai')") is None); ok('서버가 받은 요청은 로그인과, 로그인한 계정의 읽기뿐',all(p=='/auth/v1/token' or (m=='GET' and a.startswith('Bearer t')) for m,p,a in log),log)
    q.click('header [data-a=newDraft]'); q.fill('#f_name','달빛 북마크'); ok('상품명으로 카테고리 자동 선택',q.input_value('#f_cat')=='책갈피')
    # 최소 입력·긴 글·작은 화면
    q.click('header [data-a=newDraft]'); q.fill('#f_name','긴이름'*40); q.fill('#f_size','<img src=x onerror=alert(1)>'); q.set_viewport_size({'width':320,'height':640}); q.click('[data-v=text]'); ok('320px 가로 넘침 없음',q.evaluate('document.documentElement.scrollWidth')<=320); q.click('[data-v=view]'); q.wait_for_timeout(300); ok('사진 없이도 이미지 생성',q.locator('#sheet canvas').count()>=2)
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
