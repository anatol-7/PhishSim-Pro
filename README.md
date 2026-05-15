## Demonstration

### 1. Email Headers (as seen in “Show original”)
After sending a test email with PhishSim Pro, the raw headers reveal the display‑name spoofing:


- The **display name** shows `Corporate Security Team` — this is what most users glance at.  
- The **actual sender** (`your-sender@gmail.com`) is visible on inspection.  
- The **Return‑Path** (envelope) is different, showing how bounces can be hidden.

### 2. Live Dashboard (excerpt from `/dashboard`)
After a campaign targeting 10 users:

| Metric            | Count |
|-------------------|-------|
| Emails Sent       | 10    |
| Opens             | 8     |
| Clicks            | 4     |
| Credentials Entered | 2   |

*JSON report available at `/report`.*

### 3. Phishing Flow
1. **Email sent** → target sees “Corporate Security Team” in inbox.  
2. **Target clicks** the link → server logs the click, then redirects to a **fake login page**.  
3. **Target enters username/password** → server logs the event and redirects to a **training page** warning them about phishing.  
4. **Training page** educates: “You’ve been phished! Always check the sender’s actual email address.”

No real credentials are stored — the tool only logs the interaction for training purposes.

## How It Works
1. The tool reads `config.ini` for SMTP credentials, spoofed headers, and campaign settings.
2. For each target in `targets.csv`:
   - A random subject and body template are chosen.
   - The email body is personalised (name, link) and injected with a tracking pixel and click‑tracking URL.
   - The email is sent through the configured SMTP server with a spoofed `From:` display name and custom `Reply‑To`.
3. When the target opens the email, the tracking pixel fires a request to the Flask webapp (`/track`) and logs the IP/user‑agent.
4. When the target clicks the phishing link, they are first sent to `/click` (logged), then redirected to the fake login page.
5. If they enter credentials, the webapp logs the event and instantly redirects them to the training page – no credentials are ever stored permanently.
6. A live dashboard shows campaign statistics in real time.

## Why This Matters
Real phishing attacks use the exact same techniques demonstrated here:
- **Display name spoofing** – the victim sees “IT Support” instead of the actual sender address.
- **Domain spoofing** (with own SMTP) – the `From:` address can be completely forged if the attacker controls the mail server.
- **Tracking** – attackers know who opened the email and who clicked, allowing follow‑up attacks.
- **Credential harvesting** – fake login pages capture passwords, often with no immediate training.

By training employees with a controlled simulation, organisations can dramatically reduce their risk. This tool is built to make such training accessible and transparent.
