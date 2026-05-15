"""Campaign management."""
import csv, time, random, datetime, logging
from pathlib import Path
from phishsim.core import build_message, send_email
from phishsim.utils import random_subject, random_body, inject_tracking

def load_targets(csv_file):
    recipients = []
    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            recipients.append({
                'email': row['email'].strip(),
                'name': row.get('name', '').strip()
            })
    return recipients

def log_send(log_file, recipient, subject, status):
    exists = Path(log_file).exists()
    with open(log_file, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        if not exists:
            writer.writerow(['timestamp', 'recipient', 'subject', 'status'])
        writer.writerow([datetime.datetime.now().isoformat(), recipient, subject, status])

def run_campaign(config):
    print("[*] Starting phishing campaign...")
    camp = config['campaign']
    targets_file = camp.get('targets_file', 'targets.csv')
    min_delay = camp.getint('min_delay', 10)
    max_delay = camp.getint('max_delay', 30)
    send_log = camp.get('send_log', 'campaign.log')
    targets = load_targets(targets_file)
    total = len(targets)
    print(f"[+] Loaded {total} targets from {targets_file}")
    attachment = config['email'].get('attachment_path', '')
    for idx, target in enumerate(targets, 1):
        recipient = target['email']
        name = target.get('name', recipient.split('@')[0])
        subject = random_subject(config)
        html = random_body(config, name)
        html = inject_tracking(config, html, recipient)
        msg = build_message(config, recipient, subject, html, attachment)
        try:
            send_email(config, recipient, msg)
            log_send(send_log, recipient, subject, 'sent')
            print(f"[{idx}/{total}] Sent to {recipient}")
        except Exception as e:
            log_send(send_log, recipient, subject, f'failed: {e}')
            print(f"[{idx}/{total}] Failed: {recipient} - {e}")
        if idx < total:
            delay = random.randint(min_delay, max_delay)
            print(f"    Sleeping {delay}s...")
            time.sleep(delay)
    print("[+] Campaign finished.")
