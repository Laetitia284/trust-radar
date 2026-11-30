import os, re, sys, smtplib, ssl, time
from email.message import EmailMessage
import markdown

user = os.environ.get("GMAIL_USER", "").strip()
pw = os.environ.get("GMAIL_APP_PASSWORD", "").replace(" ", "").strip()
subs = [s.strip() for s in re.split(r"[,;\n]+", os.environ.get("SUBSCRIBERS", "")) if "@" in s]
site = os.environ["SITE_URL"]
files = [l.strip() for l in open(sys.argv[1]) if l.strip().endswith(".md")]

if not files:
    print("Keine neue Ausgabe."); sys.exit(0)
if not (user and pw and subs):
    print("Secrets GMAIL_USER, GMAIL_APP_PASSWORD oder SUBSCRIBERS fehlen – kein Versand."); sys.exit(0)

CSS = ("font-family:Georgia,serif;font-size:16px;line-height:1.55;color:#1b1d21;max-width:680px;margin:0 auto;padding:16px")

def render(path):
    raw = open(path, encoding="utf-8").read()
    m = re.match(r"^---\n(.*?)\n---\n", raw, re.S)
    title = "Trust-Tech- & AMLR-Radar"
    if m:
        t = re.search(r'title:\s*"?(.*?)"?\s*$', m.group(1), re.M)
        if t: title = t.group(1)
        raw = raw[m.end():]
    html = markdown.markdown(raw, extensions=["tables"])
    html = html.replace("<blockquote>", '<blockquote style="margin:0 0 16px;padding:6px 12px;border-left:3px solid #ddd;color:#7a7f87;font-size:14px;background:#f3f2ee">')
    html = html.replace("<table>", '<table style="border-collapse:collapse;font-family:Arial,sans-serif;font-size:13px">')
    html = re.sub(r"<t([hd])>", r'<t\1 style="border-bottom:1px solid #e4e2dc;padding:6px 8px;text-align:left;vertical-align:top">', html)
    slug = re.match(r"_posts/(\d{4})-(\d{2})-(\d{2})-", path)
    link = f"{site}ausgabe/{slug.group(1)}-{slug.group(2)}-{slug.group(3)}/" if slug else site
    body = (f'<div style="{CSS}"><p style="font-family:Arial,sans-serif;font-size:13px;color:#0b5c4f">'
            f'<b>Trust-Tech- &amp; AMLR-Radar</b> · <a href="{link}">Im Browser lesen</a></p>{html}'
            f'<hr style="border:0;border-top:1px solid #ddd;margin:24px 0"><p style="font-family:Arial,sans-serif;font-size:12px;color:#888">'
            f'KI-generierte Marktbeobachtung (Claude von Anthropic) auf Basis öffentlicher Quellen. Bitte vor jeder Verwendung die verlinkte Quelle prüfen. '
            f'Abmelden: einfach auf diese E-Mail mit „Abmelden“ antworten.</p></div>')
    return title, body, link

ctx = ssl.create_default_context()
with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=ctx) as s:
    s.login(user, pw)
    for f in files:
        title, body, link = render(f)
        for to in subs:
            msg = EmailMessage()
            msg["Subject"] = f"Trust-Tech- & AMLR-Radar: {title}"
            msg["From"] = f"Trust-Tech- & AMLR-Radar <{user}>"
            msg["To"] = to
            msg["Reply-To"] = user
            msg.set_content(f"{title}\n\nOnline lesen: {link}\n\nAbmelden: auf diese E-Mail mit „Abmelden“ antworten.")
            msg.add_alternative(body, subtype="html")
            s.send_message(msg)
            time.sleep(1)
        print(f"{f}: an {len(subs)} Abonnenten gesendet.")
