"""Writes README.md from the image sizes in sizes.json. Run after build.mjs: python3 readme.py [repo folder]"""
import json, os, sys
from html import escape
here = os.path.dirname(os.path.abspath(__file__)); repo = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", ".."); S = json.load(open(os.path.join(here, "sizes.json")))
MAIL, LI = "mailto:md.sohail.8618@gmail.com", "https://www.linkedin.com/in/mohammed-sohail-000254201"
# (image, alt text, link, name other links jump to)
# GitHub adds "user-content-" to names. Menu links need it too: without it they do nothing on the profile page.
P = [
 ("hero-brand", "Mohammed Sohail"), ("hero-nav-0", "Work", "#user-content-selected-work"), ("hero-nav-1", "Architecture", "#user-content-system-architecture"), ("hero-nav-2", "Experience", "#user-content-work-experience"), ("hero-nav-3", "Skills", "#user-content-skill-set"),
 ("hero-text", "AI that answers, reasons and gets work done. I'm Mohammed Sohail, a Senior Artificial Intelligence Engineer in Dubai. I design and deliver voice agents, LLM applications and enterprise platforms."),
 ("hero-pad-l", ""), ("hero-linkedin", "Connect on LinkedIn", LI), ("hero-email", "Email me", MAIL), ("hero-pad-r", ""),
 ("hero-art", "The IST Health hospital dashboard, standing in a desert at dawn", "https://ist.irisstar.tech/"),
 ("stack", "Tools: OpenAI, Anthropic, Azure, Google Cloud, Twilio, Deepgram, ElevenLabs, FastAPI"),
 ("work-title", "Selected work. Live products I've worked on, shown as they are today. Hospital screens use a sample hospital.", None, "selected-work"),
 ("call-iq", "Call IQ, AI voice receptionist: a multi-tenant platform that answers calls, qualifies leads, books appointments and flags emergencies. Visit calliqlabs.com", "https://calliqlabs.com/"),
 ("ist", "IST Health, hospital management system: eleven departments working from one patient record in English and Arabic. Visit ist.irisstar.tech", "https://ist.irisstar.tech/"),
 ("klaros", "Klaros AI: an executive operating system connecting company knowledge, evidence and approvals. Visit meetklaros.com", "https://meetklaros.com/"),
 ("aviation", "Aviation Tele Triage: clinical triage for aviation, with governed queues, clinical handoff and incident handling. Visit aviationtriage.irisstar.tech", "https://aviationtriage.irisstar.tech/"),
 ("gco", "Global Conversation Operations: chat operations and moderation. Visit globalconversationoperations.com", "https://globalconversationoperations.com/"),
 ("halla", "Halla AI: an AI product initiative for the Middle East, in English and Arabic. Visit hallaai.com", "https://hallaai.com/"),
 ("medluxe", "MedLuxe Travels: medical travel, from exploring options to coordinated enquiries. Visit medluxetravel.com", "https://medluxetravel.com/"),
 ("more", "Also built: Clean Beauty Room, e-commerce for natural and organic beauty. Kith, engineering audit and migration planning. Brandora, AI brand assistant and sales MVP. AI Construction Monitoring, site capture, progress and reporting."),
 ("arch-title", "Architecture. How each system fits together, from the first input to the final action.", None, "system-architecture"),
 ("arch-call-iq", "Call IQ architecture: a caller reaches Twilio, Deepgram turns speech to text, OpenAI handles the dialogue and ElevenLabs replies by voice, streamed over WebSockets and orchestrated with Vapi. Python and FastAPI services store data in PostgreSQL and Redis, then structured extraction, CRM workflows and human handoff follow the call."),
 ("arch-hospital", "IST Health architecture: the patient journey and eleven departments all write to one unified patient record, with role-based access, audit trails, signed records, and English and Arabic."),
 ("arch-klaros", "Klaros AI architecture: company knowledge, external information and internal workflows feed a RAG pipeline and evidence extraction, which build a company graph for executive reasoning, approval and action."),
 ("arch-aviation", "Aviation Tele Triage architecture: signed-in users pass authentication to a secure API serving governance, queue management, clinical handoff and incident handling, on Google Cloud Run with runtime configuration and security verification."),
 ("arch-more", "Workflows for Global Conversation Operations, MedLuxe Travels, Halla AI, Clean Beauty Room, Kith, Brandora and AI Construction Monitoring. Full descriptions are in the text version below."),
 ("exp-title", "Experience. From infrastructure and production support to senior AI engineering.", None, "work-experience"),
 ("career", "Career timeline: COSS, January to July 2022. Rakuten India, August 2022 to July 2025. ISAN Data Systems, September 2025 to January 2026. Call IQ Labs, March to September 2026. Irisstar Technologies, October 2026 to present."),
 ("jobs", "Roles: Senior Artificial Intelligence Engineer at Irisstar Technologies. Artificial Intelligence Engineer at Call IQ Labs. Generative AI Applications Engineer at ISAN Data Systems. Associate Software Engineer at Rakuten India. IT Infrastructure and Automation Intern at COSS. Full details are in the text version below."),
 ("skills-title", "Technical skills. From model APIs and voice to cloud, data and security.", None, "skill-set"),
 ("skills", "Skills across AI and LLMs, agents, RAG, voice AI, backend, data, cloud and security. The full list is in the text version below."),
 ("edu-title", "Education and learning"),
 ("edu", "B.Tech, Computer Science and Engineering, Sharnbasva University, Kalaburagi, 2018 to 2022. Professional learning with AWS, Microsoft, Google, IBM and Cisco. Languages: English, Hindi, Urdu and Kannada."),
 ("contact", "Get in touch: email md.sohail.8618@gmail.com", MAIL),
]
PHONE = {"hero-linkedin": "62.2%", "hero-email": "37.55%"}  # leaves room for the two desktop spacers
pc = lambda w, full: f"{w / full * 100:.4f}".rstrip("0").rstrip(".") + "%"
html, prev = "", None
for name, alt, *rest in P:
    link, mark = (rest + [None, None])[:2]; s = S[name]; d = f'<img src="assets/{name}.webp" width="{pc(s["desk"][0], 846)}" align="top" alt="{escape(alt, quote=True)}">'
    ph = f'<source media="(max-width: 1150px)" srcset="assets/{name}-phone.webp" width="{PHONE.get(name) or pc(s["phone"][0], 340)}">' if "phone" in s else '<source media="(max-width: 1150px)" srcset="assets/blank.webp" width="0.1%">'
    i = f"<picture>{ph}{d}</picture>"; html += f'<a href="{link}">{i}</a>' if link else f'<a name="{mark}">{i}</a>' if mark else i
missing = set(S) - {p[0] for p in P}; assert not missing, missing
cv = open(os.path.join(repo, "scripts", "cv_text.md")).read().strip()
open(os.path.join(repo, "README.md"), "w").write(f"<p>{html}</p>\n\n<details>\n<summary>Read the full CV as text</summary>\n\n{cv}\n\n</details>\n"); print("README.md written,", len(P), "images")
