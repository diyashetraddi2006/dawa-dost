"""
Dawa Dost - Medicine Label Reader for Elders
AWS Lambda (Python 3.12) behind a Lambda Function URL.
Flow: photo -> Textract (Queries + OCR) -> parse/validate expiry -> Translate -> Polly (mp3)
"""
import base64
import json
import re
from datetime import datetime, timedelta, timezone

import boto3

REGION = "ap-south-1"  # Mumbai
textract = boto3.client("textract", region_name=REGION)
translate = boto3.client("translate", region_name=REGION)
polly = boto3.client("polly", region_name=REGION)

IST = timezone(timedelta(hours=5, minutes=30))

# Amazon Translate language codes supported by the UI
SUPPORTED_LANGS = {"en", "hi", "kn", "mr", "ta", "te", "bn", "gu", "ml", "pa"}

# Polly voices for Indian languages (Aditi is bilingual Hindi / Indian English).
# Other languages fall back to on-device speech in the browser.
POLLY_VOICES = {"hi": ("Aditi", "hi-IN"), "en": ("Aditi", "en-IN")}

QUERIES = [
    {"Text": "What is the brand or medicine name?", "Alias": "NAME"},
    {"Text": "What is the strength in mg or ml?", "Alias": "STRENGTH"},
    {"Text": "What is the expiry date?", "Alias": "EXPIRY"},
    {"Text": "What is the manufacturing date?", "Alias": "MFG"},
    {"Text": "What is the batch number?", "Alias": "BATCH"},
]

MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN",
          "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
MONTH_NAMES = ["January", "February", "March", "April", "May", "June", "July",
               "August", "September", "October", "November", "December"]

NUMERIC_MY = re.compile(r"\b(0?[1-9]|1[0-2])\s*[/\-.]\s*(\d{4}|\d{2})\b")
TEXT_MY = re.compile(r"\b(" + "|".join(MONTHS) + r")[A-Z]*\.?\s*[/\-.',]?\s*(\d{4}|\d{2})\b")
STRENGTH_RE = re.compile(r"\b\d+(\.\d+)?\s?(mg|mcg|g|ml|iu)\b", re.I)


def parse_month_year(text):
    """Return (year, month) from strings like 06/2027, 06-27, JUN 2027, JUN.27."""
    if not text:
        return None
    s = text.upper()
    m = NUMERIC_MY.search(s)
    if m:
        mon, yr = int(m.group(1)), int(m.group(2))
    else:
        m = TEXT_MY.search(s)
        if not m:
            return None
        mon, yr = MONTHS.index(m.group(1)) + 1, int(m.group(2))
    if yr < 100:
        yr += 2000
    if not 2000 <= yr <= 2100:
        return None
    return yr, mon


def run_textract(image_bytes):
    try:
        resp = textract.analyze_document(
            Document={"Bytes": image_bytes},
            FeatureTypes=["QUERIES"],
            QueriesConfig={"Queries": QUERIES},
        )
    except Exception as e:
        # Queries unavailable or failed: plain OCR via the same API, regex does the rest
        print("QUERIES_FAILED", repr(e))
        resp = textract.analyze_document(
            Document={"Bytes": image_bytes}, FeatureTypes=["FORMS"]
        )
    blocks = resp["Blocks"]
    by_id = {b["Id"]: b for b in blocks}
    answers = {}
    for b in blocks:
        if b["BlockType"] != "QUERY":
            continue
        alias = b["Query"]["Alias"]
        for rel in b.get("Relationships", []):
            if rel["Type"] != "ANSWER":
                continue
            for rid in rel["Ids"]:
                r = by_id.get(rid, {})
                if r.get("Confidence", 0) >= 40 and r.get("Text"):
                    answers[alias] = r["Text"].strip()
    lines = [b["Text"] for b in blocks if b["BlockType"] == "LINE"]
    return answers, lines


def find_expiry(answers, lines):
    """Prefer Textract's answer; fall back to the OCR line labelled EXP."""
    parsed = parse_month_year(answers.get("EXPIRY"))
    if parsed:
        return parsed
    for i, line in enumerate(lines):
        if re.search(r"\bEXP", line, re.I):
            window = line + " " + (lines[i + 1] if i + 1 < len(lines) else "")
            after_exp = re.split(r"EXP", window, maxsplit=1, flags=re.I)[-1]
            parsed = parse_month_year(after_exp)
            if parsed:
                return parsed
    return None


def find_strength(answers, lines):
    if answers.get("STRENGTH") and STRENGTH_RE.search(answers["STRENGTH"]):
        return STRENGTH_RE.search(answers["STRENGTH"]).group(0)
    for line in lines:
        m = STRENGTH_RE.search(line)
        if m:
            return m.group(0)
    return None


def build_summary(name, strength, expiry):
    parts = []
    parts.append(f"This medicine is {name}." if name else "I could not read the medicine name clearly.")
    if strength:
        parts.append(f"Strength is {strength}.")
    status = "unknown"
    months_left = None
    if expiry:
        yr, mon = expiry
        today = datetime.now(IST)
        months_left = (yr - today.year) * 12 + (mon - today.month)
        label = f"{MONTH_NAMES[mon - 1]} {yr}"
        if months_left < 0:
            status = "expired"
            parts.append(f"Warning. This medicine expired in {label}. Do not take it.")
        elif months_left <= 1:
            status = "expiring"
            parts.append(f"Careful. It expires soon, in {label}.")
        else:
            status = "ok"
            parts.append(f"It is safe to use until {label}.")
    else:
        parts.append("I could not read the expiry date. Please ask a pharmacist.")
    parts.append("Take it only as your doctor told you.")
    return " ".join(parts), status, months_left


def guess_name(lines):
    """Fallback: first line that looks like a brand name, not a label or number."""
    skip = re.compile(r"(EXP|MFG|MFD|B\.?\s?NO|BATCH|MRP|RS\.?|PRICE|STORE|TABLETS? IP|USP|LIC|M\.?L\.?)", re.I)
    for line in lines:
        t = line.strip()
        if len(t) >= 3 and re.search(r"[A-Za-z]{3,}", t) and not skip.search(t):
            return t[:40]
    return None


def localize(text, lang):
    if lang == "en":
        return text
    try:
        return translate.translate_text(
            Text=text, SourceLanguageCode="en", TargetLanguageCode=lang
        )["TranslatedText"]
    except Exception as e:
        print("TRANSLATE_FAILED", repr(e))
        return text


def speak(text, lang):
    if lang not in POLLY_VOICES:
        return None
    voice, code = POLLY_VOICES[lang]
    try:
        audio = polly.synthesize_speech(
            Text=text, VoiceId=voice, LanguageCode=code,
            OutputFormat="mp3", Engine="standard",
        )["AudioStream"].read()
        return base64.b64encode(audio).decode()
    except Exception as e:
        print("POLLY_FAILED", repr(e))
        return None  # browser speech takes over


def response(status, body):
    # CORS is configured on the Function URL itself; do not add CORS headers here.
    return {"statusCode": status, "headers": {"Content-Type": "application/json"},
            "body": json.dumps(body, ensure_ascii=False)}


def lambda_handler(event, context):
    try:
        raw = event.get("body") or "{}"
        if event.get("isBase64Encoded"):
            raw = base64.b64decode(raw).decode()
        payload = json.loads(raw)
        lang = payload.get("lang", "hi")
        if lang not in SUPPORTED_LANGS:
            return response(400, {"error": f"Unsupported language: {lang}"})
        lines = [str(l).strip() for l in (payload.get("lines") or []) if str(l).strip()]
        answers = {}
        if not lines:  # no on-device text: use Textract on the photo
            img_b64 = payload.get("image", "")
            if "," in img_b64[:100]:  # strip data URL prefix
                img_b64 = img_b64.split(",", 1)[1]
            image_bytes = base64.b64decode(img_b64)
            if not image_bytes:
                return response(400, {"error": "No image or text received"})
            answers, lines = run_textract(image_bytes)
        if not lines:
            return response(422, {"error": "No text found. Hold the strip flat in good light and try again."})

        name = answers.get("NAME") or guess_name(lines)
        strength = find_strength(answers, lines)
        expiry = find_expiry(answers, lines)
        summary_en, status, months_left = build_summary(name, strength, expiry)
        summary_local = localize(summary_en, lang)

        return response(200, {
            "lang": lang,
            "fields": {
                "name": name,
                "strength": strength,
                "expiry": f"{MONTH_NAMES[expiry[1]-1]} {expiry[0]}" if expiry else None,
                "mfg": answers.get("MFG"),
                "batch": answers.get("BATCH"),
            },
            "status": status,            # ok | expiring | expired | unknown
            "months_left": months_left,
            "summary_en": summary_en,
            "summary_local": summary_local,
            "audio_mp3_b64": speak(summary_local, lang),  # null -> browser speech
            "raw_lines": lines[:40],
        })
    except Exception as e:  # show the real cause on screen while testing
        print("ERROR", repr(e))
        return response(500, {"error": f"Server error: {type(e).__name__}: {str(e)[:200]}"})
