from backend.core.scientific_validator.validator import ScientificValidator


def test_validator_flags_absolute_claim():
    findings = ScientificValidator().validate(
        "Ce mécanisme fonctionne toujours avec une efficacité de 100%."
    )

    codes = {finding.code for finding in findings}
    assert "unsupported_certainty" in codes
    assert "absolute_claim" in codes


def test_validator_accepts_empty_only_as_empty_content():
    findings = ScientificValidator().validate("La cellule absorbe du glucose.")

    assert findings == ()
