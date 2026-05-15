"""Randomisation helpers and template injection."""
import random

def random_subject(config):
    subjects = config['email'].get('subjects', '')
    if subjects:
        subject_list = [s.strip() for s in subjects.split(',') if s.strip()]
        if subject_list:
            return random.choice(subject_list)
    defaults = [
        "Urgent: Password expiry in 24 hours",
        "Security Alert: Unusual login detected",
        "Action Required: Your account will be suspended",
        "IT Support: Critical update required",
        "Payroll: Updated direct deposit form",
    ]
    return random.choice(defaults)

def random_body(config, name):
    templates = config['email'].get('body_templates', '')
    if templates:
        template_list = [s.strip() for s in templates.split('|') if s.strip()]
        if template_list:
            template = random.choice(template_list)
            return template.replace('{name}', name)
    defaults = [
        f"Dear {name},<br>Your password expires in <b>24 hours</b>. Please update it immediately.",
        f"Dear {name},<br>We detected a suspicious login from an unknown device. Verify your account now.",
        f"Dear {name},<br>Your account will be suspended unless you confirm your identity.",
        f"Dear {name},<br>A critical security update must be applied. Click the link below to proceed.",
    ]
    template = random.choice(defaults)
    return template

def inject_tracking(config, html, uid):
    phishing_url = config['email']['phish_url']
    tracking_base = config['email'].get('tracking_base_url', 'http://localhost:5000')
    click_tracker = f"{tracking_base}/click?url={phishing_url}&uid={uid}"
    html = html.replace(phishing_url, click_tracker)
    pixel = f'<img src="{tracking_base}/track?uid={uid}" width="1" height="1" style="display:none;">'
    html = html.replace('</body>', pixel + '</body>')
    return html
