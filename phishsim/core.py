"""Core email construction and sending logic."""
import smtplib, ssl, configparser, datetime
from email.message import EmailMessage
from email.utils import formataddr
from email.mime.base import MIMEBase
from email import encoders
from pathlib import Path

def load_config(config_file='config.ini'):
    config = configparser.ConfigParser()
    config.read(config_file)
    return config

def build_message(config, recipient, subject, html_body, attachments=None):
    msg = EmailMessage()
    msg['Subject'] = subject
    msg['To'] = recipient
    msg['Date'] = datetime.datetime.now().strftime('%a, %d %b %Y %H:%M:%S +0000')
    msg['From'] = formataddr((config['email']['header_from_name'],
                               config['email']['header_from_addr']))
    msg['Reply-To'] = config['email']['reply_to']
    msg['X-Mailer'] = 'PhishSim Pro Advanced (Educational)'
    plain = f'Please visit the link to proceed: {config["email"]["phish_url"]}'
    msg.set_content(plain, subtype='plain')
    msg.add_alternative(html_body, subtype='html')
    if attachments:
        for att_path in attachments.split(','):
            att_path = att_path.strip()
            if att_path and Path(att_path).exists():
                with open(att_path, 'rb') as f:
                    data = f.read()
                mime = MIMEBase('application', 'octet-stream')
                mime.set_payload(data)
                encoders.encode_base64(mime)
                mime.add_header('Content-Disposition', f'attachment; filename="{Path(att_path).name}"')
                msg.attach(mime)
    return msg

def send_email(config, recipient, msg):
    smtp = config['smtp']
    context = ssl.create_default_context()
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE
    use_ssl = smtp.getboolean('use_ssl', False)
    use_starttls = smtp.getboolean('starttls', True)
    if use_ssl:
        server = smtplib.SMTP_SSL(smtp['host'], smtp.getint('port'), context=context)
    else:
        server = smtplib.SMTP(smtp['host'], smtp.getint('port'))
        if use_starttls:
            server.starttls(context=context)
    server.ehlo_or_helo_if_needed()
    username = smtp.get('username', '')
    password = smtp.get('password', '')
    if username and password:
        server.login(username, password)
    envelope_from = config['email']['envelope_from']
    server.sendmail(envelope_from, [recipient], msg.as_string())
    server.quit()
    return True

def send_single_test(config):
    from phishsim.utils import random_subject, random_body, inject_tracking
    recipient = config['email']['to']
    subject = random_subject(config)
    html = random_body(config, recipient)
    html = inject_tracking(config, html, recipient)
    msg = build_message(config, recipient, subject, html, config['email'].get('attachment_path'))
    send_email(config, recipient, msg)
    print(f"[+] Test email sent to {recipient}")
