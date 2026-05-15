"""Flask web app for landing page, tracking, and dashboard."""
import csv, datetime, configparser
from pathlib import Path
from urllib.parse import urlparse
from flask import Flask, request, render_template, redirect, jsonify

app = Flask(__name__, template_folder='templates')
config = None

def allowed_redirect(url):
    if not url: return False
    allowed = config['webapp'].get('allowed_redirect_domains', 'localhost').split(',')
    allowed = [d.strip() for d in allowed]
    hostname = urlparse(url).hostname
    return hostname in allowed

def log_event(event_type, uid, extra=None):
    event_file = config['campaign'].get('event_log', 'events.log')
    now = datetime.datetime.now().isoformat()
    ip = request.remote_addr
    ua = request.headers.get('User-Agent', '')
    with open(event_file, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        if not Path(event_file).exists() or Path(event_file).stat().st_size == 0:
            writer.writerow(['timestamp', 'uid', 'event_type', 'ip', 'user_agent', 'extra'])
        writer.writerow([now, uid, event_type, ip, ua, extra or ''])

@app.route('/track')
def track():
    uid = request.args.get('uid', 'unknown')
    log_event('open', uid)
    pixel = b'\x47\x49\x46\x38\x39\x61\x01\x00\x01\x00\x80\x01\x00\x00\x00\x00\xff\xff\xff\x21\xf9\x04\x01\x0a\x00\x01\x00\x2c\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02\x4c\x01\x00\x3b'
    return pixel, 200, {'Content-Type': 'image/gif'}

@app.route('/click')
def click():
    uid = request.args.get('uid', 'unknown')
    target_url = request.args.get('url', '')
    if target_url and allowed_redirect(target_url):
        log_event('click', uid, target_url)
        return redirect(target_url)
    log_event('click', uid, 'invalid_url')
    return "Invalid redirect", 400

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = request.form.get('username', '')
        pw = request.form.get('password', '')
        uid = request.form.get('uid', 'post_no_uid')
        log_event('credential', uid, f'user={user}')
        return redirect(config['webapp'].get('training_redirect', '/training'))
    # GET – show login page
    template_file = config['webapp'].get('login_template')
    if template_file and Path(template_file).exists():
        with open(template_file, 'r', encoding='utf-8') as f:
            return f.read()
    return '''
        <html><body style="font-family: Arial; margin:50px;">
        <h2>Password Reset Portal</h2>
        <form method="post">
            <input type="hidden" name="uid" value="''' + request.args.get('uid', '') + '''">
            Username: <input type="text" name="username"><br><br>
            Password: <input type="password" name="password"><br><br>
            <input type="submit" value="Reset Password">
        </form>
        </body></html>
    '''

@app.route('/training')
def training():
    return render_template('training.html')

@app.route('/dashboard')
def dashboard():
    event_file = config['campaign'].get('event_log', 'events.log')
    send_log = config['campaign'].get('send_log', 'campaign.log')
    stats = {'sent': 0, 'opens': 0, 'clicks': 0, 'credentials': 0}
    try:
        with open(send_log, 'r') as f:
            stats['sent'] = sum(1 for line in f) - 1
    except: pass
    try:
        with open(event_file, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row['event_type'] == 'open': stats['opens'] += 1
                elif row['event_type'] == 'click': stats['clicks'] += 1
                elif row['event_type'] == 'credential': stats['credentials'] += 1
    except: pass
    return render_template('dashboard.html', stats=stats)

@app.route('/report')
def report():
    events = []
    event_file = config['campaign'].get('event_log', 'events.log')
    try:
        with open(event_file, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                events.append(row)
    except: pass
    return jsonify(events)

def start_webapp(conf):
    global config
    config = conf
    host = config['webapp'].get('host', '0.0.0.0')
    port = config['webapp'].getint('port', 5000)
    debug = config['webapp'].getboolean('debug', False)
    print(f"[*] Web server starting on {host}:{port}")
    app.run(host=host, port=port, debug=debug)
