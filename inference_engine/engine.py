"""Public entry point for the UI.

    from inference_engine import get_symptom_list, diagnose_by_names
    names = get_symptom_list()
    report = diagnose_by_names(["Engine overheating", "Temperature gauge in red zone"])
"""
from .knowledge_base import KnowledgeBase
from .reasoning import DISCLAIMER, build_report, forward_chain
from .rules import RULES


class DiagnosisEngine:
    def __init__(self, kb=None):
        self.kb = kb or KnowledgeBase.load()

    def get_symptom_list(self):
        """Distinct symptom names (each shown once to the user)."""
        return self.kb.unique_symptom_names()

    def search_symptoms(self, text):
        t = text.lower()
        return [n for n in self.kb.unique_symptom_names() if t in n.lower()]

    def diagnose_by_names(self, names, top_n=None):
        ids, unknown = [], []
        for n in names:
            found = self.kb.ids_for_symptom_name(n)
            if found:
                ids.extend(found)
            else:
                unknown.append(n)
        report = self._run(ids, top_n)
        report["reported_symptoms"] = [n for n in names if n not in unknown]
        report["unknown_symptoms"] = unknown
        return report

    def diagnose_by_ids(self, symptom_ids, top_n=None):
        report = self._run(symptom_ids, top_n)
        report["reported_symptoms"] = [self.kb.name(s) for s in symptom_ids]
        report["unknown_symptoms"] = []
        return report

    def _run(self, symptom_ids, top_n):
        facts, why = forward_chain(self.kb, symptom_ids)
        results = build_report(self.kb, facts, why)
        if top_n:
            results = results[:top_n]
        return {"results": results, "disclaimer": DISCLAIMER, "data_source": self.kb.source}

    def list_rules(self):
        return [{"id": r.id, "description": r.description} for r in RULES]


_engine = None


def _get():
    global _engine
    if _engine is None:
        _engine = DiagnosisEngine()
    return _engine


def get_symptom_list():
    return _get().get_symptom_list()


def search_symptoms(text):
    return _get().search_symptoms(text)


def diagnose_by_names(names, top_n=None):
    return _get().diagnose_by_names(names, top_n)


if __name__ == "__main__":
    eng = _get()
    print("source:", eng.kb.source, "| symptoms:", len(eng.get_symptom_list()))
    rep = diagnose_by_names(["Engine overheating", "Temperature gauge in red zone"], top_n=3)
    for r in rep["results"]:
        print(f"\n{r['system']} -> {r['component']} | {r['score']} ({r['match_level']})")
        print("  ", r["explanation"])
        for p in r["procedures"]:
            print("   test:", p["name"], "->", p["possible_results"])
    print("\n", rep["disclaimer"])