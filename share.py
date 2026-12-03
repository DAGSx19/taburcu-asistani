"""Plain-text plan, questions for the doctor, a printable chart and read-aloud HTML.

Everything here is built only from what the summary says (and what the user
entered). Nothing is sent anywhere: the chart is a file the user downloads, the
QR code is drawn locally, and read-aloud uses the browser's own speech engine.
"""
import html
import json

from i18n import t

DIET_WORDS = ("diyet", "tuz", "şeker", "sıvı", "su tüket", "su iç", "alkol", "sigara", "beslen",
              "yağlı", "kilo", "egzersiz", "yürüyüş", "greyfurt", "kahve", "çay")

GENERAL_TIPS = [
    "Try to eat your meals at about the same times each day. It also makes medicines taken "
    "\"with food\" or \"on an empty stomach\" easier to remember.",
    "If your doctor gave you a limit for salt, sugar or fluids, follow that limit. This app cannot know your limits.",
    "Ask your doctor or pharmacist before you start any herbal product, vitamin or supplement, "
    "because some of them affect medicines.",
    "Do not stop or change a medicine because of how you eat; ask your doctor first.",
    "Move a little every day only as much as your doctor allows.",
]


def diet_lines(other_lines):
    """Lines from the summary that mention diet or daily-life advice (shown as written)."""
    from parser import tr_lower
    return [line for line in other_lines if any(w in tr_lower(line) for w in DIET_WORDS)]


def doctor_questions(meds, result, unreadable, labels, irregular):
    """Questions to ask, one per unclear point. labels(med) -> unclear field labels."""
    qs = []
    for med in meds:
        if med.source == "manual":
            continue
        name = med.name or t("the medicine in this line")
        fields = list(med.unclear_fields)
        if "name" in fields:
            qs.append(t(f"What is the name of the medicine in this line: \"{med.raw_line}\"?"))
        if "dose" in fields:
            qs.append(t(f"How much {name} should I take each time?"))
        if "frequency" in fields:
            qs.append(t(f"How many times a day should I take {name}?"))
        if irregular(med):
            qs.append(t(f"{name} is every {med.interval_hours} hours. At which clock times should I take it?"))
        elif any(lb == "no time written in the text" for lb in labels(med)):
            qs.append(t(f"At what time(s) of day should I take {name}?"))
        if "duration" in fields:
            qs.append(t(f"For how many days should I take {name}, and when should I stop?"))
        if "food" in fields:
            qs.append(t(f"Should I take {name} before, with or after food?"))
    if result.control_date is None:
        qs.append(t("What is the exact date of my follow-up visit?") if result.control_text
                  else t("When is my follow-up visit, and with which clinic?"))
    for u in unreadable:
        qs.append(t(f"What does this line in my summary mean: \"{u.line}\"?"))
    return qs


def plan_text(rows, follow_up, disclaimer):
    """Short text for QR / read-aloud. rows: dicts with name, dose, times, food, how_long."""
    out = [t("Discharge plan")]
    for r in rows:
        bits = [r["name"]]
        if r["dose"]:
            bits.append(r["dose"])
        line = " ".join(bits) + ": " + (", ".join(r["times"]) if r["times"] else t("time not written"))
        if r["food"]:
            line += f"; {r['food']}"
        if r["how_long"]:
            line += f"; {r['how_long']}"
        out.append(line)
    if follow_up:
        out.append(t(f"Follow-up: {follow_up}"))
    out.append(t(disclaimer))
    return "\n".join(out)


def printable_html(rows, questions, follow_up, title, disclaimer, slot_names):
    """A one-page chart to print: medicine x part of day, plus questions for the doctor."""
    e = html.escape
    head = "".join(f"<th>{e(s)}</th>" for s in slot_names)
    body = ""
    for r in rows:
        cells = "".join(f"<td>{e(', '.join(r['by_slot'][i])) or ''}</td>" for i in range(len(slot_names)))
        body += (f"<tr><th>{e(r['name'])}<small>{e(r['dose'] or '')}</small></th>{cells}"
                 f"<td>{e(r['food'] or '')}</td><td>{e(r['how_long'] or '')}</td>"
                 f"<td class='box'></td></tr>")
    qs = "".join(f"<li>{e(q)}</li>" for q in questions) or f"<li>{e(t('No open questions found.'))}</li>"
    title, disclaimer = t(title), t(disclaimer)
    L = {k: e(t(k)) for k in ["Print", "Medicine", "With food", "How long", "Taken ✓", "Follow-up visit:",
                              "Not clear in the text", "Questions for my doctor"]}
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>{e(title)}</title>
<style>
body{{font-family:Arial,Helvetica,sans-serif;color:#14213D;margin:24px;font-size:15px}}
h1{{font-size:24px;margin:0 0 4px}} .warn{{border-left:5px solid #B7791F;background:#FFF5DB;padding:8px 12px;font-weight:bold}}
table{{border-collapse:collapse;width:100%;margin:14px 0}} th,td{{border:1px solid #9AA5B1;padding:8px;text-align:left;vertical-align:top}}
thead th{{background:#EEF2F6}} tbody th small{{display:block;font-weight:normal;color:#4A5568}}
td.box{{width:70px}} button{{font-size:16px;padding:8px 16px;margin:8px 0}}
@media print{{button{{display:none}}}}
</style></head><body>
<button onclick="window.print()">{L["Print"]}</button>
<h1>{e(title)}</h1><p class="warn">{e(disclaimer)}</p>
<table><thead><tr><th>{L["Medicine"]}</th>{head}<th>{L["With food"]}</th><th>{L["How long"]}</th><th>{L["Taken ✓"]}</th></tr></thead>
<tbody>{body}</tbody></table>
<p><b>{L["Follow-up visit:"]}</b> {e(follow_up) if follow_up else L["Not clear in the text"]}</p>
<h2>{L["Questions for my doctor"]}</h2><ol>{qs}</ol>
<p class="warn">{e(disclaimer)}</p></body></html>"""


def speech_html(text, lang="en-US", label="🔊 Read aloud", stop_label="Stop"):
    """A button that reads text with the browser's built-in speech (no online service)."""
    t, lg = json.dumps(text), json.dumps(lang)
    return f"""<div style="font-family:sans-serif">
<button id="say" style="font-size:17px;font-weight:700;padding:10px 18px;border:2px solid #0F5C8C;border-radius:10px;background:#fff;color:#0F5C8C;cursor:pointer">{html.escape(label)}</button>
<button id="stop" style="font-size:17px;padding:10px 14px;border:2px solid #D5DCE4;border-radius:10px;background:#fff;cursor:pointer;margin-left:6px">{html.escape(stop_label)}</button>
<span id="msg" style="margin-left:8px;color:#4A5568"></span></div>
<script>
const synth = window.speechSynthesis;
document.getElementById("say").onclick = () => {{
  if (!synth) {{ document.getElementById("msg").textContent = "Your browser cannot read aloud."; return; }}
  synth.cancel(); const u = new SpeechSynthesisUtterance({t}); u.lang = {lg}; u.rate = 0.9; synth.speak(u);
}};
document.getElementById("stop").onclick = () => synth && synth.cancel();
</script>"""
