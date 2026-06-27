"""
Gamification — XP, levels, achievements, streaks, daily challenges.
All pure Python, no extra deps.
"""
from dataclasses import dataclass, field
from typing import List, Dict, Optional
import math, time

# ── XP & Levels ───────────────────────────────────────────────────────────────
LEVEL_THRESHOLDS = [0, 50, 150, 300, 500, 750, 1100, 1500, 2100, 3000, 4000]
LEVEL_NAMES = [
    "Novice", "Apprentice", "Scholar", "Thinker", "Analyst",
    "Expert", "Master", "Champion", "Grandmaster", "Legend", "Sage"
]

def xp_for_answer(correct: bool, difficulty: int, streak: int,
                  time_taken_s: float = 60, hint_used: bool = False) -> int:
    if not correct:
        return 0
    base = difficulty * 10
    streak_bonus = min(streak * 5, 50)
    speed_bonus  = max(0, int(20 - time_taken_s / 3)) if time_taken_s < 60 else 0
    hint_penalty = -5 if hint_used else 0
    return max(5, base + streak_bonus + speed_bonus + hint_penalty)

def get_level(xp: int) -> int:
    for i, thresh in enumerate(reversed(LEVEL_THRESHOLDS)):
        if xp >= thresh:
            return len(LEVEL_THRESHOLDS) - 1 - i
    return 0

def xp_to_next_level(xp: int) -> tuple:
    lvl = get_level(xp)
    if lvl >= len(LEVEL_THRESHOLDS) - 1:
        return 0, 0, 1.0
    curr_thresh = LEVEL_THRESHOLDS[lvl]
    next_thresh = LEVEL_THRESHOLDS[lvl + 1]
    progress = (xp - curr_thresh) / (next_thresh - curr_thresh)
    return next_thresh - xp, next_thresh - curr_thresh, min(progress, 1.0)


# ── Achievement definitions ───────────────────────────────────────────────────
@dataclass
class Achievement:
    id: str
    name: str
    desc: str
    icon: str
    xp_reward: int
    rarity: str  # common | rare | epic | legendary

ACHIEVEMENTS: List[Achievement] = [
    Achievement("first_blood",   "First Blood",      "Answer your first question correctly",   "⚡", 20,  "common"),
    Achievement("streak_3",      "On Fire",          "Get 3 correct answers in a row",         "🔥", 30,  "common"),
    Achievement("streak_5",      "Unstoppable",      "Get 5 correct answers in a row",         "🌊", 50,  "rare"),
    Achievement("streak_10",     "Legendary Run",    "Get 10 correct answers in a row",        "💫", 150, "legendary"),
    Achievement("speed_demon",   "Speed Demon",      "Answer correctly in under 10 seconds",   "⚡", 40,  "rare"),
    Achievement("no_hints",      "Purist",           "Complete 10 questions without hints",    "🎯", 60,  "rare"),
    Achievement("first_master",  "First Master",     "Achieve 85%+ mastery on any topic",      "🏆", 100, "epic"),
    Achievement("tri_master",    "Triple Crown",     "Master 3 topics",                        "👑", 200, "epic"),
    Achievement("deep_dive",     "Deep Thinker",     "Practice 5 different topics in one session", "🧠", 50, "rare"),
    Achievement("comeback",      "The Comeback",     "Get correct after 3 consecutive wrong",  "↩️",  40,  "rare"),
    Achievement("century",       "Centurion",        "Answer 100 questions total",             "💯", 300, "epic"),
    Achievement("scholar",       "Scholar",          "Reach level 5",                          "📚", 100, "rare"),
    Achievement("perfectionist", "Perfectionist",    "Complete daily challenge with 100% accuracy","⭐",200,"legendary"),
    Achievement("polymath",      "Polymath",         "Practice both Mathematics and Physics",  "🔭", 30,  "common"),
    Achievement("early_bird",    "Early Bird",       "Complete 5 questions in one sitting",    "🌅", 20,  "common"),
]

ACHIEVEMENT_MAP: Dict[str, Achievement] = {a.id: a for a in ACHIEVEMENTS}

RARITY_COLORS = {
    "common":    ("#94A3B8", "#1E293B"),
    "rare":      ("#60A5FA", "#1E3A5F"),
    "epic":      ("#A78BFA", "#2E1B5E"),
    "legendary": ("#F5A623", "#3D2800"),
}


def check_achievements(state: Dict) -> List[Achievement]:
    """Return newly unlocked achievements given current session state."""
    unlocked_ids = set(state.get("achievements", []))
    new_unlocks  = []

    def check(cond: bool, aid: str):
        if cond and aid not in unlocked_ids:
            new_unlocks.append(ACHIEVEMENT_MAP[aid])
            unlocked_ids.add(aid)

    n_correct = state.get("n_correct", 0)
    n_total   = state.get("n_total", 0)
    streak    = state.get("streak", 0)
    max_streak= state.get("max_streak", 0)
    mastery   = state.get("mastery", {})
    no_hints  = state.get("questions_without_hint", 0)
    topics    = set(state.get("topics_practiced", []))
    prev_cw   = state.get("prev_consecutive_wrong", 0)
    last_time = state.get("last_answer_time_s", 999)
    subjects  = set(state.get("subjects_practiced", []))
    level     = state.get("level", 0)
    last_correct = state.get("last_correct", False)

    check(n_correct >= 1,                    "first_blood")
    check(streak >= 3 or max_streak >= 3,    "streak_3")
    check(streak >= 5 or max_streak >= 5,    "streak_5")
    check(streak >= 10 or max_streak >= 10,  "streak_10")
    check(last_time < 10 and last_correct,   "speed_demon")
    check(no_hints >= 10,                    "no_hints")
    check(any(v >= 0.85 for v in mastery.values()), "first_master")
    check(sum(1 for v in mastery.values() if v >= 0.85) >= 3, "tri_master")
    check(len(topics) >= 5,                  "deep_dive")
    check(prev_cw >= 3 and last_correct,     "comeback")
    check(n_total >= 100,                    "century")
    check(level >= 5,                        "scholar")
    check(len(subjects) >= 2,               "polymath")
    check(n_correct >= 5,                    "early_bird")

    state["achievements"] = list(unlocked_ids)
    return new_unlocks


# ── Daily Challenge ───────────────────────────────────────────────────────────
DAILY_CHALLENGE_N = 5   # questions per challenge

@dataclass
class DailyChallenge:
    topic_ids: List[str]
    time_limit_s: int = 120   # 2 minutes total
    xp_reward_perfect: int = 300
    xp_reward_pass: int = 100


def make_daily_challenge(mastery: Dict[str, float], seed: Optional[int] = None) -> DailyChallenge:
    """Generate today's challenge from frontier + slightly mastered topics."""
    import random as _r
    rng = _r.Random(seed or int(time.time() // 86400))  # changes daily

    from knowledge_graph import get_frontier_topics, NODES
    frontier = get_frontier_topics(mastery)
    # Mix: 3 frontier + 2 review
    review = [n.id for n in NODES if 0.5 <= mastery.get(n.id, 0) < 0.85]
    pool   = (frontier * 3 + review)
    if not pool:
        pool = [n.id for n in NODES]
    chosen = rng.sample(pool, min(DAILY_CHALLENGE_N, len(pool)))
    # Pad if needed
    while len(chosen) < DAILY_CHALLENGE_N:
        chosen.append(rng.choice([n.id for n in NODES]))
    return DailyChallenge(topic_ids=chosen[:DAILY_CHALLENGE_N])


# ── Study Plan ────────────────────────────────────────────────────────────────
@dataclass
class StudySession:
    day: str
    topics: List[str]
    focus: str
    duration_min: int
    priority: str  # high | medium | low


def generate_study_plan(mastery: Dict[str, float]) -> List[StudySession]:
    """Generate a 7-day personalised study plan."""
    from knowledge_graph import NODES, NODE_MAP, get_frontier_topics

    days = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]

    # Categorise topics
    not_started = [n for n in NODES if mastery.get(n.id, 0) < 0.20]
    developing  = [n for n in NODES if 0.20 <= mastery.get(n.id, 0) < 0.60]
    proficient  = [n for n in NODES if 0.60 <= mastery.get(n.id, 0) < 0.85]
    mastered    = [n for n in NODES if mastery.get(n.id, 0) >= 0.85]

    # Sort by class level (tackle lower classes first)
    not_started.sort(key=lambda n: (n.class_level, n.difficulty))
    developing.sort(key=lambda n: mastery.get(n.id, 0))  # lowest mastery first

    plan = []
    for i, day in enumerate(days):
        if i == 5:  # Saturday — review
            topics  = [n.id for n in proficient[:3]]
            focus   = "Spaced Repetition Review"
            dur     = 30
            prio    = "medium"
        elif i == 6:  # Sunday — mastered review
            topics  = [n.id for n in mastered[:2]] + [n.id for n in developing[:1]]
            focus   = "Light Review & Rest"
            dur     = 20
            prio    = "low"
        elif i % 3 == 0:  # Monday / Thursday — tackle weak spots
            pool    = developing[:4] or not_started[:4]
            topics  = [n.id for n in pool]
            focus   = "Weakest Topics — Max Effort"
            dur     = 45
            prio    = "high"
        elif i % 3 == 1:  # Tuesday / Friday — frontier expansion
            frontier = get_frontier_topics(mastery)
            topics   = frontier[:4]
            focus    = "Frontier Expansion"
            dur      = 40
            prio     = "high"
        else:  # Wednesday — mixed
            topics  = ([n.id for n in developing[:2]] +
                       [n.id for n in not_started[:2]])
            focus   = "Balanced Practice"
            dur     = 35
            prio    = "medium"

        if not topics:
            topics = [NODES[i % len(NODES)].id]

        plan.append(StudySession(day=day, topics=topics[:4], focus=focus,
                                 duration_min=dur, priority=prio))
    return plan


# ── Hints ─────────────────────────────────────────────────────────────────────
def get_hint(question_text: str, options: List[str], correct_idx: int,
             explanation: str, hint_level: int) -> str:
    """Return a progressive hint. Level 0=vague, 1=moderate, 2=answer adjacent."""
    correct = options[correct_idx]
    if hint_level == 0:
        # Eliminate one wrong answer
        wrong_idx = next(i for i in range(4) if i != correct_idx)
        return f"💡 **Hint 1/3:** Option {chr(65+wrong_idx)} is definitely wrong."
    elif hint_level == 1:
        # Give a conceptual clue from explanation (first sentence)
        clue = explanation.split(".")[0] if "." in explanation else explanation[:60]
        return f"💡 **Hint 2/3:** Think about this — {clue}."
    else:
        # Give away the first word/number of the answer
        first_word = correct.split()[0] if " " in correct else correct[:3] + "…"
        return f"💡 **Hint 3/3:** The answer starts with **{first_word}**"


# ── Topic explanations ────────────────────────────────────────────────────────
TOPIC_EXPLANATIONS: Dict[str, Dict] = {
    "nat_numbers": {
        "summary": "Natural numbers are the counting numbers: 1, 2, 3, 4, … They do not include 0 or any negative numbers.",
        "key_facts": ["Smallest natural number is 1", "There is no largest natural number", "Sum of first n natural numbers = n(n+1)/2"],
        "formula": "S = n(n+1)/2",
        "example": "Sum of 1 to 10 = 10×11/2 = 55",
    },
    "integers": {
        "summary": "Integers include all whole numbers: …, -3, -2, -1, 0, 1, 2, 3, … They extend natural numbers to include zero and negatives.",
        "key_facts": ["Include negative numbers, zero, and positive numbers", "Negative × Negative = Positive", "On the number line, they are equally spaced"],
        "formula": "|a| = a if a≥0, -a if a<0",
        "example": "(-3) × (-4) = +12",
    },
    "fractions": {
        "summary": "A fraction p/q represents p parts of a whole divided into q equal parts.",
        "key_facts": ["LCD needed for addition/subtraction", "Multiply numerators and denominators for ×", "Flip the second fraction for ÷"],
        "formula": "a/b + c/d = (ad + bc) / bd",
        "example": "1/2 + 1/3 = 3/6 + 2/6 = 5/6",
    },
    "quad_eq": {
        "summary": "Quadratic equations have the form ax² + bx + c = 0. They can have 0, 1, or 2 real roots depending on the discriminant.",
        "key_facts": ["Discriminant D = b² - 4ac", "D>0 → two real roots", "D=0 → one repeated root", "D<0 → no real roots"],
        "formula": "x = (-b ± √(b²-4ac)) / 2a",
        "example": "x²-5x+6=0 → x=2 or x=3",
    },
    "derivatives": {
        "summary": "The derivative f'(x) measures the instantaneous rate of change of f(x) with respect to x — the slope of the tangent line.",
        "key_facts": ["Power rule: d/dx(xⁿ) = nxⁿ⁻¹", "d/dx(sin x) = cos x", "d/dx(eˣ) = eˣ", "Chain rule: d/dx[f(g(x))] = f'(g(x))·g'(x)"],
        "formula": "d/dx(xⁿ) = nxⁿ⁻¹",
        "example": "d/dx(x³) = 3x²",
    },
    "probability": {
        "summary": "Probability measures how likely an event is to occur, ranging from 0 (impossible) to 1 (certain).",
        "key_facts": ["P(A) = favourable outcomes / total outcomes", "P(A) + P(A') = 1", "P(A∪B) = P(A) + P(B) - P(A∩B)"],
        "formula": "P(A) = n(A) / n(S)",
        "example": "P(even on die) = 3/6 = 1/2",
    },
    "triangles": {
        "summary": "Triangles are three-sided polygons. Key theorems include angle sum (180°), Pythagoras, and similarity/congruence criteria.",
        "key_facts": ["Sum of angles = 180°", "Pythagoras: a² + b² = c²", "Area = ½ × base × height", "Similar triangles: ratios of sides are equal"],
        "formula": "a² + b² = c² (right triangle)",
        "example": "3² + 4² = 9+16 = 25 = 5²",
    },
    "statistics": {
        "summary": "Statistics summarises data. Key measures are mean (average), median (middle), mode (most frequent), and standard deviation.",
        "key_facts": ["Mean = Σx / n", "Median = middle value when sorted", "Mode = most frequent value"],
        "formula": "Mean x̄ = (x₁+x₂+…+xₙ) / n",
        "example": "Mean of {2,4,6} = 12/3 = 4",
    },
    "linear_eq1": {
        "summary": "A linear equation in one variable has the form ax + b = c. Solve by isolating x on one side using inverse operations.",
        "key_facts": ["Whatever you do to one side, do to the other", "ax+b=c → x=(c-b)/a", "Solution is a unique value of x"],
        "formula": "ax + b = c  →  x = (c-b)/a",
        "example": "2x+6=14 → 2x=8 → x=4",
    },
    "trig_intro": {
        "summary": "Trigonometry relates angles to side ratios in right triangles. SOH-CAH-TOA is the key mnemonic.",
        "key_facts": ["sin θ = opposite/hypotenuse", "cos θ = adjacent/hypotenuse", "tan θ = opposite/adjacent", "sin²θ + cos²θ = 1"],
        "formula": "sin θ = opp/hyp,  cos θ = adj/hyp",
        "example": "In 3-4-5 triangle: sin θ = 4/5 = 0.8",
    },
}
