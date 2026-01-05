# web_ui.py - HTML templates (no external dependencies)
from data_manager import data_manager
from pill_tracker import pill_tracker
from time_utils import get_day_of_week

def setup_page():
    """Initial WiFi setup page - completely standalone"""
    return """<!DOCTYPE html>
<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Pill Box Setup</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:Arial,sans-serif;background:#667eea;padding:20px;min-height:100vh}
.box{max-width:500px;margin:50px auto;background:#fff;padding:30px;border-radius:12px;box-shadow:0 4px 20px rgba(0,0,0,0.2)}
h1{color:#667eea;margin-bottom:10px;font-size:28px;text-align:center}
.subtitle{text-align:center;color:#666;margin-bottom:30px;font-size:14px}
.form-group{margin-bottom:20px}
label{display:block;margin-bottom:8px;font-weight:600;color:#333;font-size:14px}
input{width:100%;padding:12px;border:2px solid #ddd;border-radius:6px;font-size:15px}
input:focus{outline:none;border-color:#667eea}
button{width:100%;padding:14px;background:#667eea;color:#fff;border:none;border-radius:6px;font-size:16px;font-weight:600;cursor:pointer;margin-top:10px}
button:hover{background:#5568d3}
button:disabled{background:#ccc;cursor:not-allowed}
.networks{max-height:300px;overflow-y:auto;margin:15px 0;border:1px solid #ddd;border-radius:6px;display:none}
.networks.show{display:block}
.net{padding:12px;margin:0;border-bottom:1px solid #ddd;cursor:pointer;transition:background 0.2s}
.net:last-child{border-bottom:none}
.net:hover{background:#f0f2f5}
.net.sel{background:#e7f3ff;border-left:4px solid #667eea}
.msg{padding:12px;margin:15px 0;border-radius:6px;display:none;font-size:14px}
.msg.show{display:block}
.success{background:#d4edda;color:#155724;border:1px solid #c3e6cb}
.error{background:#f8d7da;color:#721c24;border:1px solid #f5c6cb}
.loading{background:#fff3cd;color:#856404;border:1px solid #ffeaa7}
.empty{text-align:center;padding:40px;color:#999;font-size:14px}
#pwd-box{display:none;margin-top:20px;padding:20px;background:#f8f9fa;border-radius:8px}
</style></head><body>
<div class="box">
<h1>&#128138; Pill Box Setup</h1>
<div class="subtitle">Configure your medication tracker</div>

<div class="form-group">
<label for="name">Device Name</label>
<input type="text" id="name" placeholder="Enter device name" value="Pill Box" maxlength="30">
</div>

<button id="scanBtn">Scan WiFi Networks</button>

<div id="nets" class="networks"></div>

<div id="pwd-box">
<div class="form-group">
<label>Selected Network: <span id="selectedNet" style="color:#667eea;font-weight:700"></span></label>
<label for="pwd">WiFi Password</label>
<input type="password" id="pwd" placeholder="Enter password (leave empty for open networks)">
</div>
<button id="connectBtn">Connect to WiFi</button>
</div>

<div id="msg" class="msg"></div>
</div>

<script>
(function(){
    var sel='';
    var scanBtn=document.getElementById('scanBtn');
    var nets=document.getElementById('nets');
    var msg=document.getElementById('msg');
    var connectBtn=document.getElementById('connectBtn');
    
    function showMessage(text,type){
        msg.className='msg show '+type;
        msg.textContent=text;
    }
    
    function hideMessage(){
        msg.className='msg';
    }
    
    scanBtn.onclick=function(){
        console.log('Scan clicked');
        scanBtn.disabled=true;
        scanBtn.textContent='Scanning...';
        nets.innerHTML='<div class="empty">Scanning for WiFi networks...</div>';
        nets.className='networks show';
        hideMessage();
        
        var xhr=new XMLHttpRequest();
        xhr.timeout=15000;
        
        xhr.onload=function(){
            scanBtn.disabled=false;
            scanBtn.textContent='Scan WiFi Networks';
            console.log('Scan response:',xhr.status);
            
            if(xhr.status===200){
                try{
                    var data=JSON.parse(xhr.responseText);
                    console.log('Found',data.length,'networks');
                    
                    if(!data||data.length===0){
                        nets.innerHTML='<div class="empty">No networks found. Try scanning again.</div>';
                        return;
                    }
                    
                    var html='';
                    for(var i=0;i<data.length;i++){
                        var n=data[i];
                        var sig=n.rssi>-50?'Excellent':n.rssi>-60?'Good':n.rssi>-70?'Fair':'Weak';
                        var escapedSsid=n.ssid.replace(/'/g,"&#39;").replace(/"/g,"&quot;");
                        html+='<div class="net" data-ssid="'+escapedSsid+'">';
                        html+='<strong>'+n.ssid+'</strong><br>';
                        html+='<small style="color:#666">Signal: '+sig+' ('+n.rssi+' dBm)</small>';
                        html+='</div>';
                    }
                    nets.innerHTML=html;
                    
                    // Add click handlers
                    var netElems=nets.querySelectorAll('.net');
                    for(var j=0;j<netElems.length;j++){
                        netElems[j].onclick=function(){
                            selectNetwork(this.getAttribute('data-ssid'));
                        };
                    }
                }catch(e){
                    console.error('Parse error:',e);
                    nets.innerHTML='<div class="empty">Error: '+e.message+'</div>';
                    showMessage('Failed to parse scan results','error');
                }
            }else{
                nets.innerHTML='<div class="empty">Scan failed. Please try again.</div>';
                showMessage('Scan request failed (status '+xhr.status+')','error');
            }
        };
        
        xhr.onerror=function(){
            console.error('XHR error');
            scanBtn.disabled=false;
            scanBtn.textContent='Scan WiFi Networks';
            nets.innerHTML='<div class="empty">Network error. Check your connection.</div>';
            showMessage('Network error occurred','error');
        };
        
        xhr.ontimeout=function(){
            console.error('XHR timeout');
            scanBtn.disabled=false;
            scanBtn.textContent='Scan WiFi Networks';
            nets.innerHTML='<div class="empty">Request timed out. Try again.</div>';
            showMessage('Request timed out','error');
        };
        
        xhr.open('GET','/scan',true);
        xhr.send();
        console.log('Scan request sent');
    };
    
    function selectNetwork(ssid){
        console.log('Selected:',ssid);
        sel=ssid;
        
        var items=nets.querySelectorAll('.net');
        for(var i=0;i<items.length;i++){
            items[i].classList.remove('sel');
            if(items[i].getAttribute('data-ssid')===ssid){
                items[i].classList.add('sel');
            }
        }
        
        document.getElementById('selectedNet').textContent=ssid;
        document.getElementById('pwd-box').style.display='block';
        document.getElementById('pwd').value='';
        document.getElementById('pwd').focus();
        hideMessage();
    }
    
    connectBtn.onclick=function(){
        var name=document.getElementById('name').value.trim();
        var pwd=document.getElementById('pwd').value;
        
        if(!name){
            alert('Please enter a device name');
            return;
        }
        
        if(!sel){
            alert('Please select a WiFi network first');
            return;
        }
        
        showMessage('Connecting to '+sel+'... This may take up to 20 seconds.','loading');
        connectBtn.disabled=true;
        scanBtn.disabled=true;
        
        var url='/connect?ssid='+encodeURIComponent(sel)+'&pwd='+encodeURIComponent(pwd)+'&name='+encodeURIComponent(name);
        
        var xhr=new XMLHttpRequest();
        xhr.timeout=25000;
        
        xhr.onload=function(){
            connectBtn.disabled=false;
            scanBtn.disabled=false;
            
            if(xhr.status===200){
                try{
                    var data=JSON.parse(xhr.responseText);
                    if(data.success){
                        msg.className='msg success show';
                        msg.innerHTML='<strong>&#10004; Connected!</strong><br><br>'+
                            'Network: <strong>'+data.ssid+'</strong><br>'+
                            'IP Address: <strong>'+data.ip+'</strong><br><br>'+
                            'Redirecting in 3 seconds...';
                        setTimeout(function(){
                            window.location.href='/';
                        },3000);
                    }else{
                        showMessage('Connection failed. Please check the password and try again.','error');
                    }
                }catch(e){
                    showMessage('Error: Invalid response from device','error');
                }
            }else{
                showMessage('Connection request failed','error');
            }
        };
        
        xhr.onerror=function(){
            connectBtn.disabled=false;
            scanBtn.disabled=false;
            showMessage('Network error. Please try again.','error');
        };
        
        xhr.ontimeout=function(){
            connectBtn.disabled=false;
            scanBtn.disabled=false;
            showMessage('Connection timeout. Please try again.','error');
        };
        
        xhr.open('GET',url,true);
        xhr.send();
    };
    
    console.log('Setup page loaded');
})();
</script></body></html>"""

def status_page(device_name, wifi_ip, wifi_ssid):
    """Status page shown after successful WiFi connection"""
    return """<!DOCTYPE html>
<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Connection Success</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:Arial,sans-serif;background:#667eea;padding:20px;min-height:100vh;display:flex;align-items:center;justify-content:center}
.box{max-width:500px;background:#fff;padding:40px;border-radius:12px;box-shadow:0 4px 20px rgba(0,0,0,0.2);text-align:center}
.success-icon{font-size:64px;color:#28a745;margin-bottom:20px}
h1{color:#667eea;margin-bottom:20px;font-size:28px}
.info{background:#f8f9fa;padding:20px;border-radius:8px;margin:25px 0;text-align:left}
.info-row{margin:12px 0;font-size:15px}
.info-row strong{color:#333;display:inline-block;min-width:100px}
.info-row span{color:#667eea;font-weight:600}
button{width:100%;padding:14px;background:#667eea;color:#fff;border:none;border-radius:6px;font-size:16px;font-weight:600;cursor:pointer;margin-top:10px}
button:hover{background:#5568d3}
button.secondary{background:#6c757d;margin-top:5px}
button.secondary:hover{background:#5a6268}
</style></head><body>
<div class="box">
<div class="success-icon">&#10004;</div>
<h1>Connected Successfully!</h1>
<div class="info">
<div class="info-row"><strong>Device:</strong> <span>"""+device_name+"""</span></div>
<div class="info-row"><strong>Network:</strong> <span>"""+wifi_ssid+"""</span></div>
<div class="info-row"><strong>IP Address:</strong> <span>"""+wifi_ip+"""</span></div>
</div>
<p style="color:#666;font-size:14px;margin-bottom:20px">
You can now access your Pill Box from any device on the same network at:
</p>
<p style="font-size:18px;font-weight:700;color:#667eea;margin-bottom:20px">
http://"""+wifi_ip+"""
</p>
<button onclick="location.href='/'">Go to Dashboard</button>
<button class="secondary" onclick="if(confirm('Reset WiFi settings?'))location.href='/reset'">Reset WiFi</button>
</div>
</body></html>"""

def main_page():
    """Main application page"""
    device = data_manager.get_device_name()
    today = get_day_of_week()
    day_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    
    pills = pill_tracker.get_pills_with_status(today)
    pills_html = ''
    if pills:
        for p in pills:
            status = ' taken' if p['taken'] else ''
            btn = '' if p['taken'] else '<button onclick="take('+str(p['id'])+')">Mark Taken</button>'
            del_btn = '<button class="danger" onclick="delPill('+str(p['id'])+')" style="margin-left:5px">Delete</button>'
            pills_html += '<div class="pill'+status+'"><div class="pill-info"><strong>'+p['name']+'</strong><div class="dose">'+p['dosage']+'</div><div class="time">'+p['time']+'</div></div><div>'+btn+del_btn+'</div></div>'
    else:
        pills_html = '<div class="empty">No medications scheduled for today</div>'
    
    week = pill_tracker.get_week_overview()
    week_html = ''
    for w in week:
        active = ' active' if w['day']==today else ''
        week_html += '<div class="day'+active+'"><div class="day-name">'+day_names[w['day']][:3]+'</div><div class="day-count">'+str(w['taken'])+'/'+str(w['total'])+'</div></div>'
    
    emails_html = ''
    emails = data_manager.get_emails()
    if emails:
        for i, e in enumerate(emails):
            emails_html += '<div class="tag">'+e+'<button onclick="testEmail('+str(i)+')" style="background:#28a745;margin-right:5px" title="Send test email">&#9993;</button><button onclick="delEmail('+str(i)+')">x</button></div>'
    else:
        emails_html = '<div class="empty-small">No email addresses configured</div>'
    
    notifs = data_manager.get_notifications()
    
    return """<!DOCTYPE html>
<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>"""+device+"""</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:Arial,sans-serif;background:#f0f2f5;padding:15px;min-height:100vh}
.container{max-width:900px;margin:0 auto}
.card{background:#fff;padding:25px;margin-bottom:20px;border-radius:10px;box-shadow:0 2px 8px rgba(0,0,0,0.08)}
.header{background:linear-gradient(135deg,#667eea,#764ba2);color:#fff;padding:30px;border-radius:10px;margin-bottom:20px}
.header h1{font-size:26px;margin-bottom:8px}
.header p{font-size:15px;opacity:0.95}
h2{color:#333;margin-bottom:20px;font-size:20px;border-bottom:3px solid #667eea;padding-bottom:10px}
.pill{padding:15px;margin:12px 0;border:2px solid #e0e0e0;border-radius:8px;display:flex;justify-content:space-between;align-items:center;transition:all 0.2s}
.pill:hover{box-shadow:0 3px 10px rgba(0,0,0,0.1)}
.pill.taken{background:#d4edda;border-color:#28a745}
.pill>div{display:flex;gap:5px;align-items:center}
.pill-info strong{font-size:16px;color:#333;display:block;margin-bottom:4px}
.dose{color:#666;font-size:14px}
.time{color:#667eea;font-weight:600;font-size:14px}
button{padding:10px 20px;background:#667eea;color:#fff;border:none;border-radius:6px;cursor:pointer;font-weight:600;font-size:14px;transition:all 0.2s}
button:hover{background:#5568d3;transform:translateY(-1px)}
button:disabled{background:#ccc;cursor:not-allowed;transform:none}
button.secondary{background:#6c757d}
button.secondary:hover{background:#5a6268}
button.danger{background:#dc3545}
button.danger:hover{background:#c82333}
.week{display:grid;grid-template-columns:repeat(7,1fr);gap:10px}
.day{padding:15px 10px;background:#f8f9fa;border-radius:8px;text-align:center;border:2px solid #e0e0e0;transition:all 0.2s}
.day:hover{transform:translateY(-2px);box-shadow:0 3px 10px rgba(0,0,0,0.1)}
.day.active{background:#667eea;color:#fff;border-color:#667eea;font-weight:700}
.day-name{font-size:12px;font-weight:700;margin-bottom:8px;text-transform:uppercase}
.day-count{font-size:18px;font-weight:700}
input[type=text],input[type=email],input[type=time],input[type=password]{width:100%;padding:12px;margin:8px 0;border:2px solid #e0e0e0;border-radius:6px;font-size:14px}
input:focus{outline:none;border-color:#667eea;box-shadow:0 0 0 3px rgba(102,126,234,0.1)}
.form-row{display:flex;gap:10px;margin:10px 0}
.checkbox{display:flex;align-items:center;gap:8px;margin:10px 0;padding:10px;background:#f8f9fa;border-radius:6px}
.checkbox input{width:auto;margin:0}
.tag{display:inline-flex;align-items:center;gap:8px;padding:8px 15px;background:#e7f3ff;color:#1a73e8;border-radius:20px;margin:5px;font-size:14px}
.tag button{padding:0;width:22px;height:22px;min-width:22px;border-radius:50%;background:#dc3545;font-size:14px}
.toggle{display:flex;align-items:center;gap:12px;margin:12px 0;padding:12px;background:#f8f9fa;border-radius:8px}
.toggle input{width:auto;margin:0;cursor:pointer}
.toggle label{cursor:pointer;font-size:14px;font-weight:600}
.empty{text-align:center;padding:40px;color:#999;font-size:15px}
.empty-small{color:#999;font-size:14px;padding:10px 0}
.modal{display:none;position:fixed;top:0;left:0;width:100%;height:100%;background:rgba(0,0,0,0.6);z-index:1000;padding:20px;overflow-y:auto}
.modal-content{max-width:550px;margin:50px auto;background:#fff;padding:30px;border-radius:12px;box-shadow:0 10px 40px rgba(0,0,0,0.3)}
.modal h3{margin-bottom:25px;color:#667eea;font-size:22px}
.btn-group{display:flex;gap:10px;margin-top:20px}
.btn-group button{flex:1}
@media(max-width:600px){
.week{grid-template-columns:repeat(7,1fr);gap:5px}
.day{padding:10px 5px;font-size:12px}
.day-name{font-size:10px}
.day-count{font-size:14px}
}
</style></head><body>
<div class="container">
<div class="header">
<h1>"""+device+"""</h1>
<p>Today is """+day_names[today]+"""</p>
</div>

<div class="card">
<h2>Today's Medications</h2>
"""+pills_html+"""
<button onclick="showAdd()" style="margin-top:15px">+ Add Medication</button>
</div>

<div class="card">
<h2>Weekly Overview</h2>
<div class="week">"""+week_html+"""</div>
</div>

<div class="card">
<h2>Email Notifications</h2>
<div style="margin-bottom:20px">"""+emails_html+"""</div>
<div class="form-row">
<input type="email" id="email" placeholder="Enter email address" style="flex:1">
<button onclick="addEmail()">Add</button>
</div>
<h3 style="margin-top:25px;font-size:16px;color:#666">Notification Settings</h3>
<div class="toggle"><input type="checkbox" id="instant" """+('checked' if notifs['instant'] else '')+""" onchange="setNotif('instant',this.checked)"><label>Instant (when it's time to take pills)</label></div>
<div class="toggle"><input type="checkbox" id="daily" """+('checked' if notifs['daily'] else '')+""" onchange="setNotif('daily',this.checked)"><label>Daily Report (8 PM)</label></div>
<div class="toggle"><input type="checkbox" id="weekly" """+('checked' if notifs['weekly'] else '')+""" onchange="setNotif('weekly',this.checked)"><label>Weekly Report (Sunday 8 PM)</label></div>
<div class="toggle"><input type="checkbox" id="monthly" """+('checked' if notifs['monthly'] else '')+""" onchange="setNotif('monthly',this.checked)"><label>Monthly Report (1st of month)</label></div>
</div>

<div class="card">
<h2>Device Settings</h2>
<div class="toggle"><input type="checkbox" """+('checked' if data_manager.is_buzzer_enabled() else '')+""" onchange="setBuzzer(this.checked)"><label>Buzzer Alarm</label></div>
<button class="danger" onclick="if(confirm('Reset device? This will erase all settings and reboot.'))location.href='/reset'" style="margin-top:15px">Reset Device</button>
</div>
</div>

<div id="modal" class="modal">
<div class="modal-content">
<h3>Add Medication</h3>
<input type="text" id="pname" placeholder="Medication name (e.g., Aspirin)">
<input type="text" id="pdose" placeholder="Dosage (e.g., 100mg, 2 tablets)">
<input type="time" id="ptime">
<div style="margin:20px 0">
<strong style="display:block;margin-bottom:10px">Schedule (select days):</strong>
<div class="checkbox"><input type="checkbox" value="0"><label>Monday</label></div>
<div class="checkbox"><input type="checkbox" value="1"><label>Tuesday</label></div>
<div class="checkbox"><input type="checkbox" value="2"><label>Wednesday</label></div>
<div class="checkbox"><input type="checkbox" value="3"><label>Thursday</label></div>
<div class="checkbox"><input type="checkbox" value="4"><label>Friday</label></div>
<div class="checkbox"><input type="checkbox" value="5"><label>Saturday</label></div>
<div class="checkbox"><input type="checkbox" value="6"><label>Sunday</label></div>
</div>
<div class="btn-group">
<button onclick="savePill()">Save Medication</button>
<button class="secondary" onclick="closeModal()">Cancel</button>
</div>
</div>
</div>

<script>
function take(id){
var xhr=new XMLHttpRequest();
xhr.open('POST','/api/take/'+id,true);
xhr.onload=function(){location.reload();};
xhr.onerror=function(){alert('Failed to mark as taken. Please try again.');};
xhr.send();
}

function delPill(id){
if(!confirm('Delete this medication? This cannot be undone.'))return;
var xhr=new XMLHttpRequest();
xhr.open('DELETE','/api/pills/'+id,true);
xhr.onload=function(){location.reload();};
xhr.onerror=function(){alert('Failed to delete. Please try again.');};
xhr.send();
}

function showAdd(){
document.getElementById('modal').style.display='block';
}

function closeModal(){
document.getElementById('modal').style.display='none';
}

function savePill(){
var name=document.getElementById('pname').value.trim();
var dose=document.getElementById('pdose').value.trim();
var time=document.getElementById('ptime').value;
var checkboxes=document.querySelectorAll('.checkbox input:checked');
var days=[];
for(var i=0;i<checkboxes.length;i++){
days.push(parseInt(checkboxes[i].value));
}

if(!name||!dose||!time||days.length===0){
alert('Please fill in all fields and select at least one day');
return;
}

var xhr=new XMLHttpRequest();
xhr.open('POST','/api/pills',true);
xhr.onload=function(){location.reload();};
xhr.onerror=function(){alert('Failed to save. Please try again.');};
xhr.send(JSON.stringify({name:name,dosage:dose,time:time,days:days}));
}

function addEmail(){
var e=document.getElementById('email').value.trim();
if(!e||e.indexOf('@')===-1){
alert('Please enter a valid email address');
return;
}

var xhr=new XMLHttpRequest();
xhr.open('POST','/api/emails',true);
xhr.onload=function(){location.reload();};
xhr.onerror=function(){alert('Failed to add email. Please try again.');};
xhr.send(e);
}

function delEmail(i){
if(!confirm('Remove this email address?'))return;
var xhr=new XMLHttpRequest();
xhr.open('DELETE','/api/emails/'+i,true);
xhr.onload=function(){location.reload();};
xhr.onerror=function(){alert('Failed to delete. Please try again.');};
xhr.send();
}

function testEmail(i){
if(!confirm('Send a test email to this address?'))return;
var btn=event.target;
var origText=btn.innerHTML;
btn.disabled=true;
btn.innerHTML='...';

var xhr=new XMLHttpRequest();
xhr.open('GET','/api/test-email/'+i,true);
xhr.timeout=15000;
xhr.onload=function(){
btn.disabled=false;
btn.innerHTML=origText;
if(xhr.status===200){
try{
var data=JSON.parse(xhr.responseText);
if(data.success){
alert('Test email sent successfully! Check your inbox.');
}else{
alert('Failed to send test email. Check your email settings.');
}
}catch(e){
alert('Error processing response.');
}
}else{
alert('Failed to send test email.');
}
};
xhr.onerror=function(){
btn.disabled=false;
btn.innerHTML=origText;
alert('Network error. Please try again.');
};
xhr.ontimeout=function(){
btn.disabled=false;
btn.innerHTML=origText;
alert('Request timed out. Please try again.');
};
xhr.send();
}

function setBuzzer(on){
var xhr=new XMLHttpRequest();
xhr.open('POST','/api/buzzer',true);
xhr.send(on?'1':'0');
}

function setNotif(type,on){
var xhr=new XMLHttpRequest();
xhr.open('POST','/api/notif/'+type,true);
xhr.send(on?'1':'0');
}

window.onclick=function(e){
if(e.target.id==='modal'){
closeModal();
}
};
</script></body></html>"""