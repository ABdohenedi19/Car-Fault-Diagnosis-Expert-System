"""Forward chaining, ranking and explanation."""
from collections import deque

from .rules import RULES

DISCLAIMER = ("These are possible fault areas and findings based on the reported symptoms, "
              "not a confirmed diagnosis. Confirm with the listed diagnostic procedures "
              "or a qualified mechanic.")


def forward_chain(kb, symptom_ids, rules=RULES):
    """Fire rules until no new facts appear.

    Returns (facts, why): `why[fact]` lists every (rule_id, parent_fact) that supported it.
    """
    facts, why, agenda = set(), {}, deque()
    for sid in symptom_ids:
        fact = ("symptom", sid)
        if fact not in facts:
            facts.add(fact)
            why[fact] = [("USER", None)]
            agenda.append(fact)

    while agenda:
        fact = agenda.popleft()
        for rule in rules:
            if rule.if_kind != fact[0]:
                continue
            for new_id in rule.apply(kb, fact[1]):
                new_fact = (rule.then_kind, new_id)
                why.setdefault(new_fact, []).append((rule.id, fact))
                if new_fact not in facts:
                    facts.add(new_fact)
                    agenda.append(new_fact)
    return facts, why


def _match_level(score):
    if score >= 0.8:
        return "high"
    if score >= 0.5:
        return "medium"
    return "low"


def build_report(kb, facts, why):
    results = []
    for kind, cid in facts:
        if kind != "component":
            continue
        all_symptoms = kb.symptoms_of[cid]
        matched = [s for s in all_symptoms if ("symptom", s) in facts]
        missing = [s for s in all_symptoms if ("symptom", s) not in facts]
        score = round(len(matched) / len(all_symptoms), 2) if all_symptoms else 0.0
        fired = ["R1"]
        if kb.procedures_of[cid]:
            fired.append("R2")
        if any(kb.results_of[p] for p in kb.procedures_of[cid]):
            fired.append("R3")
        if kb.system_of.get(cid):
            fired.append("R4")
        results.append({
            "component_id": cid,
            "component": kb.name(cid),
            "system_id": kb.system_of.get(cid),
            "system": kb.name(kb.system_of.get(cid, "")),
            "score": score,
            "match_level": _match_level(score),
            "matched_symptoms": [kb.name(s) for s in matched],
            "other_known_symptoms": [kb.name(s) for s in missing],
            "explanation": (f"{len(matched)} of {len(all_symptoms)} known symptoms of "
                            f"'{kb.name(cid)}' were reported: " + ", ".join(kb.name(s) for s in matched) + "."),
            "rules_fired": fired,
            "procedures": [
                {"id": pid, "name": kb.name(pid),
                 "possible_results": [kb.name(r) for r in kb.results_of[pid]]}
                for pid in kb.procedures_of[cid]
            ],
        })
    results.sort(key=lambda r: (len(r["matched_symptoms"]), r["score"], r["component"]), reverse=True)
    return results