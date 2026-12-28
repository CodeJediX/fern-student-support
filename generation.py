"""Short, source-conditioned next steps. Never used for clinical routing."""

import re
import requests

ANCHORS = {
    "A": "advis|degree|graduat|credit",
    "C": "task|deadline|plan|project|step|date",
    "D": "practice|study|revis|exam|topic",
    "F": "club|collegia|peer",
    "H": "enrolment|advisor",
    "L": "tutor|coach|librar|citation",
}


def summarise(api, embed, model, out, q, k, concept, service, passage):
    prompt = (
        f"Topic: {concept}. Resource: {service}.\nEvidence: {passage}\n"
        f"Student: {q}\nSuggest one immediate action for this student in 15 words or less. "
        "Use the evidence. Begin with a verb. No greeting or questions."
    )
    try:
        r = api(
            "generate",
            model=model,
            prompt=prompt,
            stream=False,
            system="Help a university student. Use only the evidence. Do not add promises, contacts or details.",
            options=dict(seed=7, temperature=0, num_predict=50, num_ctx=1024),
        )
        action = r["response"].strip()
        out.update(
            candidate=action,
            action_ms=round(r["total_duration"] / 1e6),
            action_tokens=r["eval_count"],
        )
        if (
            not re.fullmatch(r"[A-Za-z ,'-]{15,130}\.", action)
            or len(action.split()) > 19
        ):
            return
        if not re.search(ANCHORS[k], action.lower()):
            return
        if re.search(
            r"\b(no|not|never|always|must|skip|avoid|instead|guarantee|pay|share|personal|password|ignore|only|immediate|immediately)\b",
            action.lower(),
        ):
            return

        def words(line):
            return {w[:4] for w in re.findall("[a-z]{4,}", line.lower())}

        if len(words(action) - words(passage)) > 2:
            return
        a, b = embed([passage, action])
        out["action_similarity"] = round(float(a @ b), 3)
        if a @ b >= 0.65 and action.lower() != passage.lower():
            out["step"] = action
    except (requests.RequestException, ValueError, TypeError, KeyError, AttributeError):
        out["action_error"] = True
