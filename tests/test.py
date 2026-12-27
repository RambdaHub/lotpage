# 실행: python3 tests/test.py  (playwright, pillow 필요). 실제 Supabase에는 접속하지 않고 가짜 서버를 씀
import http.server, io, json, pathlib, threading, urllib.parse, sys
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parent.parent; OUT=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else '/tmp/lp'); OUT.mkdir(exist_ok=True)
def pic(i,w=1200,h=1500):
    c=[('#F7D6E3','#B24A78'),('#D9E8F7','#3E6FA8'),('#FBF0CF','#B98A1D'),('#DDF1E6','#2F8A66'),('#EADFF6','#7550A8')][i]; m=Image.new('RGB',(w,h),c[0]); d=ImageDraw.Draw(m); x,y=w//2,h//2
    d.ellipse((x-60,y-520,x+60,y-400),outline=c[1],width=16); d.line((x,y-400,x,y-250),fill=c[1],width=14)
    for k in range(3): d.ellipse((x-45,y-250+k*90,x+45,y-160+k*90),fill=['#fff',c[1],'#FFD21F'][k])
    d.rounded_rectangle((x-190,y+20,x+190,y+420),60,fill='#fff',outline=c[1],width=14); d.ellipse((x-90,y+130,x+90,y+310),fill=c[1]); b=io.BytesIO(); m.save(b,'JPEG'); return b.getvalue()
log=[]; REC={'id':'r1','data':{'code':'R1','ver':1,'updatedAt':5,'safety':{'texture':'레진, 유리 비즈','origin':'대한민국','maker':'','use':'친구선물'},'data':{'name':'별빛 고양이 키링','category':'키링','size':'45×60mm','weight':'약 18g','colors':'핑크, 블루','tags':['고양이','별자리'],'memo':'<b>메모</b>','caution':'물에 젖지 않게 해 주세요.','photos':['ph_a1','ph_missing'],'lines':[{'matId':'m1'}]}}}
T={'lotmaker_recipes':[REC,{'id':'r2','data':{'code':'R2','data':{'name':'달 북마크','category':'북마크','photos':[]}}},{'id':'r3','data':{'gone':True}}],'lotmaker_runs':[{'id':'p1','data':{'code':'P-1','recipeId':'r1','data':REC['data']['data'],'mats':{},'photos':['ph_b2']}}],'lotmaker_goods':[{'id':'lot:p1','data':{'runId':'p1','code':'G-1','createdAt':9}}],'lotmaker_materials':[{'id':'m1','data':{'name':'고양이 파츠','texture':'레진'}}]}
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory=str(ROOT),**k)
    def log_message(*a): pass
    def out(s,c,b,t='application/json'):
        b=b if isinstance(b,bytes) else json.dumps(b).encode(); s.send_response(c); s.send_header('Content-Type',t); s.send_header('Content-Length',str(len(b))); s.end_headers(); s.wfile.write(b)
    def do_POST(s):
        n=s.rfile.read(int(s.headers.get('Content-Length') or 0)); log.append(('POST',s.path)); j=json.loads(n or b'{}')
        if 'logout' in s.path: return s.out(200,{})
        s.out(200,{'access_token':'t','refresh_token':'r','expires_in':3600,'user':{'email':'a@shop.kr'}}) if j.get('password')=='pw' else s.out(400,{'error_code':'invalid_credentials'})
    def do_GET(s):
        u=urllib.parse.urlparse(s.path)
        if u.path.startswith('/rest/v1/'): log.append(('GET',s.path)); return s.out(200,T[u.path[9:]])
        if u.path.startswith('/storage/'): log.append(('GET',s.path)); return s.out(400,{}) if 'missing' in s.path else s.out(200,pic(1),'image/jpeg')
        super().do_GET()
sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H); threading.Thread(target=sv.serve_forever,daemon=True).start(); U=f'http://127.0.0.1:{sv.server_port}/'
n=0
def ok(name,c,info=''):
    global n; print(('통과 ' if c else '실패 ')+name,info if not c else ''); n+=not c
with sync_playwright() as p:
    b=p.chromium.launch(); cx=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,accept_downloads=True); pg=cx.new_page(); err=[]; pg.on('pageerror',lambda e:err.append(str(e))); pg.on('console',lambda m:err.append(m.text) if m.type=='error' else None)
    pg.goto(U); pg.wait_for_selector('#f_name'); pg.screenshot(path=OUT/'1_empty.png')
    pg.set_input_files('#fileP',[{'name':f'{i}.jpg','mimeType':'image/jpeg','buffer':pic(i)} for i in range(5)]); pg.wait_for_function("document.querySelectorAll('.pic').length===5")
    for k,v in dict(name='별빛 고양이 키링',size='45×60mm',material='레진, 비즈',color='핑크, 블루',weight='약 18g',comp='키링 1개',kw='고양이, 별자리',mood='몽환적인',use='친구선물, 가방꾸미기').items(): pg.fill('#f_'+k,v)
    pg.click('[data-a=copyIdea]')
    for _ in range(3): pg.click('[data-a=ptAdd] >> nth=0')
    pg.wait_for_timeout(700); pg.screenshot(path=OUT/'2_write.png',full_page=True)
    ok('재질에 맞는 주의사항 자동 선택',pg.is_checked('[data-n=resin]') and pg.is_checked('[data-n=beads]') and not pg.is_checked('[data-n=acryl]'))
    pg.click('[data-a=photo] >> nth=0'); pg.wait_for_function("document.querySelector('.fo img').naturalWidth>0"); pg.fill('[data-cap]','앞면'); pg.click('.fo',position={'x':40,'y':40}); pg.screenshot(path=OUT/'3_photo.png'); ok('중심 위치',pg.evaluate('d.photos[0].x')<.4); pg.keyboard.press('Escape')
    pg.click('[data-v=view]'); pg.wait_for_timeout(500); ok('빈 원산지 알림','원산지' in pg.inner_text('#miss')); pg.screenshot(path=OUT/'4_view.png')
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
    pg.click('[data-a=dup]'); pg.wait_for_function('drafts.length===2')
    pg.click('[data-a=settings]')
    with pg.expect_download() as D: pg.click('[data-a=backup]')
    D.value.save_as(OUT/'b.json'); B=json.loads((OUT/'b.json').read_text()); ok('백업에 초안 2개·사진 5장, 연결 정보 없음',len(B['drafts'])==2 and len(B['photos'])==5 and 'key' not in json.dumps(B['settings'])); pg.keyboard.press('Escape')
    pg.wait_for_timeout(600); pg.reload(); pg.wait_for_selector('#f_name'); ok('새로고침 후 유지',pg.input_value('#f_name')=='별빛 고양이 키링' and pg.locator('.pic').count()==5)
    pg.evaluate('navigator.serviceWorker.ready.then(()=>1)'); cx.set_offline(True); pg.reload(); pg.wait_for_selector('.pic'); ok('오프라인 실행',pg.input_value('#f_name')=='별빛 고양이 키링'); cx.set_offline(False)
    # 다른 브라우저로 백업 가져오기
    c2=b.new_context(viewport={'width':1280,'height':860}); q=c2.new_page(); q.on('pageerror',lambda e:err.append(str(e))); q.goto(U); q.wait_for_selector('#f_name'); q.click('[data-a=settings]'); q.set_input_files('#fileJ',str(OUT/'b.json')); q.click('[data-ask="1"]'); q.wait_for_function('drafts.length===3'); q.click('[data-v=text]'); q.click('[data-a=open] >> nth=1'); q.wait_for_timeout(700); q.screenshot(path=OUT/'6_pc.png'); ok('백업 가져오기',q.locator('.pic').count()==5)
    # Supabase
    q.click('[data-a=import]'); ok('랏메이커 DB를 만들지 않음',q.evaluate("indexedDB.databases().then(a=>a.every(x=>x.name!=='lotmaker'))")); q.click('[data-a=lmLoad]'); q.fill('#sbU',U); q.fill('#sbK','sb_secret_x'); q.click('#gB .btn.p'); ok('secret 키 거부','secret' in q.inner_text('#gE'))
    q.fill('#sbK','sb_publishable_x'); q.click('#gB .btn.p'); q.fill('#sbM','a@shop.kr'); q.fill('#sbP','no'); q.click('#gB .btn.p'); q.wait_for_selector('#gE:not([hidden])'); q.fill('#sbP','pw'); q.click('#gB .btn.p'); q.wait_for_selector('[data-a=lmUse]'); q.screenshot(path=OUT/'7_import.png'); ok('완성품 1 + 레시피 1',q.locator('[data-a=lmUse]').count()==2,q.inner_text('#lmB'))
    q.click('[data-a=lmUse] >> nth=0'); q.wait_for_function("!document.querySelector('#dlg').open"); ok('자동 채움',q.input_value('#f_material')=='레진, 유리 비즈' and q.input_value('#f_origin')=='대한민국' and q.input_value('#f_kw')=='고양이, 별자리'); ok('사진 2장, 못 받은 사진 건너뜀',q.locator('.pic').count()==2)
    w=q.evaluate("(async()=>{const r=[];for(const [m,p] of [['POST','/rest/v1/lotlog_orders'],['PATCH','/rest/v1/lotmaker_goods'],['DELETE','/storage/v1/object/thumbnails/x'],['POST','/auth/v1/signup'],['POST','/rest/v1/rpc/lotmaker_push']])try{await sbSend(m,p,{body:{}});r.push(1)}catch(e){r.push(0)}return r})()"); ok('쓰기 요청 모두 차단',sum(w)==0); ok('서버가 받은 요청은 읽기와 로그인뿐',all(m=='GET' or u.startswith('/auth/v1/token') for m,u in log))
    # 최소 입력·긴 글·작은 화면
    q.click('header [data-a=newDraft]'); q.fill('#f_name','긴이름'*40); q.fill('#f_size','<img src=x onerror=alert(1)>'); q.set_viewport_size({'width':320,'height':640}); q.click('[data-v=text]'); ok('320px 가로 넘침 없음',q.evaluate('document.documentElement.scrollWidth')<=320); q.click('[data-v=view]'); q.wait_for_timeout(300); ok('사진 없이도 이미지 생성',q.locator('#sheet canvas').count()>=2)
    err=[e for e in err if '400' not in e]; ok('콘솔 오류 없음',not err,err); b.close()
print('실패',n); sys.exit(bool(n))
