"""Diagnostic IF-THEN rules, kept as data so they are easy to read, test and extend.

A fact is a pair (kind, id), e.g. ("symptom", "SY039").
A rule says: IF a fact of `if_kind` exists THEN derive facts of `then_kind`.
"""
from dataclasses import dataclass
from typing import Callable, List


@dataclass(frozen=True)
class Rule:
    id: str
    description: str
    if_kind: str
    then_kind: str
    apply: Callable  # (kb, fact_id) -> list of derived ids


def _symptom_to_component(kb, sid) -> List[str]:
    cid = kb.component_of_symptom.get(sid)
    return [cid] if cid else []


def _component_to_procedures(kb, cid) -> List[str]:
    return list(kb.procedures_of.get(cid, []))


def _procedure_to_results(kb, pid) -> List[str]:
    return list(kb.results_of.get(pid, []))


def _component_to_system(kb, cid) -> List[str]:
    sid = kb.system_of.get(cid)
    return [sid] if sid else []


RULES = [
    Rule("R1", "IF a symptom is reported THEN the component it belongs to is a possible fault area",
         "symptom", "component", _symptom_to_component),
    Rule("R2", "IF a component is a possible fault area THEN its diagnostic procedures are recommended",
         "component", "procedure", _component_to_procedures),
    Rule("R3", "IF a procedure is recommended THEN its possible findings should be checked",
         "procedure", "result", _procedure_to_results),
    Rule("R4", "IF a component is a possible fault area THEN its vehicle system is involved",
         "component", "system", _component_to_system),
]