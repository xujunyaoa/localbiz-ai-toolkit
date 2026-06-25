"""LocalBiz AI Toolkit - FastAPI Backend"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
import uvicorn

from lib.database import (
    get_today_usage, record_usage, is_activated, activate_code,
    claim_from_pool, get_unused_count, generate_codes, get_code_stats,
    get_setting, set_setting, get_all_settings, get_all_codes
)
from lib.generators import TOOLS, INDUSTRIES
from lib.config import ADMIN_PASSWORD

app = FastAPI(title="LocalBiz AI Toolkit", version="1.0.0")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def get_fingerprint(request: Request) -> str:
    fp = request.query_params.get("fp", "")
    if not fp:
        fp = request.headers.get("X-Fingerprint", "")
    if not fp:
        fp = request.client.host
    return fp


def check_admin_auth(request: Request) -> bool:
    pwd = get_setting("admin_password", "") or ADMIN_PASSWORD
    if not pwd:
        return True
    cookie_pwd = request.cookies.get("admin_pwd", "")
    if cookie_pwd == pwd:
        return True
    header_pwd = request.headers.get("X-Admin-Password", "")
    if header_pwd == pwd:
        return True
    query_pwd = request.query_params.get("pwd", "")
    if query_pwd == pwd:
        return True
    return False


@app.get("/", response_class=HTMLResponse)
async def index():
    html_path = os.path.join(BASE_DIR, "static", "index.html")
    with open(html_path, "r", encoding="utf-8") as f:
        return HTMLResponse(f.read())


@app.get("/api/tools")
async def get_tools():
    result = [{"key": k, "name": v["name"], "desc": v["desc"]} for k, v in TOOLS.items()]
    return JSONResponse({"tools": result})


@app.get("/api/industries")
async def get_industries():
    return JSONResponse({"industries": INDUSTRIES})


@app.get("/api/usage")
async def check_usage(request: Request):
    fp = get_fingerprint(request)
    activated = is_activated(fp)
    today_used = get_today_usage(fp)
    free_limit = 3
    remaining = max(0, free_limit - today_used) if not activated else 999
    return JSONResponse({
        "fingerprint": fp, "activated": activated, "today_used": today_used,
        "free_limit": free_limit, "remaining": remaining, "unlimited": activated,
    })


@app.post("/api/generate")
async def generate(request: Request):
    fp = get_fingerprint(request)
    body = await request.json()
    tool_key = body.get("tool", "")
    params = body.get("params", {})
    if tool_key not in TOOLS:
        return JSONResponse({"error": "Unknown tool"}, status_code=400)
    activated = is_activated(fp)
    if not activated:
        today_used = get_today_usage(fp)
        if today_used >= 3:
            return JSONResponse({"error": "free_limit_reached", "message": "Daily free limit reached. Please activate.", "today_used": today_used, "free_limit": 3}, status_code=403)
    tool = TOOLS[tool_key]
    result = tool["func"](params)
    if not activated:
        record_usage(fp, tool_key)
    return JSONResponse(result)


@app.post("/api/activate")
async def activate(request: Request):
    fp = get_fingerprint(request)
    body = await request.json()
    code = body.get("code", "").strip()
    if not code:
        return JSONResponse({"success": False, "message": "Please enter an activation code"}, status_code=400)
    success, message = activate_code(code, fp)
    return JSONResponse({"success": success, "message": message})


@app.get("/claim", response_class=HTMLResponse)
async def claim_page():
    return HTMLResponse(CLAIM_HTML)


@app.post("/api/claim")
async def api_claim(request: Request):
    body = await request.json()
    secret = body.get("secret", "").strip()
    if not secret:
        return JSONResponse({"success": False, "message": "Please enter the secret code"})
    correct_secret = get_setting("claim_secret", "")
    if not correct_secret:
        return JSONResponse({"success": False, "message": "Claim feature not configured."})
    if secret != correct_secret:
        return JSONResponse({"success": False, "message": "Invalid secret code."})
    fp = get_fingerprint(request)
    success, result = claim_from_pool(fp)
    if not success:
        return JSONResponse({"success": False, "message": result})
    return JSONResponse({"success": True, "code": result})


@app.get("/admin/codes", response_class=HTMLResponse)
async def admin_codes(request: Request):
    if not check_admin_auth(request):
        return HTMLResponse(get_admin_login_html())
    stats = get_code_stats()
    html = ADMIN_CODES_HTML.replace("{{total}}", str(stats['total'])).replace("{{unused}}", str(stats['unused'])).replace("{{used}}", str(stats['used'])).replace("{{users}}", str(stats['activated_users']))
    return HTMLResponse(html)


@app.get("/api/admin/codes-list")
async def api_codes_list(request: Request):
    if not check_admin_auth(request):
        return JSONResponse({"error": "unauthorized"}, status_code=401)
    return JSONResponse(get_all_codes())


@app.post("/api/admin/generate-codes")
async def api_generate_codes(request: Request):
    if not check_admin_auth(request):
        return JSONResponse({"success": False, "message": "Unauthorized"}, status_code=401)
    try:
        body = await request.json()
        count = int(body.get("count", 10))
        if count < 1 or count > 1000:
            return JSONResponse({"success": False, "message": "Count must be 1-1000"})
        codes = generate_codes(count)
        return JSONResponse({"success": True, "codes": codes, "message": f"Generated {len(codes)} new codes"})
    except Exception as e:
        return JSONResponse({"success": False, "message": str(e)})


@app.get("/admin/settings", response_class=HTMLResponse)
async def admin_settings(request: Request):
    if not check_admin_auth(request):
        return HTMLResponse(get_admin_login_html())
    settings = get_all_settings()
    def val(key, default=""):
        return settings.get(key, default)
    html = ADMIN_SETTINGS_HTML.replace("{{openai_api_key}}", val('openai_api_key')).replace("{{openai_base_url}}", val('openai_base_url', 'https://api.openai.com/v1')).replace("{{openai_model}}", val('openai_model', 'gpt-4o-mini')).replace("{{ai_timeout}}", val('ai_timeout', '60')).replace("{{claim_secret}}", val('claim_secret', '')).replace("{{admin_password}}", val('admin_password', ''))
    return HTMLResponse(html)


@app.post("/api/admin/settings")
async def save_settings(request: Request):
    try:
        body = await request.json()
        for key, value in body.items():
            if key in ["ai_provider", "openai_api_key", "openai_base_url", "openai_model", "ai_timeout", "claim_secret", "admin_password"]:
                set_setting(key, str(value))
        return JSONResponse({"success": True, "message": "Settings saved successfully"})
    except Exception as e:
        return JSONResponse({"success": False, "message": f"Save failed: {str(e)}"}, status_code=500)


@app.post("/api/admin/test-ai")
async def api_test_ai():
    from lib.ai_engine import generate_with_ai, is_ai_configured
    if not is_ai_configured():
        return JSONResponse({"success": False, "message": "AI not configured. Add API Key first."})
    test_params = {"platform": "Instagram", "industry": "Food & Beverage", "store_name": "Test Cafe", "city": "New York", "address": "123 Main St", "phone": "555-0123", "activity": "Grand opening special", "feature": "Cozy atmosphere", "style": "Engaging"}
    success, content, error = generate_with_ai("slogan", test_params)
    if success and content:
        return JSONResponse({"success": True, "model": "gpt-4o-mini", "chars": len(content), "preview": content[:200]})
    return JSONResponse({"success": False, "message": error})


# ============================================================
# HTML Templates (separated to avoid f-string issues)
# ============================================================

CLAIM_HTML = """<!DOCTYPE html>
<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Claim Activation Code</title>
<style>
body{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;display:flex;justify-content:center;align-items:center;min-height:100vh;margin:0;background:linear-gradient(135deg,#667eea 0%,#764ba2 100%)}
.card{background:#fff;padding:40px 30px;border-radius:16px;box-shadow:0 20px 60px rgba(0,0,0,.3);text-align:center;max-width:420px;width:90%}
.icon{font-size:48px;margin-bottom:16px}
h2{margin:0 0 8px;color:#333}
p{color:#666;margin:0 0 20px;font-size:14px}
.input-group{margin-bottom:16px}
.input-group input{width:100%;padding:12px 16px;border:2px solid #e0e0e0;border-radius:10px;font-size:18px;text-align:center;letter-spacing:4px;outline:none;box-sizing:border-box}
.input-group input:focus{border-color:#667eea}
.btn{width:100%;padding:12px;background:#667eea;color:#fff;border:none;border-radius:10px;font-size:15px;font-weight:600;cursor:pointer}
.btn:hover{background:#5a6fd6}
.btn:disabled{background:#ccc;cursor:not-allowed}
.result{margin-top:16px;padding:16px;border-radius:10px;display:none}
.result.success{background:#e8f5e9;color:#2e7d32;display:block}
.result.error{background:#ffebee;color:#c62828;display:block}
.code-box{background:#f5f5f5;padding:14px;border-radius:10px;font-family:monospace;font-size:22px;color:#333;letter-spacing:3px;margin:12px 0;user-select:all}
.copy-btn{padding:8px 20px;background:#4CAF50;color:#fff;border:none;border-radius:8px;font-size:13px;cursor:pointer;margin-top:8px}
.link-btn{display:inline-block;margin-top:12px;padding:10px 28px;background:#667eea;color:#fff;border:none;border-radius:8px;font-size:14px;cursor:pointer;text-decoration:none}
.hint{font-size:12px;color:#999;margin-top:12px}
</style></head><body>
<div class="card">
    <div class="icon"></div>
    <h2>Claim Your Activation Code</h2>
    <p>Enter the secret code from your purchase</p>
    <div class="input-group"><input type="text" id="secret" placeholder="Enter secret code" maxlength="20" onkeydown="if(event.key==='Enter')claim()"></div>
    <button class="btn" id="claimBtn" onclick="claim()">Claim Code</button>
    <div class="result" id="result"></div>
    <div class="hint">Secret code provided by the seller after purchase</div>
</div>
<script>
function genFp(){const ua=navigator.userAgent;const s=screen.width+'x'+screen.height;const tz=Intl.DateTimeFormat().resolvedOptions().timeZone;let h=0;const str=ua+s+tz;for(let i=0;i<str.length;i++){h=((h<<5)-h)+str.charCodeAt(i);h|=0}return'fp_'+Math.abs(h).toString(36)}
async function claim(){
const secret=document.getElementById('secret').value.trim();
if(!secret){document.getElementById('secret').focus();return}
const btn=document.getElementById('claimBtn');btn.disabled=true;btn.textContent='Claiming...';
try{const res=await fetch('/api/claim',{method:'POST',headers:{'Content-Type':'application/json','X-Fingerprint':genFp()},body:JSON.stringify({secret})});
const data=await res.json();const result=document.getElementById('result');
if(data.success){result.className='result success';result.innerHTML='<strong>Success!</strong><div class="code-box">'+data.code+'</div><button class="copy-btn" onclick="copyCode()">Copy Code</button><br><a class="link-btn" href="/?code='+data.code+'&fp='+genFp()+'">Activate Now</a>'}
else{result.className='result error';result.innerHTML=data.message}
}catch(e){document.getElementById('result').className='result error';document.getElementById('result').innerHTML='Network error'}
finally{btn.disabled=false;btn.textContent='Claim Code'}}
function copyCode(){const code=document.querySelector('.code-box').textContent;if(navigator.clipboard){navigator.clipboard.writeText(code)}else{const ta=document.createElement('textarea');ta.value=code;ta.style.cssText='position:fixed;left:-9999px';document.body.appendChild(ta);ta.select();document.execCommand('copy');document.body.removeChild(ta)}document.querySelector('.copy-btn').textContent='Copied!'}
</script></body></html>"""


ADMIN_CODES_HTML = """<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>Code Management</title>
<style>
body{font-family:system-ui;max-width:1200px;margin:40px auto;padding:20px;background:#f5f5f5}
.nav{display:flex;gap:10px;margin-bottom:20px}
.nav a{padding:8px 16px;border-radius:8px;text-decoration:none}
.nav .active{background:#1a73e8;color:#fff}
.nav .inactive{background:#fff;color:#666;box-shadow:0 1px 3px rgba(0,0,0,.1)}
.stats{display:flex;gap:10px;margin-bottom:20px;flex-wrap:wrap}
.stat{background:#fff;padding:15px 25px;border-radius:8px;box-shadow:0 2px 8px rgba(0,0,0,.08)}
.stat .num{font-size:28px;font-weight:bold;color:#1a73e8}
.toolbar{display:flex;gap:10px;align-items:center;margin-bottom:15px;flex-wrap:wrap}
.toolbar input,.toolbar select{padding:8px 12px;border:1px solid #ddd;border-radius:6px;font-size:14px}
.toolbar input[type=number]{width:80px}
.btn{padding:8px 16px;border:none;border-radius:6px;font-size:14px;cursor:pointer;font-weight:500}
.btn-primary{background:#1a73e8;color:#fff}
.btn-success{background:#4CAF50;color:#fff}
.btn-warning{background:#FF9800;color:#fff}
.btn-sm{padding:4px 10px;font-size:12px}
table{width:100%;border-collapse:collapse;background:#fff;border-radius:8px;overflow:hidden;box-shadow:0 2px 8px rgba(0,0,0,.08)}
th,td{padding:10px 12px;text-align:left;border-bottom:1px solid #eee;font-size:13px}
th{background:#1a73e8;color:#fff}
tr:hover{background:#f8f9ff}
.toast{position:fixed;top:20px;right:20px;padding:12px 20px;border-radius:8px;color:#fff;z-index:1000;display:none}
.toast.show{display:block}
.toast.success{background:#4CAF50}
.toast.error{background:#f44336}
.tip-box{background:#fff3e0;border:1px solid #FFE0B2;border-radius:8px;padding:12px 16px;margin-bottom:15px;font-size:13px;color:#E65100}
</style></head><body>
<div class="nav">
    <a href="/admin/codes" class="active">Code Management</a>
    <a href="/admin/settings" class="inactive">Settings</a>
</div>
<h1>Activation Code Management</h1>
<div class="tip-box">
    <strong>Auto-delivery:</strong> Buyers enter secret code at <code>/claim</code> to receive their activation code.
    Go to <a href="/admin/settings">Settings</a> to configure the secret code.
</div>
<div class="stats">
    <div class="stat"><div class="num">{{total}}</div><div>Total Codes</div></div>
    <div class="stat"><div class="num" style="color:#4CAF50">{{unused}}</div><div>Unused</div></div>
    <div class="stat"><div class="num" style="color:#FF9800">{{used}}</div><div>Used</div></div>
    <div class="stat"><div class="num" style="color:#9C27B0">{{users}}</div><div>Activated Users</div></div>
</div>
<div class="toolbar">
    <input type="number" id="genCount" value="10" min="1" max="1000" placeholder="Count">
    <button class="btn btn-primary" onclick="generateCodes()">Generate Codes</button>
    <button class="btn btn-warning btn-sm" onclick="selectAll()">Select All</button>
    <button class="btn btn-success btn-sm" onclick="copySelected()">Copy Selected</button>
    <span id="selectedCount" style="color:#666;font-size:13px">Selected: 0</span>
</div>
<table>
    <thead><tr><th><input type="checkbox" id="checkAll" onchange="toggleAll()"></th><th>Code</th><th>Status</th><th>Action</th><th>Used By</th><th>Used At</th></tr></thead>
    <tbody id="codeTable"></tbody>
</table>
<div class="toast" id="toast"></div>
<script>
let allCodes=[];
async function loadCodes(){
    try{const res=await fetch('/api/admin/codes-list');allCodes=await res.json();renderTable()}
    catch(e){showToast('Load failed: '+e.message,'error')}
}
function renderTable(){
    const tbody=document.getElementById('codeTable');
    tbody.innerHTML=allCodes.map(c=>{
        const status=c.is_used?'<span style="color:#999">Used</span>':'<span style="color:#4CAF50;font-weight:bold">Unused</span>';
        return '<tr><td><input type="checkbox" class="code-check" value="'+c.code+'" onchange="updateSelectedCount()"></td><td><code>'+c.code+'</code></td><td>'+status+'</td><td><button class="btn btn-sm" style="border:1px solid #1a73e8;color:#1a73e8;background:none" onclick="copyCode(this,\\''+c.code+'\\')">Copy</button></td><td>'+(c.used_by_fingerprint||'-')+'</td><td>'+(c.used_at||'-')+'</td></tr>';
    }).join('');
    document.getElementById('checkAll').checked=false;
    updateSelectedCount();
}
function toggleAll(){const checked=document.getElementById('checkAll').checked;document.querySelectorAll('.code-check').forEach(cb=>cb.checked=checked);updateSelectedCount()}
function selectAll(){const cbs=document.querySelectorAll('.code-check');const allChecked=Array.from(cbs).every(cb=>cb.checked);cbs.forEach(cb=>cb.checked=!allChecked);updateSelectedCount()}
function updateSelectedCount(){const count=document.querySelectorAll('.code-check:checked').length;document.getElementById('selectedCount').textContent='Selected: '+count}
function copyCode(btn,code){if(navigator.clipboard){navigator.clipboard.writeText(code).then(()=>{btn.textContent='Copied!';setTimeout(()=>btn.textContent='Copy',2000)})}else{const ta=document.createElement('textarea');ta.value=code;ta.style.cssText='position:fixed;left:-9999px';document.body.appendChild(ta);ta.select();document.execCommand('copy');document.body.removeChild(ta);btn.textContent='Copied!'}}
function copySelected(){const selected=Array.from(document.querySelectorAll('.code-check:checked')).map(cb=>cb.value);if(!selected.length){showToast('Select codes first','error');return};const text=selected.join('\\n');if(navigator.clipboard){navigator.clipboard.writeText(text).then(()=>showToast('Copied '+selected.length+' codes','success'))}}
async function generateCodes(){const count=parseInt(document.getElementById('genCount').value);if(!count||count<1){showToast('Enter valid count','error');return}if(count>1000){showToast('Max 1000 per batch','error');return}try{const res=await fetch('/api/admin/generate-codes',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({count})});const result=await res.json();if(result.success){showToast(result.message,'success');loadCodes()}else{showToast(result.message,'error')}}catch(e){showToast('Failed: '+e.message,'error')}}
function showToast(msg,type){const t=document.getElementById('toast');t.textContent=msg;t.className='toast show '+(type||'success');setTimeout(()=>t.className='toast',2000)}
loadCodes();
</script></body></html>"""


ADMIN_SETTINGS_HTML = """<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>Settings</title>
<style>
body{font-family:system-ui;max-width:800px;margin:40px auto;padding:20px;background:#f5f5f5}
.card{background:#fff;border-radius:12px;padding:20px;margin-bottom:20px;box-shadow:0 2px 8px rgba(0,0,0,.08)}
.card h2{margin:0 0 20px;padding-bottom:10px;border-bottom:2px solid #6C63FF;color:#333;font-size:18px}
.form-group{margin-bottom:15px}
.form-group label{display:block;font-weight:600;margin-bottom:5px;color:#555;font-size:14px}
.form-group input,.form-group select{width:100%;padding:10px 12px;border:1px solid #ddd;border-radius:8px;font-size:14px;box-sizing:border-box}
.form-group small{color:#999;font-size:12px}
.form-row{display:grid;grid-template-columns:1fr 1fr;gap:15px}
.btn{padding:10px 20px;border:none;border-radius:8px;font-size:14px;font-weight:600;cursor:pointer}
.btn-primary{background:#6C63FF;color:#fff}
.btn-warning{background:#faad14;color:#fff}
.btn-success{background:#52c41a;color:#fff}
.btn-group{display:flex;gap:10px;margin-top:20px}
.nav{display:flex;gap:10px;margin-bottom:20px}
.nav a{padding:8px 16px;background:#fff;border-radius:8px;text-decoration:none;color:#666;box-shadow:0 1px 3px rgba(0,0,0,.1)}
.nav a.active{background:#6C63FF;color:#fff}
.toast{position:fixed;top:20px;right:20px;padding:12px 20px;border-radius:8px;color:#fff;font-size:14px;z-index:1000;display:none}
.toast.success{background:#52c41a}
.toast.error{background:#ff4d4f}
</style></head><body>
<div class="nav">
    <a href="/admin/codes">Code Management</a>
    <a href="/admin/settings" class="active">Settings</a>
</div>
<div class="card">
    <h2>AI Configuration</h2>
    <div class="form-row">
        <div class="form-group">
            <label>OpenAI API Key</label>
            <input type="password" id="openai_api_key" value="{{openai_api_key}}" placeholder="sk-...">
        </div>
        <div class="form-group">
            <label>OpenAI Base URL</label>
            <input type="text" id="openai_base_url" value="{{openai_base_url}}" placeholder="https://api.openai.com/v1">
        </div>
    </div>
    <div class="form-row">
        <div class="form-group">
            <label>Model Name</label>
            <input type="text" id="openai_model" value="{{openai_model}}" placeholder="gpt-4o-mini">
            <small>Recommended: gpt-4o-mini (cheap), gpt-4o (high quality)</small>
        </div>
        <div class="form-group">
            <label>Timeout (seconds)</label>
            <input type="number" id="ai_timeout" value="{{ai_timeout}}" placeholder="60" min="10" max="300">
            <small>API request timeout, default 60 seconds</small>
        </div>
    </div>
</div>
<div class="card">
    <h2>Auto-Delivery Configuration</h2>
    <div class="form-group">
        <label>Secret Code</label>
        <input type="text" id="claim_secret" value="{{claim_secret}}" placeholder="e.g., 8866">
        <small>Buyers enter this code at /claim to receive their activation code.</small>
    </div>
</div>
<div class="card">
    <h2>Admin Security</h2>
    <div class="form-group">
        <label>Admin Password</label>
        <input type="password" id="admin_password" value="{{admin_password}}" placeholder="Set admin password">
    </div>
</div>
<div class="btn-group">
    <button class="btn btn-primary" onclick="saveSettings()">Save Settings</button>
    <button class="btn btn-warning" id="testAIBtn" onclick="testAI(this)">Test AI Connection</button>
    <button class="btn btn-success" onclick="location.href='/'">Back to Home</button>
</div>
<div class="toast" id="toast"></div>
<script>
function showToast(msg,type){const t=document.getElementById('toast');t.textContent=msg;t.className='toast '+(type||'success');t.style.display='block';setTimeout(()=>t.style.display='none',3000)}
async function saveSettings(){
    const data={ai_provider:'openai',openai_api_key:document.getElementById('openai_api_key').value,openai_base_url:document.getElementById('openai_base_url').value,openai_model:document.getElementById('openai_model').value,ai_timeout:document.getElementById('ai_timeout').value,claim_secret:document.getElementById('claim_secret').value,admin_password:document.getElementById('admin_password').value};
    try{const res=await fetch('/api/admin/settings',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});const result=await res.json();showToast(result.message,result.success?'success':'error')}catch(e){showToast('Save failed: '+e.message,'error')}
}
async function testAI(btn){const orig=btn.textContent;btn.disabled=true;btn.textContent='Testing...';try{const res=await fetch('/api/admin/test-ai',{method:'POST'});const result=await res.json();if(result.success){alert('AI Connected!\\nModel: '+result.model+'\\nGenerated '+result.chars+' characters')}else{alert('AI Failed: '+result.message)}}catch(e){alert('Test failed: '+e.message)}finally{btn.disabled=false;btn.textContent=orig}}
</script></body></html>"""


def get_admin_login_html():
    return """<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>Admin Login</title>
<style>
body{font-family:system-ui;display:flex;justify-content:center;align-items:center;height:100vh;background:#f5f5f5}
.login-box{background:#fff;padding:30px;border-radius:12px;box-shadow:0 2px 10px rgba(0,0,0,.1);text-align:center;width:350px}
.login-box h2{margin-bottom:20px;color:#333}
.login-box input{width:100%;padding:10px;border:1px solid #ddd;border-radius:8px;font-size:14px;margin-bottom:15px;box-sizing:border-box}
.login-box button{width:100%;padding:10px;background:#6C63FF;color:#fff;border:none;border-radius:8px;font-size:14px;cursor:pointer}
.login-box button:hover{background:#5A52D5}
</style></head><body>
<div class="login-box">
    <h2>Admin Login</h2>
    <input type="password" id="pwd" placeholder="Enter admin password" onkeydown="if(event.key==='Enter')login()">
    <button onclick="login()">Login</button>
</div>
<script>
function login(){const pwd=document.getElementById('pwd').value;if(!pwd){alert('Please enter password');return}
document.cookie='admin_pwd='+pwd+';path=/;max-age=86400';location.reload()}
</script></body></html>"""


if __name__ == "__main__":
    print("=" * 50)
    print("  LocalBiz AI Toolkit v1.0")
    print("  URL: http://localhost:8000")
    print("  Admin: http://localhost:8000/admin/codes")
    print("=" * 50)
    uvicorn.run(app, host="0.0.0.0", port=8000)
