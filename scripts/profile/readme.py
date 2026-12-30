"""Writes README.md from the image sizes in sizes.json. Run after build.mjs: python3 readme.py [repo folder]"""
import json, os, sys
from html import escape
here = os.path.dirname(os.path.abspath(__file__)); repo = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", ".."); Z = json.load(open(os.path.join(here, "sizes.json"))); S, K = Z["rows"], Z["kinds"]  # sizes, and which pieces move
MAIL, LI = "mailto:md.sohail.8618@gmail.com", "https://www.linkedin.com/in/mohammed-sohail-000254201"
# (image, alt text, link, name other links jump to)
# GitHub adds "user-content-" to names. Menu links need it too: without it they do nothing on the profile page.
P = [
 ("hero-brand", "Mohammed Sohail"), ("hero-nav-0", "Work", "#user-content-selected-work"), ("hero-nav-1", "Architecture", "#user-content-system-architecture"), ("hero-nav-2", "Experience", "#user-content-work-experience"), ("hero-nav-3", "Skills", "#user-content-skill-set"),
 ("hero-text", "Senior Artificial Intelligence Engineer. I design and deliver LLM applications, AI agents, voice automation, RAG pipelines and enterprise platforms, from solution architecture and Python backends to cloud deployment and security checks."),
 ("hero-linkedin", "Connect on LinkedIn", LI), ("hero-email", "Email me", MAIL), ("hero-pad-r", ""),
 ("hero-art", "Seven live products passing by, each with its real screen: IST Health, Aviation Tele Triage, MedLuxe Travels, Global Conversation Operations, Klaros AI, Call IQ and Halla AI. A ribbon woven from their colours moves behind them.", None, None),
 ("facts", "Current role: Irisstar Technologies, Dubai, UAE. Live products: seven, all linked in the next section. Experience: five roles since 2022 in the UAE and India. Languages: English, Hindi, Urdu and Kannada."),
 ("strip", "Tools moving past: OpenAI, Anthropic, Python, FastAPI, Twilio, Deepgram, ElevenLabs, Azure, Google Cloud, AWS, PostgreSQL, Redis, Docker, Kubernetes, Terraform and React.js"),
 ("work-title", "Selected work. Seven live products, each shown in its own colours. IST Health uses a sample hospital.", None, "selected-work"),
 ("call-iq", "Call IQ, AI voice receptionist: a multi-tenant platform that answers inbound calls, qualifies leads, books appointments and flags emergencies, then writes the result to the CRM. A sample call plays: a water heater is leaking, the agent marks it as an emergency, books a visit for 4:30 PM and saves the record. Visit calliqlabs.com", "https://calliqlabs.com/"),
 ("ist", "IST Health, hospital management system: eleven departments work from one patient record, with audit trails, signed records, and English and Arabic. Visit ist.irisstar.tech", "https://ist.irisstar.tech/"),
 ("klaros", "Klaros AI, executive operating system: connects company knowledge, outside information and internal workflows, so that decisions rest on evidence and pass through an approval. Visit meetklaros.com", "https://meetklaros.com/"),
 ("aviation", "Aviation Tele Triage: clinical triage for aviation on Google Cloud Run. Visit aviationtriage.irisstar.tech", "https://aviationtriage.irisstar.tech/"),
 ("gco", "Global Conversation Operations: chat operations and moderation. Visit globalconversationoperations.com", "https://globalconversationoperations.com/"),
 ("halla", "Halla AI: an AI product initiative for the Middle East. Visit hallaai.com", "https://hallaai.com/"),
 ("medluxe", "MedLuxe Travels: a medical travel platform. Visit medluxetravel.com", "https://medluxetravel.com/"),
 ("arch-title", "Architecture. How each system fits together, from the first input to the final action.", None, "system-architecture"),
 ("arch-call-iq", "Call IQ architecture: a caller reaches Twilio, Deepgram turns speech to text, OpenAI handles the dialogue and ElevenLabs replies by voice, streamed over WebSockets and orchestrated with Vapi. Python and FastAPI services store data in PostgreSQL and Redis, then structured extraction, CRM workflows and human handoff follow the call."),
 ("arch-hospital", "IST Health architecture: the patient journey and eleven departments all write to one unified patient record, with role-based access, audit trails, signed records, and English and Arabic."),
 ("arch-klaros", "Klaros AI architecture: company knowledge, external information and internal workflows feed a RAG pipeline and evidence extraction, which build a company graph for executive reasoning, approval and action."),
 ("arch-aviation", "Aviation Tele Triage architecture: signed-in users pass authentication to a secure API serving governance, queue management, clinical handoff and incident handling, on Google Cloud Run with runtime configuration and security verification."),
 ("arch-more", "Workflows for Global Conversation Operations, MedLuxe Travels, Halla AI, Clean Beauty Room, Kith, Brandora and AI Construction Monitoring. Full descriptions are in the text version below."),
 ("exp-title", "Experience", None, "work-experience"),
 ("jobs", "Senior Artificial Intelligence Engineer at Irisstar Technologies, October 2026 to present. Artificial Intelligence Engineer at Call IQ Labs, March to September 2026. Generative AI Applications Engineer at ISAN Data Systems, September 2025 to January 2026. Associate Software Engineer at Rakuten India, August 2022 to July 2025. IT Infrastructure and Automation Intern at COSS, January to July 2022. Full details are in the text version below."),
 ("skills-title", "Technical skills", None, "skill-set"),
 ("tools", "Tools: OpenAI, Anthropic, Azure, Google Cloud, AWS, Twilio, Deepgram, ElevenLabs, Python, FastAPI, Flask, Java, JavaScript, Node.js, React.js, PostgreSQL, MySQL, MongoDB, Redis, Docker, Kubernetes, Terraform, Linux, Git, GitHub, GitHub Actions and Jenkins"),
 ("skills", "Skills in LLM applications, agents, RAG, voice AI, backend, data, cloud and security. The full list is in the text version below."),
 ("edu-title", "Education and learning"),
 ("edu", "B.Tech, Computer Science and Engineering, Sharnbasva University, Kalaburagi, 2018 to 2022. Professional learning with AWS, Microsoft, Google, IBM and Cisco. Languages: English, Hindi, Urdu and Kannada."),
 ("contact-text", "Get in touch. For AI engineering roles and projects, write to me by email or on LinkedIn."), ("contact-email", "Email md.sohail.8618@gmail.com", MAIL), ("contact-linkedin", "LinkedIn", LI), ("contact-pad", ""), ("contact-art", ""),
]
PHONE = {"hero-linkedin": "62.2%", "hero-email": "37.55%"}  # leaves room for the desktop spacer
pc = lambda w, full: f"{w / full * 100:.4f}".rstrip("0").rstrip(".") + "%"
html, prev = "", None
for name, alt, *rest in P:
    link, mark = (rest + [None, None])[:2]; s = S[name]; x = K[name]; d = f'<img src="assets/{name}.{x["desk"]}" width="{pc(s["desk"][0], 846)}" align="top" alt="{escape(alt, quote=True)}">'
    ph = f'<source media="(max-width: 1150px)" srcset="assets/{name}-phone.{x["phone"]}" width="{PHONE.get(name) or pc(s["phone"][0], 340)}">' if "phone" in s else '<source media="(max-width: 1150px)" srcset="assets/blank.webp" width="0.1%">'
    i = f"<picture>{ph}{d}</picture>"; html += f'<a href="{link}">{i}</a>' if link else f'<a name="{mark}">{i}</a>' if mark else i
missing = set(S) - {p[0] for p in P}; assert not missing, missing
cv = open(os.path.join(repo, "scripts", "cv_text.md")).read().strip()
open(os.path.join(repo, "README.md"), "w").write(f"<p>{html}</p>\n\n<details>\n<summary>Read the full CV as text</summary>\n\n{cv}\n\n</details>\n"); print("README.md written,", len(P), "images")
