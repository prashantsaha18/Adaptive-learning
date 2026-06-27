"""
Knowledge Graph — NCERT-aligned topic taxonomy with prerequisite edges.
"""
from dataclasses import dataclass, field
from typing import List, Dict, Tuple
import math

@dataclass
class KGNode:
    id: str
    label: str
    subject: str
    class_level: int
    difficulty: int           # 1-5
    bloom_level: str
    prerequisites: List[str] = field(default_factory=list)
    description: str = ""

NODES: List[KGNode] = [
    # Arithmetic
    KGNode("nat_numbers",  "Natural Numbers",         "Mathematics", 6, 1, "Remember",  [],                         "Counting numbers 1,2,3…"),
    KGNode("integers",     "Integers",                "Mathematics", 6, 1, "Understand", ["nat_numbers"],            "Positive and negative whole numbers"),
    KGNode("fractions",    "Fractions",               "Mathematics", 6, 2, "Understand", ["nat_numbers"],            "Parts of a whole"),
    KGNode("decimals",     "Decimals",                "Mathematics", 6, 2, "Apply",      ["fractions"],              "Decimal representation"),
    KGNode("ratio_prop",   "Ratio & Proportion",      "Mathematics", 7, 2, "Apply",      ["fractions","decimals"],   "Comparing quantities"),
    KGNode("percent",      "Percentages",             "Mathematics", 7, 2, "Apply",      ["ratio_prop"],             "Per hundred comparison"),
    KGNode("profit_loss",  "Profit & Loss",           "Mathematics", 7, 3, "Apply",      ["percent"],                "Commercial arithmetic"),
    KGNode("si_ci",        "Simple & Compound Interest","Mathematics",8,3, "Apply",      ["percent","profit_loss"],  "Interest calculations"),
    # Algebra
    KGNode("variables",    "Variables & Expressions", "Mathematics", 6, 2, "Understand", ["nat_numbers"],            "Symbolic representation"),
    KGNode("linear_eq1",   "Linear Equations (1-var)","Mathematics", 7, 2, "Apply",      ["variables","integers"],   "ax + b = c"),
    KGNode("linear_eq2",   "Linear Equations (2-var)","Mathematics", 9, 3, "Apply",      ["linear_eq1"],             "System of two equations"),
    KGNode("polynomials",  "Polynomials",             "Mathematics", 9, 3, "Understand", ["variables","linear_eq1"], "Degree, coefficients, ops"),
    KGNode("quad_eq",      "Quadratic Equations",     "Mathematics",10, 4, "Apply",      ["polynomials","linear_eq2"],"ax²+bx+c=0, discriminant"),
    KGNode("arith_prog",   "Arithmetic Progressions", "Mathematics",10, 3, "Apply",      ["linear_eq1"],             "AP: nth term, sum formulas"),
    KGNode("sequences",    "Sequences & Series",      "Mathematics",11, 4, "Analyse",    ["arith_prog"],             "GP, special series"),
    # Geometry
    KGNode("basic_geom",   "Basic Geometry",          "Mathematics", 6, 1, "Remember",   [],                         "Points, lines, angles"),
    KGNode("triangles",    "Triangles",               "Mathematics", 7, 2, "Understand", ["basic_geom"],             "Properties, congruence"),
    KGNode("quad_shapes",  "Quadrilaterals",          "Mathematics", 8, 2, "Understand", ["triangles"],              "Parallelogram, rhombus"),
    KGNode("circles",      "Circles",                 "Mathematics", 9, 3, "Apply",      ["triangles"],              "Chord, arc, tangent"),
    KGNode("coord_geom",   "Coordinate Geometry",     "Mathematics",10, 3, "Apply",      ["linear_eq2","basic_geom"],"Distance, section formulas"),
    KGNode("vectors",      "Vectors",                 "Mathematics",11, 4, "Apply",      ["coord_geom"],             "Vector algebra"),
    KGNode("3d_geom",      "3D Geometry",             "Mathematics",12, 5, "Analyse",    ["vectors","coord_geom"],   "Direction cosines, planes"),
    # Trigonometry
    KGNode("trig_intro",   "Trigonometry (Intro)",    "Mathematics", 9, 3, "Understand", ["triangles"],              "sin, cos, tan basics"),
    KGNode("trig_id",      "Trigonometric Identities","Mathematics",10, 3, "Apply",      ["trig_intro"],             "Pythagorean identities"),
    KGNode("trig_eq",      "Trigonometric Equations", "Mathematics",11, 4, "Apply",      ["trig_id"],                "General solutions"),
    KGNode("inverse_trig", "Inverse Trigonometry",    "Mathematics",12, 4, "Apply",      ["trig_eq"],                "arcsin, arccos, arctan"),
    # Mensuration
    KGNode("perimeter",    "Perimeter & Area",        "Mathematics", 6, 2, "Apply",      ["basic_geom","fractions"], "2D shapes"),
    KGNode("surface_area", "Surface Area & Volume",   "Mathematics", 9, 3, "Apply",      ["perimeter","quad_shapes"],"3D solids"),
    # Statistics & Probability
    KGNode("data_handling","Data Handling",           "Mathematics", 6, 1, "Remember",   ["nat_numbers"],            "Bar graphs, pie charts"),
    KGNode("statistics",   "Statistics",              "Mathematics", 9, 3, "Analyse",    ["data_handling","percent"],"Mean, median, mode, SD"),
    KGNode("probability",  "Probability",             "Mathematics",10, 3, "Analyse",    ["statistics"],             "Classical probability"),
    KGNode("distributions","Probability Distributions","Mathematics",12,5, "Evaluate",   ["probability"],            "Binomial, normal"),
    # Calculus
    KGNode("limits",       "Limits & Continuity",     "Mathematics",11, 4, "Understand", ["sequences","polynomials"],"Limit theorems"),
    KGNode("derivatives",  "Derivatives",             "Mathematics",11, 4, "Apply",      ["limits","trig_id"],       "Chain, product rule"),
    KGNode("applications_diff","Applications of Derivatives","Mathematics",12,5,"Apply", ["derivatives"],            "Maxima, minima"),
    KGNode("integrals",    "Integrals",               "Mathematics",12, 5, "Apply",      ["derivatives"],            "Definite & indefinite"),
    KGNode("diff_eq",      "Differential Equations",  "Mathematics",12, 5, "Analyse",    ["integrals"],              "Order, degree, solutions"),
    # Physics
    KGNode("motion",       "Motion & Kinematics",     "Physics",     9, 3, "Apply",      ["derivatives"],            "Velocity, acceleration"),
    KGNode("forces",       "Laws of Motion",          "Physics",     9, 3, "Apply",      ["motion"],                 "Newton's laws"),
    KGNode("energy",       "Work, Energy & Power",    "Physics",    10, 3, "Apply",      ["forces"],                 "Conservation laws"),
    KGNode("waves",        "Waves & Oscillations",    "Physics",    11, 4, "Apply",      ["trig_id","energy"],       "SHM, wave equation"),
    KGNode("electrostatics","Electrostatics",         "Physics",    12, 4, "Analyse",    ["vectors","forces"],       "Coulomb, Gauss law"),
    KGNode("magnetism",    "Magnetism",               "Physics",    12, 4, "Analyse",    ["electrostatics"],         "Biot-Savart, Faraday"),
]

NODE_MAP: Dict[str, KGNode] = {n.id: n for n in NODES}

EDGES: List[Tuple[str, str]] = []
for node in NODES:
    for prereq in node.prerequisites:
        if prereq in NODE_MAP:
            EDGES.append((prereq, node.id))


def get_available_topics(mastery: Dict[str, float], threshold: float = 0.25) -> List[str]:
    available = []
    for node in NODES:
        if not node.prerequisites:
            available.append(node.id)
            continue
        if all(mastery.get(p, 0.0) >= threshold for p in node.prerequisites):
            available.append(node.id)
    return available


def get_frontier_topics(mastery: Dict[str, float],
                        mastered_threshold: float = 0.85,
                        available_threshold: float = 0.25) -> List[str]:
    available = get_available_topics(mastery, available_threshold)
    return [tid for tid in available if mastery.get(tid, 0.0) < mastered_threshold]


def get_subject_breakdown(mastery: Dict[str, float]) -> Dict[str, float]:
    subjects: Dict[str, List[float]] = {}
    for node in NODES:
        subjects.setdefault(node.subject, []).append(mastery.get(node.id, 0.0))
    return {s: sum(v)/len(v) for s, v in subjects.items()}


def graph_distance(source: str, target: str) -> float:
    if source == target:
        return 0
    visited = {source}
    queue = [(source, 0)]
    while queue:
        curr, dist = queue.pop(0)
        for s, t in EDGES:
            nxt = t if s == curr else (s if t == curr else None)
            if nxt and nxt not in visited:
                if nxt == target:
                    return dist + 1
                visited.add(nxt)
                queue.append((nxt, dist + 1))
    return float("inf")
