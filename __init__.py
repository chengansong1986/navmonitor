import json, time, urllib.request, urllib.error
from py4web import action, request, response

PAGE = r"""<!DOCTYPE html><html lang="zh"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>我的导航 · 存活监控</title>
<style>
body{font-family:system-ui,sans-serif;margin:0;background:#0f1115;color:#e8eaf0}
header{padding:20px 16px 8px}h1{font-size:22px;margin:0}
main{padding:8px 16px 40px;max-width:860px;margin:auto}
h2{font-size:16px;color:#9aa3b2;margin:22px 0 10px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:10px}
.card{background:#1a1e27;border:1px solid #2a2f3c;border-radius:12px;padding:14px;cursor:pointer}
.card:hover{border-color:#4a7dff}.card b{display:block;margin-bottom:4px}
.card span{font-size:12px;color:#9aa3b2;word-break:break-all}
.row{display:flex;align-items:center;gap:10px;background:#1a1e27;border:1px solid #2a2f3c;
border-radius:12px;padding:12px 14px;margin-bottom:8px}
.dot{width:10px;height:10px;border-radius:50%;background:#666;flex:none}
.ok{background:#2ecc71}.bad{background:#e74c3c}.wait{background:#f1c40f}
.row .u{flex:1;word-break:break-all;font-size:14px}.row .s{font-size:12px;color:#9aa3b2}
button{background:#4a7dff;color:#fff;border:0;border-radius:8px;padding:8px 14px;cursor:pointer}
button.ghost{background:#2a2f3c}input{background:#1a1e27;border:1px solid #2a2f3c;color:#e8eaf0;
border-radius:8px;padding:9px;width:100%;box-sizing:border-box;margin-bottom:8px}
.del{color:#e74c3c;background:none;padding:4px}
</style></head><body>
<header><h1>我的导航 · 存活监控</h1></header><main>
<h2>书签</h2><div class="grid" id="marks"></div>
<h2>添加书签</h2>
<input id="mname" placeholder="名称"><input id="murl" placeholder="https://...">
<button onclick="addMark()">添加</button>
<h2>存活监控 <button class="ghost" onclick="checkAll()">立即检测</button></h2>
<div id="mons"></div>
<input id="monurl" placeholder="要监控的网址 https://...">
<button onclick="addMon()">添加监控</button>
</main><script>
const DEF_M=[["优选IP订阅 all","https://cdn.jsdelivr.net/gh/chengansong1986/cf-ips@main/all.txt"],
["GitHub cf-ips","https://github.com/chengansong1986/cf-ips"],
["Cloudflare 控制台","https://dash.cloudflare.com"],
["Altare 控制台","https://console.altare.gg/apps"],
["Uppcoder 控制台","https://portal.uppcoder.com"]];
const DEF_U=["https://cdn.jsdelivr.net/gh/chengansong1986/cf-ips@main/all.txt",
"https://zaaflvdv-jam-py-placeholder.apps-6.websson.cloud"];
let marks=JSON.parse(localStorage.marks||"null")||DEF_M;
let mons=JSON.parse(localStorage.mons||"null")||DEF_U;
function save(){localStorage.marks=JSON.stringify(marks);localStorage.mons=JSON.stringify(mons)}
function render(){
 document.getElementById('marks').innerHTML=marks.map((m,i)=>
  `<div class="card" onclick="open('${m[1]}')"><b>${m[0]}</b><span>${m[1]}</span>
   <br><button class="del" onclick="event.stopPropagation();marks.splice(${i},1);save();render()">删除</button></div>`).join('');
 document.getElementById('mons').innerHTML=mons.map((u,i)=>
  `<div class="row"><div class="dot" id="d${i}"></div><div class="u">${u}</div>
   <div class="s" id="s${i}">未检测</div>
   <button class="del" onclick="mons.splice(${i},1);save();render()">删除</button></div>`).join('');
}
function addMark(){const n=mname.value.trim(),u=murl.value.trim();if(!n||!u)return;
 marks.push([n,u]);save();render();mname.value=murl.value=''}
function addMon(){const u=monurl.value.trim();if(!u)return;mons.push(u);save();render();monurl.value='';checkAll()}
async function checkAll(){for(let i=0;i<mons.length;i++){
 const d=document.getElementById('d'+i),s=document.getElementById('s'+i);
 if(!d)continue;d.className='dot wait';s.textContent='检测中…';
 try{const r=await fetch('api/check?url='+encodeURIComponent(mons[i]));const j=await r.json();
  d.className='dot '+(j.ok?'ok':'bad');
  s.textContent=j.ok?('正常 '+j.status+' · '+j.ms+'ms'):('异常 '+(j.status||j.error||''));
 }catch(e){d.className='dot bad';s.textContent='检测失败'}}}
render();checkAll();setInterval(checkAll,1800000);
</script></body></html>"""

@action("index")
def index():
    response.headers["Content-Type"] = "text/html; charset=utf-8"
    return PAGE

@action("api/check")
def check():
    url = request.query.get("url", "")
    response.headers["Content-Type"] = "application/json"
    if not url.startswith(("http://", "https://")):
        return json.dumps({"ok": False, "error": "bad url"})
    t0 = time.time()
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "nav-monitor"})
        with urllib.request.urlopen(req, timeout=10) as r:
            r.read(2048)
            return json.dumps({"ok": r.status < 400, "status": r.status,
                               "ms": int((time.time() - t0) * 1000)})
    except urllib.error.HTTPError as e:
        return json.dumps({"ok": e.code < 400, "status": e.code,
                           "ms": int((time.time() - t0) * 1000)})
    except Exception as e:
        return json.dumps({"ok": False, "error": str(e)[:80],
                           "ms": int((time.time() - t0) * 1000)})
