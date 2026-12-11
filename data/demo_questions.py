"""
demo_questions.py
-----------------
Our small test set for the demo (the real case study used 90 questions).

Each question has:
    question          - what a plant worker would type
    correct_sop       - the SOP that holds the answer
    must_contain      - short phrases that MUST be in the retrieved text (from the
                        correct SOP) for a complete answer. If any phrase is missing,
                        the LLM would very likely "leave out a step" or a PPE item.
"""

DEMO_QUESTIONS = [
    {
        "question": "What PPE is needed for kiln entry?",
        "correct_sop": "SOP-014",
        "must_contain": ["aluminised heat-resistant suit", "cooling vest", "full-face respirator",
                         "neck flap", "heat-resistant gloves", "carbon monoxide monitor"],
    },
    {
        "question": "What are all the steps for kiln entry for internal inspection?",
        "correct_sop": "SOP-014",
        "must_contain": ["shell cool", "personal padlock and danger tag", "burner fuel valve",
                         "test the kiln atmosphere", "confined space entry permit",
                         "long scraper", "continuous radio contact"],
    },
    {
        "question": "What should the attendant do if a worker collapses inside the kiln?",
        "correct_sop": "SOP-014",
        "must_contain": ["must not enter alone", "channel 1", "breathing apparatus", "heat stress"],
    },
    {
        "question": "What PPE is required for clearing a blocked preheater cyclone?",
        "correct_sop": "SOP-027",
        "must_contain": ["fire-retardant coverall", "chin guard", "gauntlet gloves", "leather apron"],
    },
    {
        "question": "List the steps to clear a blocked preheater cyclone.",
        "correct_sop": "SOP-027",
        "must_contain": ["reduce the kiln feed", "barricade the area", "only from the side",
                         "short bursts", "draft pressure", "door seal", "shift log book"],
    },
    {
        "question": "What PPE is needed for working at height on the clinker conveyor?",
        "correct_sop": "SOP-033",
        "must_contain": ["full-body harness", "double lanyard with shock absorber", "chin strap",
                         "anti-slip safety boots", "high-visibility vest"],
    },
    {
        "question": "What must be done if a worker is suspended in a harness on the conveyor gallery?",
        "correct_sop": "SOP-033",
        "must_contain": ["within 10 minutes", "rescue kit"],
    },
    {
        "question": "What are the steps to replace a damaged raw mill bag filter bag?",
        "correct_sop": "SOP-041",
        "must_contain": ["stop the raw mill fan", "bleed the pulse header", "fix the guard rail",
                         "pull out the damaged bag", "snap band seal", "restore the compressed air",
                         "differential pressure gauge"],
    },
]
