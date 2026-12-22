from dataclasses import dataclass


@dataclass(frozen=True)
class ScientificFinding:
    code: str
    message: str
    severity: str = "warning"


class ScientificValidator:
    """Apply deterministic, conservative checks before scientific content is exported."""

    UNSUPPORTED_CLAIMS = (
        "garanti",
        "100 %",
        "100%",
        "prouvé définitivement",
    )

    def validate(self, text: str) -> tuple[ScientificFinding, ...]:
        findings: list[ScientificFinding] = []
        normalized = text.casefold()

        if not text.strip():
            findings.append(
                ScientificFinding("empty_content", "Le contenu scientifique est vide.")
            )
        for claim in self.UNSUPPORTED_CLAIMS:
            if claim in normalized:
                findings.append(
                    ScientificFinding(
                        "unsupported_certainty",
                        f"Une formulation trop absolue a été détectée : « {claim} ». "
                        "Vérifier la preuve et nuancer l'affirmation.",
                    )
                )
        if "toujours" in normalized or "jamais" in normalized:
            findings.append(
                ScientificFinding(
                    "absolute_claim",
                    "Une affirmation absolue (« toujours » ou « jamais ») nécessite "
                    "une validation scientifique.",
                )
            )
        return tuple(findings)
