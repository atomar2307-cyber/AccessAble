
import json
from typing import Any, Dict, List, Tuple
from .facts import FactBase, FactValue


class Rule:
    def __init__(
        self,
        rule_id: str,
        conditions: Dict[str, str],
        conclusions: Dict[str, str],
        priority: str,
        explanation: str
    ):
        self.id = rule_id
        self.conditions = conditions
        self.conclusions = conclusions
        self.priority = priority
        self.explanation = explanation

    def matches(self, facts: FactBase) -> bool:
        for key, expected in self.conditions.items():
            expected_val = FactValue.from_raw(expected)
            actual = facts.get(key)

            if actual != expected_val:
                return False

        return True

    def fire(self, facts: FactBase) -> List[Tuple[str, FactValue]]:
        updates = []

        for key, val in self.conclusions.items():
            new_val = FactValue.from_raw(val)

            if facts.get(key) != new_val:
                facts.set(key, val)
                updates.append((key, new_val))

        return updates


class InferenceEngine:

    def __init__(self, rules_path: str):
        self.rules: List[Rule] = []
        self.load_rules(rules_path)

    def load_rules(self, path: str) -> None:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)

        for r in data.get("rules", []):
            rule = Rule(
                rule_id=r["id"],
                conditions=r["if"],
                conclusions=r["then"],
                priority=r.get("priority", "Low"),
                explanation=r.get("explanation", ""),
            )

            self.rules.append(rule)

        priority_order = {
            "High": 0,
            "Medium": 1,
            "Low": 2
        }

        self.rules.sort(
            key=lambda x: priority_order.get(x.priority, 2)
        )

    def run(
        self,
        initial_facts: Dict[str, Any]
    ) -> Tuple[FactBase, List[Dict]]:

        facts = FactBase(initial_facts)
        fired = []

        priority_order = {
            "High": 0,
            "Medium": 1,
            "Low": 2
        }

        processed_rules = set()

        while True:

            matching_rules = [
                rule for rule in self.rules
                if rule.id not in processed_rules
                and rule.matches(facts)
            ]

            if not matching_rules:
                break

            winners = {}

            for rule in matching_rules:
                for key, raw_value in rule.conclusions.items():

                    candidate_priority = priority_order.get(
                        rule.priority, 2
                    )

                    if (
                        key not in winners
                        or candidate_priority < winners[key][0]
                    ):
                        winners[key] = (
                            candidate_priority,
                            rule,
                            raw_value
                        )

            added_by_rule = {}

            matched_by_rule = {
                rule.id: {
                    key: facts.get(key).value
                    for key in rule.conditions
                }
                for rule in matching_rules
            }

            for key, (_, rule, raw_value) in winners.items():

                new_value = FactValue.from_raw(raw_value)

                if facts.get(key) != new_value:
                    facts.set(key, raw_value)

                    added_by_rule.setdefault(
                        rule.id, {}
                    )[key] = new_value.value

            for rule in matching_rules:

                processed_rules.add(rule.id)

                if rule.id in added_by_rule:
                    fired.append({
                        "id": rule.id,
                        "matched": matched_by_rule[rule.id],
                        "added": added_by_rule[rule.id],
                        "explanation": rule.explanation,
                        "priority": rule.priority,
                    })

        return facts, fired
