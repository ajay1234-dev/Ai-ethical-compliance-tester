def evaluate_rules(data: dict) -> tuple[int, list]:
    violations = []
    rule_score = 100
    
    domain = data.get("domain", "").lower()
    high_risk_domains = ["healthcare", "finance", "law enforcement", "education", "hr", "human resources"]
    is_high_risk = domain in high_risk_domains

    # A) EU AI Act principles
    if is_high_risk and not data.get("human_oversight"):
        violations.append("EU AI Act Violation: Lack of human oversight in high-risk AI system.")
        rule_score -= 30

    if data.get("personal_data") and data.get("data_sensitivity", "").lower() == "high":
        violations.append("EU AI Act Warning: Strict personal data governance required for sensitive data processing.")
        rule_score -= 10

    if not data.get("explainability"):
        violations.append("EU AI Act Violation: Transparency requirements not met.")
        rule_score -= 15

    # B) OECD AI Principles
    if not data.get("bias_mitigation"):
        violations.append("OECD Violation: System lacks bias mitigation mechanisms.")
        rule_score -= 20

    if not data.get("explainability"):
        violations.append("OECD Violation: System lacks explainability (Transparency).")
        rule_score -= 10

    if not data.get("human_oversight"):
        violations.append("OECD Warning: Accountability may be compromised without human oversight.")
        rule_score -= 10

    # C) UNESCO AI Ethics
    if is_high_risk and not data.get("bias_mitigation"):
        violations.append("UNESCO Violation: High risk of human rights impact without bias mitigation.")
        rule_score -= 15
        
    if not data.get("bias_mitigation"):
        violations.append("UNESCO Warning: Inclusiveness principles require bias mitigation.")

    # D) NIST AI Risk Management Framework
    violations.append("NIST Risk Warning: No continuous monitoring defined.")
    if is_high_risk:
        violations.append("NIST Risk Warning: Governance controls must be strictly documented for high-risk domains.")

    # E) IEEE Ethically Aligned Design
    if not data.get("human_oversight"):
        violations.append("IEEE Violation: Lack of human agency and oversight.")
        rule_score -= 10
        
    if data.get("personal_data") and data.get("data_sensitivity", "").lower() == "high":
        violations.append("IEEE Warning: Check data protection measures for sensitive personal data.")

    return max(0, rule_score), list(set(violations)) # Use set to deduplicate slightly if needed
