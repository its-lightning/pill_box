# html_templates.py - All HTML templates
import pills
import storage

def get_ap_status_page(device_name, wifi_ip, wifi_ssid):
    """Status page shown on AP after WiFi connection is established"""
    return """<!DOCTYPE html>
<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>"""+device_name+""" - Setup Complete</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Arial,sans-serif;background:linear-gradient(135deg,#667eea 0%,#764ba2 100%);min-height:100vh;display:flex;align-items:center;justify-content:center;padding:20px}
.container{max-width:600px;width:100%;background:white;padding:40px;border-radius:16px;box-shadow:0 20px 60px rgba(0,0,0,0.3);text-align:center}
.success-icon{width:80px;height:80px;margin:0 auto 20px;background:#28a745;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:48px;color:white}
h1{color:#28a745;font-size:28px;margin-bottom:10px}
.device-name{color:#667eea;font-size:22px;margin-bottom:30px;font-weight:600}
.info-box{background:#f8f9fa;border-radius:12px;padding:25px;margin:25px 0;text-align:left}
.info-item{display:flex;justify-content:space-between;align-items:center;padding:12px 0;border-bottom:1px solid #e0e0e0}
.info-item:last-child{border-bottom:none}
.label{font-weight:600;color:#666;font-size:14px}
.value{color:#333;font-family:monospace;font-size:15px;background:#fff;padding:4px 8px;border-radius:4px}
.ip-box{margin:30px 0;padding:20px;background:linear-gradient(135deg,#667eea,#764ba2);border-radius:12px}
.ip-box p{color:white;font-size:14px;margin-bottom:10px;opacity:0.9}
.ip-link{display:block;color:#fff;background:rgba(255,255,255,0.2);padding:15px;border-radius:8px;text-decoration:none;font-size:18px;font-weight:600;border:2px solid rgba(255,255,255,0.3);transition:all 0.3s}
.ip-link:hover{background:rgba(255,255,255,0.3);transform:translateY(-2px)}
.note{color:#666;font-size:13px;line-height:1.6;margin-top:20px;padding:15px;background:#fff3cd;border-radius:8px;border-left:4px solid #ffc107}
</style></head><body><div class="container">
<div class="success-icon">✓</div>
<h1>Setup Complete!</h1>
<div class="device-name">"""+device_name+"""</div>
<div class="info-box">
<div class="info-item"><span class="label">Status</span><span class="value" style="color:#28a745">Connected</span></div>
<div class="info-item"><span class="label">WiFi Network</span><span class="value">"""+wifi_ssid+"""</span></div>
<div class="info-item"><span class="label">Device IP Address</span><span class="value">"""+wifi_ip+"""</span></div>
</div>
<div class="ip-box">
<p>Access your pill tracker at:</p>
<a href="http://"""+wifi_ip+"""" class="ip-link">http://"""+wifi_ip+"""</a>
</div>
<div class="note">
<strong>Note:</strong> Make sure you're connected to the same WiFi network ("""+wifi_ssid+""") to access the pill tracker.
</div>
</div></body></html>"""

def get_network_setup_page():
    """Initial setup page for configuring device and WiFi"""
    return """<!DOCTYPE html>
<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Pill Box Setup</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Arial,sans-serif;background:linear-gradient(135deg,#667eea 0%,#764ba2 100%);min-height:100vh;padding:20px}
.container{max-width:700px;margin:30px auto;background:white;border-radius:16px;box-shadow:0 20px 60px rgba(0,0,0,0.3);overflow:hidden}
.header{background:linear-gradient(135deg,#667eea,#764ba2);color:white;padding:40px;text-align:center}
.header h1{font-size:32px;margin-bottom:10px}
.header p{font-size:16px;opacity:0.95}
.content{padding:40px}
.step{background:#f8f9fa;padding:25px;border-radius:12px;margin-bottom:25px;border-left:4px solid #667eea}
.step-number{display:inline-block;width:32px;height:32px;background:#667eea;color:white;border-radius:50%;text-align:center;line-height:32px;font-weight:700;margin-right:12px}
.step h2{color:#333;font-size:20px;margin-bottom:15px;display:flex;align-items:center}
.form-group{margin:20px 0}
.form-group label{display:block;margin-bottom:8px;font-weight:600;color:#333;font-size:15px}
.form-group input{width:100%;padding:14px;border:2px solid #e0e0e0;border-radius:8px;font-size:15px;transition:all 0.3s}
.form-group input:focus{outline:none;border-color:#667eea;box-shadow:0 0 0 3px rgba(102,126,234,0.1)}
.form-hint{font-size:13px;color:#666;margin-top:6px}
button{width:100%;padding:16px;font-size:16px;border:none;border-radius:8px;cursor:pointer;font-weight:600;transition:all 0.3s}
.btn-primary{background:#667eea;color:white}
.btn-primary:hover{background:#5568d3;transform:translateY(-2px);box-shadow:0 6px 20px rgba(102,126,234,0.4)}
.btn-primary:disabled{background:#ccc;cursor:not-allowed;transform:none}
.btn-secondary{background:#6c757d;color:white;margin-top:10px}
.network-list{margin-top:20px;max-height:350px;overflow-y:auto}
.network-item{padding:16px;margin:10px 0;border:2px solid #e0e0e0;border-radius:10px;cursor:pointer;transition:all 0.3s;background:white;display:flex;justify-content:space-between;align-items:center}
.network-item:hover{border-color:#667eea;background:#f8f9fa;transform:translateX(4px)}
.network-item.selected{border-color:#667eea;background:#e7f3ff;box-shadow:0 4px 12px rgba(102,126,234,0.2)}
.network-info{flex:1}
.network-name{font-size:16px;font-weight:600;color:#333;margin-bottom:4px}
.network-signal{font-size:13px;color:#666}
.network-icon{font-size:24px;margin-left:15px}
.status-box{margin-top:25px;padding:16px;border-radius:10px;display:none}
.status-box.show{display:block}
.success{background:#d4edda;color:#155724;border:2px solid #c3e6cb}
.error{background:#f8d7da;color:#721c24;border:2px solid #f5c6cb}
.loading{background:#fff3cd;color:#856404;border:2px solid #ffeaa7}
.hidden{display:none}
.loading-spinner{display:inline-block;width:16px;height:16px;border:3px solid rgba(255,255,255,0.3);border-top-color:white;border-radius:50%;animation:spin 0.8s linear infinite}
@keyframes spin{to{transform:rotate(360deg)}}
.empty-state{text-align:center;padding:40px;color:#999}
</style></head><body><div class="container">
<div class="header">
<h1>🏥 Pill Box Setup</h1>
<p>Configure your smart medication tracker</p>
</div>

<div class="content">
<div class="step">
<h2><span class="step-number">1</span> Name Your Device</h2>
<div class="form-group">
<label for="deviceName">Device Name</label>
<input type="text" id="deviceName" placeholder="e.g., Mom's Pillbox, John's Meds" value="Pill Box" maxlength="30">
<div class="form-hint">This name will appear in notifications and reminders</div>
</div>
</div>

<div class="step">
<h2><span class="step-number">2</span> Select WiFi Network</h2>
<button class="btn-primary" id="scanBtn" onclick="scanNetworks()">
<span id="scanBtnText">Scan for Networks</span>
</button>
<div id="networks" class="network-list"></div>
</div>

<div class="step hidden" id="step3">
<h2><span class="step-number">3</span> Enter WiFi Password</h2>
<div class="form-group">
<label>Selected Network</label>
<div style="padding:12px;background:#e7f3ff;border-radius:8px;color:#667eea;font-weight:600;margin-bottom:15px" id="selectedNetwork"></div>
<label for="wifiPassword">WiFi Password</label>
<input type="password" id="wifiPassword" placeholder="Enter password (leave empty for open networks)">
<div class="form-hint">Password is case-sensitive</div>
</div>
<button class="btn-primary" id="connectBtn" onclick="connectWifi()">
<span id="connectBtnText">Complete Setup</span>
</button>
</div>

<div id="status" class="status-box"></div>
</div>
</div>

<script>
var selectedSSID='';

function scanNetworks(){
var btn=document.getElementById('scanBtn');
var btnText=document.getElementById('scanBtnText');
var nets=document.getElementById('networks');

btn.disabled=true;
btnText.innerHTML='<span class="loading-spinner"></span> Scanning...';
nets.innerHTML='<div class="empty-state">Scanning for networks...</div>';

fetch('/scan')
.then(function(r){return r.json()})
.then(function(data){
btn.disabled=false;
btnText.textContent='Scan for Networks';

if(!data || data.length===0){
nets.innerHTML='<div class="empty-state">No networks found. Please try again.</div>';
return;
}

var html='';
for(var i=0;i<data.length;i++){
var n=data[i];
var signalIcon='📶';
if(n.rssi>-50)signalIcon='📶';
else if(n.rssi>-70)signalIcon='📡';
else signalIcon='📉';

html+='<div class="network-item" onclick="selectNetwork(\''+n.ssid.replace(/'/g,"\\'")+'\')">'+
'<div class="network-info">'+
'<div class="network-name">'+n.ssid+'</div>'+
'<div class="network-signal">Signal: '+n.rssi+' dBm</div>'+
'</div>'+
'<div class="network-icon">'+signalIcon+'</div>'+
'</div>';
}
nets.innerHTML=html;
})
.catch(function(err){
btn.disabled=false;
btnText.textContent='Scan for Networks';
nets.innerHTML='<div class="empty-state" style="color:#dc3545">Scan failed. Please try again.</div>';
console.error('Scan error:',err);
});
}

function selectNetwork(ssid){
selectedSSID=ssid;

var items=document.querySelectorAll('.network-item');
for(var i=0;i<items.length;i++){
items[i].classList.remove('selected');
}

var target=event.target;
while(target && !target.classList.contains('network-item')){
target=target.parentElement;
}
if(target){
target.classList.add('selected');
}

document.getElementById('selectedNetwork').textContent=ssid;
document.getElementById('step3').classList.remove('hidden');
document.getElementById('wifiPassword').focus();

// Scroll to step 3
document.getElementById('step3').scrollIntoView({behavior:'smooth',block:'nearest'});
}

function connectWifi(){
var name=document.getElementById('deviceName').value.trim();
var pwd=document.getElementById('wifiPassword').value;
var btn=document.getElementById('connectBtn');
var btnText=document.getElementById('connectBtnText');
var status=document.getElementById('status');

if(!name){
alert('Please enter a device name');
return;
}

if(!selectedSSID){
alert('Please select a WiFi network');
return;
}

btn.disabled=true;
btnText.innerHTML='<span class="loading-spinner"></span> Connecting...';
status.className='status-box loading show';
status.textContent='Connecting to '+selectedSSID+'... This may take up to 20 seconds.';

var url='/connect?ssid='+encodeURIComponent(selectedSSID)+'&pwd='+encodeURIComponent(pwd)+'&name='+encodeURIComponent(name);

fetch(url)
.then(function(r){return r.json()})
.then(function(data){
if(data.success){
status.className='status-box success show';
status.innerHTML='<strong>✓ Success!</strong><br><br>'+
'Connected to: <strong>'+data.ssid+'</strong><br>'+
'Device IP: <strong>'+data.ip+'</strong><br><br>'+
'<div style="padding:15px;background:rgba(255,255,255,0.5);border-radius:8px;margin-top:10px">'+
'Access your pill tracker at:<br>'+
'<a href="http://'+data.ip+'" style="color:#155724;font-weight:700;font-size:18px">http://'+data.ip+'</a>'+
'</div><br>'+
'Redirecting in 3 seconds...';

setTimeout(function(){
window.location.href='/';
},3000);
}else{
status.className='status-box error show';
status.innerHTML='<strong>✗ Connection Failed</strong><br><br>'+
(data.error || 'Could not connect to the network.')+
'<br><br>Please check the password and try again.';
btn.disabled=false;
btnText.textContent='Complete Setup';
}
})
.catch(function(err){
status.className='status-box error show';
status.innerHTML='<strong>✗ Connection Error</strong><br><br>'+
'An error occurred while connecting. Please try again.';
btn.disabled=false;
btnText.textContent='Complete Setup';
console.error('Connect error:',err);
});
}

// Auto-scan on page load
window.onload=function(){
setTimeout(scanNetworks,500);
};
</script></body></html>"""

def get_wifi_setup_html():
    """WiFi reconfiguration page"""
    return """<!DOCTYPE html>
<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>WiFi Setup</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Arial,sans-serif;background:#f0f2f5;padding:20px}
.container{max-width:700px;margin:30px auto;background:white;padding:40px;border-radius:12px;box-shadow:0 4px 20px rgba(0,0,0,0.1)}
h1{color:#667eea;margin-bottom:30px;font-size:28px}
.btn-group{display:flex;gap:12px;margin-bottom:25px;flex-wrap:wrap}
button{padding:14px 24px;font-size:15px;border:none;border-radius:8px;cursor:pointer;font-weight:600;transition:all 0.3s}
.btn-primary{background:#667eea;color:white}
.btn-primary:hover{background:#5568d3}
.btn-primary:disabled{background:#ccc;cursor:not-allowed}
.btn-secondary{background:#6c757d;color:white}
.btn-secondary:hover{background:#5a6268}
.btn-success{background:#28a745;color:white}
.btn-success:hover{background:#218838}
.network-list{margin-top:25px;max-height:400px;overflow-y:auto}
.network-item{padding:18px;margin:12px 0;border:2px solid #e0e0e0;border-radius:10px;cursor:pointer;transition:all 0.3s;background:white;display:flex;justify-content:space-between;align-items:center}
.network-item:hover{border-color:#667eea;background:#f8f9fa}
.network-item.selected{border-color:#667eea;background:#e7f3ff;box-shadow:0 4px 12px rgba(102,126,234,0.2)}
.network-info{flex:1}
.network-name{font-size:17px;font-weight:600;color:#333;margin-bottom:4px}
.network-signal{font-size:13px;color:#666}
.connect-form{display:none;margin-top:25px;padding:30px;border:2px solid #667eea;border-radius:12px;background:#f8f9fa}
.connect-form.show{display:block}
.connect-form h3{color:#667eea;margin-bottom:20px;font-size:20px}
.connect-form input{width:100%;padding:14px;border:2px solid #e0e0e0;border-radius:8px;font-size:15px;margin:12px 0}
.connect-form input:focus{outline:none;border-color:#667eea}
.status-box{margin-top:25px;padding:18px;border-radius:10px;display:none}
.status-box.show{display:block}
.success{background:#d4edda;color:#155724;border:2px solid #c3e6cb}
.error{background:#f8d7da;color:#721c24;border:2px solid #f5c6cb}
.loading{background:#fff3cd;color:#856404;border:2px solid #ffeaa7}
.empty-state{text-align:center;padding:40px;color:#999}
</style></head><body><div class="container">
<h1>WiFi Network Setup</h1>
<div class="btn-group">
<button class="btn-secondary" onclick="location.href='/'">◄ Back</button>
<button class="btn-primary" id="scanBtn" onclick="scan()">Scan Networks</button>
</div>
<div id="networks" class="network-list"></div>
<div id="form" class="connect-form">
<h3>Connect to: <span id="selected"></span></h3>
<input type="password" id="pwd" placeholder="WiFi Password (leave empty for open networks)">
<div class="btn-group">
<button class="btn-success" onclick="connect()">Connect</button>
<button class="btn-secondary" onclick="closeForm()">Cancel</button>
</div>
</div>
<div id="status" class="status-box"></div>
</div>
<script>
var selectedSSID='';

function scan(){
var btn=document.getElementById('scanBtn');
var nets=document.getElementById('networks');

btn.disabled=true;
btn.textContent='Scanning...';
nets.innerHTML='<div class="empty-state">Scanning for networks...</div>';

fetch('/scan')
.then(function(r){return r.json()})
.then(function(data){
btn.disabled=false;
btn.textContent='Scan Networks';

if(!data || data.length===0){
nets.innerHTML='<div class="empty-state">No networks found</div>';
return;
}

var html='';
for(var i=0;i<data.length;i++){
var n=data[i];
html+='<div class="network-item" onclick="select(\''+n.ssid.replace(/'/g,"\\'")+'\')">' +
'<div class="network-info">'+
'<div class="network-name">'+n.ssid+'</div>'+
'<div class="network-signal">Signal: '+n.rssi+' dBm</div>'+
'</div></div>';
}
nets.innerHTML=html;
})
.catch(function(err){
btn.disabled=false;
btn.textContent='Scan Networks';
nets.innerHTML='<div class="empty-state" style="color:#dc3545">Scan failed</div>';
console.error(err);
});
}

function select(ssid){
selectedSSID=ssid;

var items=document.querySelectorAll('.network-item');
for(var i=0;i<items.length;i++){
items[i].classList.remove('selected');
}

var target=event.target;
while(target && !target.classList.contains('network-item')){
target=target.parentElement;
}
if(target){
target.classList.add('selected');
}

document.getElementById('selected').textContent=ssid;
document.getElementById('form').classList.add('show');
document.getElementById('pwd').value='';
document.getElementById('pwd').focus();
}

function closeForm(){
document.getElementById('form').classList.remove('show');
selectedSSID='';
var items=document.querySelectorAll('.network-item');
for(var i=0;i<items.length;i++){
items[i].classList.remove('selected');
}
}

function connect(){
var pwd=document.getElementById('pwd').value;
var status=document.getElementById('status');

if(!selectedSSID){
alert('Please select a network');
return;
}

status.className='status-box loading show';
status.textContent='Connecting to '+selectedSSID+'...';

fetch('/connect?ssid='+encodeURIComponent(selectedSSID)+'&pwd='+encodeURIComponent(pwd))
.then(function(r){return r.json()})
.then(function(data){
if(data.success){
status.className='status-box success show';
status.innerHTML='<strong>Connected!</strong><br>IP: '+data.ip+'<br>Redirecting...';
setTimeout(function(){location.href='/';},2000);
}else{
status.className='status-box error show';
status.textContent='Connection failed. Please check the password and try again.';
}
})
.catch(function(err){
status.className='status-box error show';
status.textContent='Connection error. Please try again.';
console.error(err);
});
}
</script></body></html>"""

def get_main_page_html():
    """Main application page"""
    day = pills.get_day_of_week()
    days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    device_name = storage.get_device_name()
    buzzer_enabled = storage.is_buzzer_enabled()
    
    pills_today = pills.get_pill_status_for_day(day)
    pills_html = ''
    if len(pills_today) == 0:
        pills_html = '<div class="no-pills">📋 No medications scheduled for today</div>'
    else:
        for pill in pills_today:
            taken_class = 'taken' if pill['taken'] else ''
            btn_class = 'btn-taken' if pill['taken'] else 'btn-take'
            btn_text = '✓ Taken' if pill['taken'] else 'Mark as Taken'
            btn_action = '' if pill['taken'] else 'onclick="markTaken('+str(pill['id'])+')"'
            pills_html += '<div class="pill-item '+taken_class+'"><div class="pill-info"><h3>'+pill['name']+'</h3><p>'+pill['dosage']+' <span class="pill-time">⏰ '+pill['time']+'</span></p></div><button class="'+btn_class+'" '+btn_action+'>'+btn_text+'</button></div>'
    
    week_overview = pills.get_week_overview()
    week_html = ''
    for w in week_overview:
        active_class = 'active' if w['day'] == day else ''
        day_name = days[w['day']][:3]
        status = str(w['taken'])+'/'+str(w['total'])
        week_html += '<div class="day-cell '+active_class+'"><div class="day-name">'+day_name+'</div><div class="day-status">'+status+'</div></div>'
    
    return """<!DOCTYPE html>
<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>"""+device_name+"""</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Arial,sans-serif;background:#f0f2f5;padding:20px}
.container{max-width:1200px;margin:0 auto}
.header{background:linear-gradient(135deg,#667eea 0%,#764ba2 100%);color:white;padding:35px;border-radius:16px;margin-bottom:25px;box-shadow:0 4px 20px rgba(0,0,0,0.15)}
.header h1{font-size:34px;margin-bottom:8px}
.header p{font-size:17px;opacity:0.95}
.card{background:white;padding:30px;border-radius:16px;margin-bottom:22px;box-shadow:0 2px 12px rgba(0,0,0,0.08)}
.card h2{color:#333;margin-bottom:22px;font-size:22px;border-bottom:3px solid #667eea;padding-bottom:12px;display:flex;align-items:center;gap:10px}
.today-pills{display:grid;gap:16px}
.pill-item{padding:20px;border:2px solid #e0e0e0;border-radius:12px;display:flex;justify-content:space-between;align-items:center;transition:all 0.3s}
.pill-item:hover{box-shadow:0 4px 12px rgba(0,0,0,0.1);transform:translateY(-2px)}
.pill-item.taken{background:#d4edda;border-color:#28a745}
.pill-info h3{font-size:19px;color:#333;margin-bottom:6px}
.pill-info p{font-size:15px;color:#666}
.pill-time{font-weight:600;color:#667eea}
button{padding:12px 24px;border:none;border-radius:8px;cursor:pointer;font-weight:600;font-size:15px;transition:all 0.3s}
button:hover{transform:translateY(-2px);box-shadow:0 4px 12px rgba(0,0,0,0.15)}
.btn-take{background:#28a745;color:white}
.btn-take:hover{background:#218838}
.btn-taken{background:#6c757d;color:white;cursor:not-allowed}
.btn-taken:hover{transform:none;box-shadow:none}
.btn-primary{background:#667eea;color:white}
.btn-primary:hover{background:#5568d3}
.btn-danger{background:#dc3545;color:white}
.btn-danger:hover{background:#c82333}
.btn-secondary{background:#6c757d;color:white}
.btn-secondary:hover{background:#5a6268}
.btn-warning{background:#ffc107;color:#000}
.btn-warning:hover{background:#e0a800}
.week-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(110px,1fr));gap:12px;margin-top:22px}
.day-cell{padding:18px;border-radius:10px;text-align:center;background:#f8f9fa;border:2px solid #e0e0e0;transition:all 0.3s}
.day-cell:hover{transform:translateY(-2px);box-shadow:0 4px 12px rgba(0,0,0,0.1)}
.day-cell.active{background:#667eea;color:white;border-color:#667eea;box-shadow:0 4px 16px rgba(102,126,234,0.3)}
.day-cell .day-name{font-size:13px;font-weight:700;margin-bottom:8px;text-transform:uppercase;letter-spacing:0.5px}
.day-cell .day-status{font-size:20px;font-weight:600}
.email-list{display:flex;flex-wrap:wrap;gap:12px;margin-top:18px}
.email-tag{background:#e7f3ff;color:#1a73e8;padding:10px 18px;border-radius:24px;font-size:15px;display:flex;align-items:center;gap:10px;border:2px solid transparent;transition:all 0.3s}
.email-tag:hover{border-color:#1a73e8}
.email-tag button{padding:0;background:none;color:#dc3545;font-size:20px;width:22px;height:22px;border-radius:50%;transition:all 0.3s}
.email-tag button:hover{background:#dc3545;color:white;transform:rotate(90deg)}
.modal{display:none;position:fixed;top:0;left:0;width:100%;height:100%;background:rgba(0,0,0,0.6);z-index:1000;overflow-y:auto;padding:20px}
.modal-content{background:white;max-width:550px;margin:50px auto;padding:35px;border-radius:16px;box-shadow:0 20px 60px rgba(0,0,0,0.3)}
.modal-content h3{margin-bottom:25px;color:#667eea;font-size:24px}
.form-group{margin-bottom:20px}
.form-group label{display:block;margin-bottom:8px;font-weight:600;color:#333;font-size:15px}
.form-group input{width:100%;padding:12px;border:2px solid #e0e0e0;border-radius:8px;font-size:15px;transition:all 0.3s}
.form-group input:focus{outline:none;border-color:#667eea;box-shadow:0 0 0 3px rgba(102,126,234,0.1)}
.checkbox-group{display:flex;gap:12px;flex-wrap:wrap}
.checkbox-label{display:flex;align-items:center;gap:8px;padding:10px 16px;background:#f8f9fa;border-radius:8px;cursor:pointer;border:2px solid transparent;transition:all 0.3s;font-size:14px;font-weight:600}
.checkbox-label:hover{background:#e7f3ff;border-color:#667eea}
.checkbox-label input{width:auto;margin:0}
.checkbox-label input:checked{accent-color:#667eea}
.btn-group{display:flex;gap:12px;margin-top:25px}
.no-pills{text-align:center;padding:50px 20px;color:#999;font-size:17px}
.pill-list{display:grid;gap:14px;margin-top:20px;max-height:400px;overflow-y:auto}
.pill-list-item{padding:18px;border:2px solid #e0e0e0;border-radius:10px;display:flex;justify-content:space-between;align-items:center;transition:all 0.3s}
.pill-list-item:hover{border-color:#667eea;box-shadow:0 4px 12px rgba(0,0,0,0.1)}
.pill-list-info h4{font-size:17px;color:#333;margin-bottom:6px}
.pill-list-info p{font-size:14px;color:#666}
.toggle-container{display:flex;align-items:center;gap:15px;margin-bottom:20px;padding:15px;background:#f8f9fa;border-radius:10px}
.toggle-container label{font-weight:600;color:#333;font-size:16px}
.toggle-switch{position:relative;display:inline-block;width:54px;height:28px}
.toggle-switch input{opacity:0;width:0;height:0}
.slider{position:absolute;cursor:pointer;top:0;left:0;right:0;bottom:0;background-color:#ccc;transition:.3s;border-radius:28px}
.slider:before{position:absolute;content:"";height:22px;width:22px;left:3px;bottom:3px;background-color:white;transition:.3s;border-radius:50%;box-shadow:0 2px 4px rgba(0,0,0,0.2)}
input:checked+.slider{background-color:#28a745}
input:checked+.slider:before{transform:translateX(26px)}
</style></head><body><div class="container">
<div class="header"><h1>🏥 """+device_name+"""</h1><p>📅 Today: <strong>"""+days[day]+"""</strong></p></div>
<div class="card"><h2>💊 Today's Medications</h2><div class="today-pills">"""+pills_html+"""</div></div>
<div class="card"><h2>📊 Weekly Overview</h2><div class="week-grid">"""+week_html+"""</div></div>
<div class="card"><h2>⚙️ Settings</h2>
<div class="toggle-container">
<label>Buzzer Alarm</label>
<label class="toggle-switch">
<input type="checkbox" id="buzzerToggle" """+("checked" if buzzer_enabled else "")+""" onchange="toggleBuzzer()">
<span class="slider"></span>
</label>
</div>
<div class="btn-group">
<button class="btn-primary" onclick="showAddPill()">➕ Add Medication</button>
<button class="btn-secondary" onclick="showAllPills()">📋 View All</button>
<button class="btn-warning" onclick="if(confirm('Reset device? This will erase WiFi settings and reboot.'))location.href='/reset-device'">🔄 Reset Device</button>
</div></div>
<div class="card"><h2>📧 Email Notifications</h2>
<p style="color:#666;margin-bottom:18px">Get notified for missed medications</p>
<div class="email-list" id="emailList"></div>
<button class="btn-primary" onclick="showAddEmail()" style="margin-top:18px">➕ Add Email</button>
</div></div>

<div id="addPillModal" class="modal"><div class="modal-content"><h3>Add Medication</h3>
<div class="form-group"><label>Medication Name</label><input type="text" id="pillName" placeholder="e.g., Aspirin, Vitamin D"></div>
<div class="form-group"><label>Dosage</label><input type="text" id="pillDosage" placeholder="e.g., 100mg, 1 tablet"></div>
<div class="form-group"><label>Time</label><input type="time" id="pillTime"></div>
<div class="form-group"><label>Days of Week</label><div class="checkbox-group">
<label class="checkbox-label"><input type="checkbox" value="0">Mon</label>
<label class="checkbox-label"><input type="checkbox" value="1">Tue</label>
<label class="checkbox-label"><input type="checkbox" value="2">Wed</label>
<label class="checkbox-label"><input type="checkbox" value="3">Thu</label>
<label class="checkbox-label"><input type="checkbox" value="4">Fri</label>
<label class="checkbox-label"><input type="checkbox" value="5">Sat</label>
<label class="checkbox-label"><input type="checkbox" value="6">Sun</label>
</div></div>
<div class="btn-group">
<button class="btn-primary" onclick="savePill()">Save Medication</button>
<button class="btn-secondary" onclick="closeModal('addPillModal')">Cancel</button>
</div></div></div>

<div id="addEmailModal" class="modal"><div class="modal-content"><h3>Add Email Address</h3>
<div class="form-group"><label>Email Address</label><input type="email" id="emailInput" placeholder="example@email.com"></div>
<div class="btn-group">
<button class="btn-primary" onclick="saveEmail()">Add Email</button>
<button class="btn-secondary" onclick="closeModal('addEmailModal')">Cancel</button>
</div></div></div>

<div id="allPillsModal" class="modal"><div class="modal-content"><h3>All Medications</h3>
<div id="pillsList" class="pill-list"></div>
<div class="btn-group"><button class="btn-secondary" onclick="closeModal('allPillsModal')">Close</button></div>
</div></div>

<script>
function loadEmails(){
fetch('/api/emails')
.then(function(r){return r.json()})
.then(function(data){
var html='';
if(data.length===0){
html='<p style="color:#999">No email addresses configured</p>';
}else{
for(var i=0;i<data.length;i++){
html+='<div class="email-tag">📧 '+data[i]+'<button onclick="removeEmail('+i+')" title="Remove">&times;</button></div>';
}
}
document.getElementById('emailList').innerHTML=html;
});
}

function showAddPill(){
document.getElementById('addPillModal').style.display='block';
}

function showAddEmail(){
document.getElementById('addEmailModal').style.display='block';
}

function showAllPills(){
fetch('/api/pills')
.then(function(r){return r.json()})
.then(function(data){
var html='';
if(data.length===0){
html='<p style="color:#999;text-align:center;padding:30px">No medications configured</p>';
}else{
var days=['Mon','Tue','Wed','Thu','Fri','Sat','Sun'];
for(var i=0;i<data.length;i++){
var p=data[i];
var daysStr=[];
for(var j=0;j<p.days.length;j++){
daysStr.push(days[p.days[j]]);
}
html+='<div class="pill-list-item">'+
'<div class="pill-list-info">'+
'<h4>'+p.name+'</h4>'+
'<p>'+p.dosage+' at '+p.time+' • '+daysStr.join(', ')+'</p>'+
'</div>'+
'<button class="btn-danger" onclick="deletePill('+p.id+')">Delete</button>'+
'</div>';
}
}
document.getElementById('pillsList').innerHTML=html;
document.getElementById('allPillsModal').style.display='block';
});
}

function closeModal(id){
document.getElementById(id).style.display='none';
}

function savePill(){
var name=document.getElementById('pillName').value.trim();
var dosage=document.getElementById('pillDosage').value.trim();
var time=document.getElementById('pillTime').value;
var days=[];
var cbs=document.querySelectorAll('.checkbox-group input:checked');
for(var i=0;i<cbs.length;i++){
days.push(parseInt(cbs[i].value));
}

if(!name||!dosage||!time||days.length===0){
alert('Please fill in all fields and select at least one day');
return;
}

fetch('/api/pills',{
method:'POST',
body:JSON.stringify({name:name,dosage:dosage,time:time,days:days})
})
.then(function(){
closeModal('addPillModal');
document.getElementById('pillName').value='';
document.getElementById('pillDosage').value='';
document.getElementById('pillTime').value='';
var allCbs=document.querySelectorAll('.checkbox-group input');
for(var i=0;i<allCbs.length;i++){
allCbs[i].checked=false;
}
location.reload();
});
}

function saveEmail(){
var email=document.getElementById('emailInput').value.trim();
if(!email||email.indexOf('@')===-1){
alert('Please enter a valid email address');
return;
}

fetch('/api/emails',{method:'POST',body:email})
.then(function(){
closeModal('addEmailModal');
document.getElementById('emailInput').value='';
loadEmails();
});
}

function markTaken(id){
fetch('/api/take/'+id,{method:'POST'})
.then(function(){
location.reload();
});
}

function deletePill(id){
if(!confirm('Delete this medication?'))return;
fetch('/api/pills/'+id,{method:'DELETE'})
.then(function(){
showAllPills();
setTimeout(function(){location.reload();},500);
});
}

function removeEmail(index){
if(!confirm('Remove this email address?'))return;
fetch('/api/emails/'+index,{method:'DELETE'})
.then(function(){
loadEmails();
});
}

function toggleBuzzer(){
var enabled=document.getElementById('buzzerToggle').checked;
fetch('/api/device/buzzer',{method:'POST',body:enabled?'1':'0'})
.then(function(){
console.log('Buzzer toggled:',enabled);
});
}

// Load emails on page load
loadEmails();

// Close modal when clicking outside
window.onclick=function(e){
if(e.target.classList.contains('modal')){
e.target.style.display='none';
}
};
</script></body></html>"""