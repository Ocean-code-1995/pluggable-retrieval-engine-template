"""Deterministic bilingual equipment manuals and held-out relevance labels."""

from typing import Any

from retrieval_engine.domain.documents.chunk import Chunk

TOPICS = [
    (
        "Battery endurance is {} hours between charges.",
        "Eine Akkuladung reicht für {} Stunden.",
        "How long can it run unplugged?",
        "Wie lange hält der Akku?",
    ),
    (
        "Warranty coverage lasts {} months.",
        "Die Garantie gilt für {} Monate.",
        "When does free repair coverage end?",
        "Wann endet die Garantie?",
    ),
    (
        "Maximum operating temperature is {} degrees Celsius.",
        "Die obere Betriebstemperatur liegt bei {} Grad Celsius.",
        "How hot can it get during use?",
        "Welche Hitze ist im Betrieb zulässig?",
    ),
    (
        "Replace the dust filter after {} days.",
        "Den Staubfilter nach {} Tagen wechseln.",
        "How often should I change the filter?",
        "Wann tausche ich den Filter?",
    ),
    (
        "Shipping weight with packaging is {} kilograms.",
        "Das Versandgewicht mit Verpackung beträgt {} Kilogramm.",
        "How heavy is the parcel?",
        "Wie schwer ist das Paket?",
    ),
]


def generate() -> tuple[list[Chunk], list[dict[str, Any]]]:
    """Build the advanced synthetic corpus and aligned evaluation questions."""
    data, questions = [], []
    for i in range(100):
        code = f"NX-{100 + i}"
        de = i % 2
        for rev in (1, 2):
            name = f"{code} V{rev}"
            for j, topic in enumerate(TOPICS):
                body = topic[de].format(10 + (i * 7 + j * 3 + rev) % 40)
                data.append(
                    Chunk(
                        f"{code}-{rev}-{j}",
                        f"{code}-{rev}",
                        f"{name} | {body}",
                        dict(
                            connector="northstar_advanced",
                            external_id=code,
                            revision=str(rev),
                        ),
                        dict(language="de" if de else "en"),
                    )
                )
        for turn in range(2):
            n = i * 2 + turn
            rev = 1 + ((i // 2 + turn) % 2)
            j = (i + turn * 3) % 5
            case = (i // 2 + 3 * turn) % 10
            lang = 1 - de if case in (1, 4, 8) else de
            ids = [f"{code}-{rev}-{j}"]
            prompt = TOPICS[j][2 + lang]
            label = f"{code} V{rev}"
            category = "paraphrase"
            if case == 0:
                ids = []
                prompt = (
                    "Wo wird es hergestellt?" if lang else "Where is it manufactured?"
                )
                category = "unsupported"
            elif case in (3, 7):
                label = f"{code} V1 + V2"
                ids = [f"{code}-{r}-{j}" for r in (1, 2)]
                category = "both_versions"
            elif lang != de:
                category = "cross_language"
            elif case == 5:
                prompt = TOPICS[j][lang].format("?")
                category = "numeric_cloze"
            language = "de" if lang else "en"
            questions.append(
                dict(
                    query_id=f"adv-{n}",
                    text=f"{label} {prompt}",
                    language=language,
                    category=category,
                    relevant=ids,
                    filters={"language": language} if case == 6 else {},
                )
            )
    return data, questions
