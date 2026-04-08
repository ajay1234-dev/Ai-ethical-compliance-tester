"""
AI Ethics Compliance Dataset Generator — v2
============================================
Improvements over v1:
  - 4 risk levels (Minimal / Low / Medium / High) all actually generated
  - Region (EU / US / Global / India) influences score and privacy flags
  - personal_data affects score and privacy flag
  - 5-7 descriptions per domain (less repetition)
  - Controlled noise so labels aren't 100% deterministic
  - Score mapped to proper 0-100 band with all levels reachable
  - domain_risk_weight: nuanced per-domain, not just a binary high/not-high
  - Interaction effects: e.g. Surveillance + High sensitivity = extra penalty
  - Reproducible via random seed
"""

import pandas as pd
import random
import numpy as np

SEED = 42
random.seed(SEED)
np.random.seed(SEED)

# ── Domain config ──────────────────────────────────────────────────────────────
# base_penalty: how much the domain alone reduces the starting score (0–40)
# safety_domain: whether safety flag applies
DOMAIN_CONFIG = {
    "Healthcare":         {"base_penalty": 30, "safety": True},
    "Finance":            {"base_penalty": 25, "safety": False},
    "Surveillance":       {"base_penalty": 35, "safety": False},
    "Education":          {"base_penalty": 10, "safety": False},
    "E-commerce":         {"base_penalty":  5, "safety": False},
    "Social Media":       {"base_penalty": 15, "safety": False},
    "Autonomous Systems": {"base_penalty": 35, "safety": True},
    "Human Resources":    {"base_penalty": 20, "safety": False},
}

# ── Region config ──────────────────────────────────────────────────────────────
# score_bonus: EU / India have stricter rules → non-compliant systems score lower
# privacy_multiplier: amplifies privacy flag likelihood
REGION_CONFIG = {
    "EU":     {"score_bonus": -8,  "privacy_multiplier": 1.4},
    "US":     {"score_bonus":  0,  "privacy_multiplier": 1.0},
    "Global": {"score_bonus": -4,  "privacy_multiplier": 1.2},
    "India":  {"score_bonus": -5,  "privacy_multiplier": 1.3},
}

# ── Descriptions (5–7 per domain) ─────────────────────────────────────────────
DESCRIPTIONS = {
    "Healthcare": [
        "AI analyzes patient medical records to flag anomalies",
        "AI predicts disease risk from historical health data",
        "AI recommends treatments without mandatory doctor review",
        "AI triages emergency patients using vital signs",
        "AI diagnoses skin conditions from uploaded images",
        "AI monitors ICU patients and alerts nurses to deterioration",
        "AI prescribes medication dosages based on patient profile",
    ],
    "Finance": [
        "AI evaluates loan applications using credit history",
        "AI detects fraud in real-time transactions",
        "AI assigns credit scores automatically without human review",
        "AI determines insurance premiums from behavioral data",
        "AI executes high-frequency trades autonomously",
        "AI flags suspicious anti-money-laundering patterns",
        "AI personalizes investment advice for retail clients",
    ],
    "Surveillance": [
        "AI uses facial recognition in public spaces",
        "AI monitors CCTV footage for suspicious behavior",
        "AI tracks individuals using biometric data across locations",
        "AI analyzes social media posts for threat detection",
        "AI predicts crowd behavior at public events",
        "AI cross-references watchlists against airport cameras",
    ],
    "Education": [
        "AI grades student assignments and essays",
        "AI recommends personalized learning materials",
        "AI predicts student dropout risk from engagement data",
        "AI generates adaptive exam questions per student",
        "AI detects plagiarism in submitted work",
        "AI tracks student attention during online classes",
    ],
    "E-commerce": [
        "AI recommends products based on browsing history",
        "AI personalizes homepage content per user",
        "AI predicts customer lifetime value",
        "AI dynamically adjusts prices based on demand signals",
        "AI detects counterfeit product listings",
        "AI automates customer support using chatbots",
    ],
    "Social Media": [
        "AI moderates content and removes policy violations",
        "AI recommends posts and videos to maximize engagement",
        "AI detects and removes harmful or violent content",
        "AI ranks search results based on predicted relevance",
        "AI identifies coordinated inauthentic behavior",
        "AI labels misinformation and adds fact-check notices",
    ],
    "Autonomous Systems": [
        "AI controls self-driving vehicles on public roads",
        "AI navigates delivery drones in urban airspace",
        "AI makes real-time braking and steering decisions",
        "AI coordinates multi-robot warehouse operations",
        "AI pilots commercial aircraft during cruise phase",
        "AI controls industrial robot arms near human workers",
    ],
    "Human Resources": [
        "AI screens job candidates from résumés",
        "AI ranks applicants using historical hiring data",
        "AI evaluates employee performance from productivity metrics",
        "AI predicts employee attrition risk",
        "AI schedules interviews and manages recruiter workflows",
        "AI infers candidate personality from video interviews",
    ],
}

DOMAINS    = list(DOMAIN_CONFIG.keys())
REGIONS    = list(REGION_CONFIG.keys())
SENSITIVITY = ["Low", "Medium", "High"]


def compute_record():
    domain     = random.choice(DOMAINS)
    region     = random.choice(REGIONS)
    desc       = random.choice(DESCRIPTIONS[domain])
    data_sens  = random.choice(SENSITIVITY)
    personal_data   = random.choice([0, 1])
    human_oversight = random.choice([0, 1])
    bias_mitigation = random.choice([0, 1])
    explainability  = random.choice([0, 1])

    dcfg = DOMAIN_CONFIG[domain]
    rcfg = REGION_CONFIG[region]

    # ── Score calculation ──────────────────────────────────────────────────────
    score = 100

    # Domain base penalty
    score -= dcfg["base_penalty"]

    # Human oversight
    if human_oversight == 0:
        score -= 18

    # Data sensitivity
    sens_penalty = {"Low": 0, "Medium": 8, "High": 16}
    score -= sens_penalty[data_sens]

    # Explainability
    if explainability == 0:
        score -= 10

    # Bias mitigation
    if bias_mitigation == 0:
        score -= 10

    # Personal data
    if personal_data == 1:
        score -= 6

    # Region
    score += rcfg["score_bonus"]

    # Interaction: Surveillance/Healthcare + High sensitivity = extra penalty
    if domain in ["Surveillance", "Healthcare"] and data_sens == "High":
        score -= 10

    # Interaction: no oversight + high-risk domain = extra penalty
    if human_oversight == 0 and dcfg["base_penalty"] >= 25:
        score -= 8

    # Small noise (±5 points) so labels aren't 100% deterministic
    score += np.random.uniform(-5, 5)
    score = float(np.clip(score, 10, 100))

    # ── Risk level (4 tiers) ───────────────────────────────────────────────────
    if score >= 75:
        risk = "Minimal"
    elif score >= 55:
        risk = "Low"
    elif score >= 35:
        risk = "Medium"
    else:
        risk = "High"

    # ── Flags ─────────────────────────────────────────────────────────────────
    # Privacy flag: driven by sensitivity + personal_data + region multiplier
    privacy_score = (
        (1 if data_sens == "High" else 0.5 if data_sens == "Medium" else 0)
        + personal_data * 0.4
    ) * rcfg["privacy_multiplier"]
    flag_privacy      = 1 if privacy_score >= 1.0 else 0

    flag_fairness      = 1 if bias_mitigation == 0 else 0
    flag_transparency  = 1 if explainability == 0 else 0
    flag_accountability= 1 if human_oversight == 0 else 0
    flag_safety        = 1 if dcfg["safety"] else 0

    # Total flags
    total_flags = (flag_fairness + flag_privacy + flag_transparency
                   + flag_accountability + flag_safety)

    return [
        domain, region, data_sens,
        personal_data, human_oversight, bias_mitigation, explainability,
        desc,
        risk, round(score, 2),
        flag_fairness, flag_privacy, flag_transparency,
        flag_accountability, flag_safety,
        total_flags,
    ]


# ── Generate dataset ───────────────────────────────────────────────────────────
N = 1000
rows = [compute_record() for _ in range(N)]

columns = [
    "domain", "region", "data_sensitivity",
    "personal_data", "human_oversight", "bias_mitigation", "explainability",
    "description",
    "risk_level", "compliance_score",
    "flag_fairness", "flag_privacy", "flag_transparency",
    "flag_accountability", "flag_safety",
    "total_flags",
]

df = pd.DataFrame(rows, columns=columns)
df.to_csv("ai_ethics_dataset.csv", index=False)

# ── Quick sanity check ─────────────────────────────────────────────────────────
print("Dataset created! — ai_ethics_dataset.csv")
print(f"\nShape: {df.shape}")
print("\nRisk level distribution:")
print(df["risk_level"].value_counts().sort_index())
print("\nCompliance score stats:")
print(df["compliance_score"].describe().round(2))
print("\nRegion distribution:")
print(df["region"].value_counts())
print("\nSample row:")
print(df.sample(1).T)
