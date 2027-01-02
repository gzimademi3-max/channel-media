import re
home=open("public/index.html",encoding="utf-8").read()
_d=1
icon=re.search(r'<link rel="icon"[^>]+>',home).group(0)
KOPF='''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>%s</title>
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="description" content="%s">
<meta name="theme-color" content="#FFC93C">
'''+icon.replace('%','%%')+'''
<link rel="stylesheet" href="/style.css">
</head>
<body>
<header>
  <a class="logo" href="/" aria-label="Quickadoo, home"><span>Quickad</span><svg viewBox="0 0 200 100" aria-hidden="true"><g fill="#fff" stroke="#1B1B2F" stroke-width="18"><circle cx="50" cy="50" r="41"/><circle cx="150" cy="50" r="41"/></g><g class="pup"><circle cx="50" cy="50" r="17"/><circle cx="150" cy="50" r="17"/></g></svg></a>
</header>
<main class="view text">
'''
FUSS='''
</main>
<footer><a href="/studio/">Pick A Sim</a><a href="/studio/privacy">Privacy Policy</a><a href="/studio/terms">Terms of Service</a><a href="https://www.youtube.com/t/terms" rel="noopener">YouTube Terms of Service</a><a href="/">Quickadoo games</a></footer>
</body>
</html>
'''
A=lambda u,t:f'<a href="{u}" rel="noopener">{t}</a>'
YT=A("https://www.youtube.com/t/terms","YouTube Terms of Service"); GP=A("https://policies.google.com/privacy","Google Privacy Policy"); GS=A("https://security.google.com/settings/security/permissions","Google security settings")
MAIL='<a href="mailto:hello@quickadoo.com">hello@quickadoo.com</a>'
S={}
S["index"]=("Pick A Sim – publishing tool","Pick A Sim is the private publishing tool behind the Quickadoo YouTube channels.",f'''  <h1>Pick A Sim</h1>
  <p>Pick A Sim is the private publishing tool of Quickadoo. It uploads and schedules our own short puzzle and simulation videos to our own YouTube channels.</p>
  <h2>What it does</h2>
  <p>The tool is a set of our own scripts. It runs as automated jobs on GitHub and as a script in the operator’s own Google account. For each video it uploads the file to YouTube and sets the title, description, tags and publishing time. It also reads basic statistics of our own channels, such as views and likes, so we can see which videos people enjoy.</p>
  <h2>Who can use it</h2>
  <p>Only the operator, who owns the channels. The tool is not offered to the public and nobody else can sign up.</p>
  <h2>Why it asks for access to YouTube</h2>
  <p>The operator connects each channel once through Google. Permission to upload is needed to publish our videos. Permission to read is needed to check that the right channel is connected and to read its statistics. The tool does not access the data of any other YouTube user.</p>
  <h2>YouTube API Services</h2>
  <p>This tool uses YouTube API Services. By connecting a YouTube channel, the channel owner agrees to be bound by the {YT}. Data is handled as described in our <a href="/studio/privacy">Privacy Policy</a> and in the {GP}. Access can be revoked at any time in the {GS}.</p>
  <h2>Contact</h2>
  <p>Pick A Sim and Quickadoo are run by Gzim A., Switzerland.<br>Email: {MAIL}</p>''')
S["privacy"]=("Privacy Policy – Pick A Sim","How the Pick A Sim publishing tool handles data from YouTube API Services.",f'''  <h1>Privacy Policy</h1>
  <p>For the Pick A Sim publishing tool. Last updated: January 2, 2027.</p>
  <p>Looking for the privacy page of the games? It is <a href="/#privacy">here</a>.</p>
  <h2>Who we are</h2>
  <p>The Pick A Sim publishing tool is operated by Gzim A., Switzerland. Contact: {MAIL}</p>
  <h2>What the tool is</h2>
  <p>It is a private set of scripts that runs as automated jobs on GitHub (GitHub, Inc.) and as a script in the operator’s own Google account (Google Apps Script). Its only user is the operator, who uses it to upload and schedule videos to the operator’s own YouTube channels. It is not available to the public.</p>
  <h2>YouTube API Services</h2>
  <p>The tool uses YouTube API Services. By using it, the channel owner is also bound by the {YT}. How Google handles data is described in the {GP}.</p>
  <h2>What data we access and why</h2>
  <p>When a YouTube channel is connected, the tool receives from Google the ID and public details of that channel, and OAuth access and refresh tokens. It uses them only to upload videos, to set their title, description, tags, visibility and publishing time, and to read the statistics of the connected channels. We do not access data of any other YouTube users.</p>
  <h2>Storage and sharing</h2>
  <p>OAuth tokens are stored as encrypted secrets at GitHub and in the private script properties of the operator’s own Google Apps Script project. GitHub and Google host and run the tool for us. Until January 11, 2027, an earlier version of the tool also keeps tokens in a private database on our own server. That server is then shut down.</p>
  <p>Statistics of our own videos are stored in our own project files on GitHub. Figures that anyone can see on YouTube, such as views and likes, are publicly accessible there. Statistics from YouTube Analytics, such as watch time, audience retention and traffic sources, are only stored encrypted or in a private project. None of these statistics contain data about individual viewers.</p>
  <p>Finished videos wait in the operator’s Google Drive or on GitHub until they are uploaded, and are then removed from there. Data is not sold and not used for advertising.</p>
  <h2>Retention and deletion</h2>
  <p>Data is kept only while a channel is connected. When a channel is disconnected, its tokens are deleted within 30 days. Access can be revoked at any time in the {GS}.</p>
  <h2>This website</h2>
  <p>These pages set no cookies and do not count visitors themselves. The website is delivered by Cloudflare, Inc. (USA), which processes your IP address to send you the page and to keep the service secure. We also use Cloudflare Web Analytics, which shows us page views, countries and device types. According to Cloudflare, it does this without cookies. See Cloudflare’s {A("https://www.cloudflare.com/privacypolicy/","privacy policy")}.</p>
  <h2>Contact</h2>
  <p>Questions about this policy: {MAIL}</p>''')
S["terms"]=("Terms of Service – Pick A Sim","Terms of Service of the Pick A Sim publishing tool.",f'''  <h1>Terms of Service</h1>
  <p>For the Pick A Sim publishing tool. Last updated: January 2, 2027.</p>
  <h2>Scope</h2>
  <p>These terms apply to the Pick A Sim publishing tool and to the pages that describe it. Both are operated by Gzim A., Switzerland.</p>
  <h2>Private tool</h2>
  <p>The tool is for the operator’s own use only, to publish the operator’s own videos to the operator’s own YouTube channels. Registration is closed to the public.</p>
  <h2>YouTube</h2>
  <p>Use of the tool with YouTube is subject to the {YT} and the {GP}.</p>
  <h2>Content</h2>
  <p>All videos published through the tool are made by the operator. Their visuals and music are produced with the operator’s own code.</p>
  <h2>No warranty</h2>
  <p>These pages are provided “as is”, without warranty of any kind.</p>
  <h2>Contact</h2>
  <p>Email: {MAIL}</p>''')
for k,(t,d,b) in S.items(): open(f"public/studio/{k}.html","w",encoding="utf-8").write(KOPF%(t,d)+b+FUSS)
