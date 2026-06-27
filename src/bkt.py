"""
Bayesian Knowledge Tracing (BKT) + Question Bank
"""
import random
from typing import Dict, List, Optional
from dataclasses import dataclass, field

DIFFICULTY_BKT = {
    1: dict(p_init=0.20, p_learn=0.30, p_guess=0.30, p_slip=0.08),
    2: dict(p_init=0.15, p_learn=0.22, p_guess=0.25, p_slip=0.10),
    3: dict(p_init=0.10, p_learn=0.18, p_guess=0.22, p_slip=0.12),
    4: dict(p_init=0.06, p_learn=0.14, p_guess=0.18, p_slip=0.14),
    5: dict(p_init=0.04, p_learn=0.10, p_guess=0.15, p_slip=0.16),
}

@dataclass
class BKTState:
    topic_id: str
    p_mastery: float
    attempts: int = 0
    correct: int = 0
    history: List[bool] = field(default_factory=list)


def bkt_update(state: BKTState, correct: bool, difficulty: int = 3) -> BKTState:
    params = DIFFICULTY_BKT.get(difficulty, DIFFICULTY_BKT[3])
    pL, pg, ps, pl = state.p_mastery, params["p_guess"], params["p_slip"], params["p_learn"]
    p_obs_m   = 1 - ps if correct else ps
    p_obs_nm  = pg     if correct else 1 - pg
    num       = p_obs_m * pL
    den       = num + p_obs_nm * (1 - pL)
    p_post    = num / (den + 1e-9)
    p_new     = max(0.0, min(1.0, p_post + (1 - p_post) * pl))
    return BKTState(state.topic_id, p_new, state.attempts+1,
                    state.correct+(1 if correct else 0), state.history+[correct])


def initialise_mastery(node_ids: List[str]) -> Dict[str, BKTState]:
    return {tid: BKTState(tid, DIFFICULTY_BKT[3]["p_init"]) for tid in node_ids}


def mastery_dict(states: Dict[str, BKTState]) -> Dict[str, float]:
    return {tid: s.p_mastery for tid, s in states.items()}


@dataclass
class Question:
    id: str
    topic_id: str
    text: str
    options: List[str]
    correct_idx: int
    difficulty: int
    explanation: str
    bloom_level: str


QUESTION_BANK: List[Question] = [
    # Natural Numbers
    Question("q_nat_1","nat_numbers","What is the smallest natural number?",
             ["0","1","-1","0.5"],1,1,"Natural numbers start from 1. Zero is a whole number but not a natural number.","Remember"),
    Question("q_nat_2","nat_numbers","Which of these is NOT a natural number?",
             ["7","13","0","100"],2,1,"Natural numbers are positive integers starting from 1. Zero is excluded.","Remember"),
    Question("q_nat_3","nat_numbers","What is the sum of the first 5 natural numbers?",
             ["10","15","12","20"],1,1,"1+2+3+4+5 = 15.","Apply"),
    # Integers
    Question("q_int_1","integers","What is −5 + (−3)?",
             ["8","−8","2","−2"],1,1,"Adding two negatives: add absolute values, keep negative sign: −8.","Understand"),
    Question("q_int_2","integers","Which integer is 4 steps LEFT of −2 on the number line?",
             ["−6","6","2","−4"],0,2,"Moving left means subtracting: −2 − 4 = −6.","Apply"),
    Question("q_int_3","integers","What is (−3) × (−4)?",
             ["−12","12","−7","7"],1,2,"Negative × Negative = Positive: 3×4=12.","Understand"),
    # Fractions
    Question("q_frac_1","fractions","What is ¾ + ⅔?",
             ["5/7","17/12","1/6","5/6"],1,2,"LCD=12: 9/12 + 8/12 = 17/12.","Apply"),
    Question("q_frac_2","fractions","Which fraction is greater: 5/8 or 7/12?",
             ["5/8","7/12","Equal","Cannot determine"],0,2,"Convert: 5/8=15/24, 7/12=14/24. So 5/8 > 7/12.","Analyse"),
    Question("q_frac_3","fractions","What is ½ × ⅔?",
             ["1/3","2/5","3/4","1/6"],0,1,"Multiply numerators and denominators: (1×2)/(2×3) = 2/6 = 1/3.","Apply"),
    # Decimals
    Question("q_dec_1","decimals","What is 3.14 × 10?",
             ["31.4","0.314","314","3.14"],0,1,"Multiplying by 10 shifts decimal one place right: 31.4.","Apply"),
    Question("q_dec_2","decimals","What is 0.5 + 0.75?",
             ["1.0","1.25","1.5","0.125"],1,1,"0.50 + 0.75 = 1.25.","Apply"),
    # Ratio & Proportion
    Question("q_rp_1","ratio_prop","If 4 pens cost ₹20, how much do 7 pens cost?",
             ["₹28","₹35","₹40","₹30"],1,2,"Unit price = ₹5. So 7 × ₹5 = ₹35.","Apply"),
    Question("q_rp_2","ratio_prop","Simplify the ratio 18:24.",
             ["3:4","6:8","9:12","2:3"],0,2,"HCF(18,24)=6. 18÷6 : 24÷6 = 3:4.","Apply"),
    # Percentages
    Question("q_pct_1","percent","What is 15% of 240?",
             ["24","36","48","30"],1,2,"15/100 × 240 = 36.","Apply"),
    Question("q_pct_2","percent","A price increases from ₹500 to ₹600. What is the % increase?",
             ["10%","15%","20%","25%"],2,2,"(100/500)×100 = 20%.","Apply"),
    Question("q_pct_3","percent","What is 8% of 350?",
             ["28","35","21","42"],0,2,"8/100 × 350 = 28.","Apply"),
    # Profit & Loss
    Question("q_pl_1","profit_loss","An item bought for ₹200 is sold for ₹250. What is the profit %?",
             ["20%","25%","30%","15%"],1,3,"Profit=₹50. Profit%=(50/200)×100=25%.","Apply"),
    Question("q_pl_2","profit_loss","If cost price=₹400 and loss=10%, find selling price.",
             ["₹360","₹440","₹380","₹350"],0,3,"SP = CP×(1−loss%) = 400×0.9 = ₹360.","Apply"),
    # SI & CI
    Question("q_si_1","si_ci","Simple interest on ₹1000 at 5% per annum for 3 years?",
             ["₹100","₹150","₹200","₹175"],1,3,"SI = PRT/100 = 1000×5×3/100 = ₹150.","Apply"),
    Question("q_ci_1","si_ci","Compound interest on ₹1000 at 10% for 2 years (annual)?",
             ["₹200","₹210","₹220","₹190"],1,3,"A=1000×(1.1)²=1210. CI=₹210.","Apply"),
    # Variables
    Question("q_var_1","variables","If x=3, what is 2x+5?",
             ["11","10","8","13"],0,2,"2(3)+5=6+5=11.","Apply"),
    Question("q_var_2","variables","Simplify: 3a + 2b − a + 4b",
             ["2a+6b","4a+2b","3a+6b","2a+2b"],0,2,"Collect like terms: (3a−a)+(2b+4b)=2a+6b.","Understand"),
    # Linear Equations 1-var
    Question("q_le1_1","linear_eq1","Solve: 2x + 6 = 14",
             ["x=2","x=4","x=10","x=6"],1,2,"2x=8, x=4.","Apply"),
    Question("q_le1_2","linear_eq1","Solve: 3x − 7 = 2",
             ["x=1","x=2","x=3","x=5"],2,2,"3x=9, x=3.","Apply"),
    Question("q_le1_3","linear_eq1","If 5(x−2)=15, find x.",
             ["x=3","x=5","x=7","x=4"],1,3,"5x−10=15, 5x=25, x=5.","Apply"),
    # Linear Equations 2-var
    Question("q_le2_1","linear_eq2","Solve: x+y=10 and x−y=4",
             ["(7,3)","(8,2)","(6,4)","(5,5)"],0,3,"Add: 2x=14→x=7. Then y=3.","Apply"),
    Question("q_le2_2","linear_eq2","If 2x+3y=12 and x=3, find y.",
             ["y=1","y=2","y=3","y=4"],1,3,"2(3)+3y=12→3y=6→y=2.","Apply"),
    # Polynomials
    Question("q_poly_1","polynomials","What is the degree of 4x³ − 2x² + x − 1?",
             ["1","2","3","4"],2,3,"Highest power of x is 3.","Remember"),
    Question("q_poly_2","polynomials","If p(x)=x²−5x+6, find p(2).",
             ["0","2","4","−2"],0,3,"p(2)=4−10+6=0. x=2 is a root.","Apply"),
    Question("q_poly_3","polynomials","Factorise: x²−9",
             ["(x−3)(x+3)","(x−9)(x+1)","(x+3)²","(x−3)²"],0,3,"Difference of squares: (x−3)(x+3).","Apply"),
    # Quadratic Equations
    Question("q_quad_1","quad_eq","Discriminant of x²−5x+6=0 is:",
             ["1","49","7","−1"],0,4,"D=b²−4ac=25−24=1.","Apply"),
    Question("q_quad_2","quad_eq","Roots of x²−5x+6=0 are:",
             ["2 and 3","1 and 6","−2 and −3","2 and −3"],0,4,"Factor: (x−2)(x−3)=0.","Apply"),
    Question("q_quad_3","quad_eq","For equal roots, discriminant must be:",
             ["Positive","Negative","Zero","Any value"],2,3,"Equal roots ⟺ D=0.","Understand"),
    Question("q_quad_4","quad_eq","Sum of roots of 2x²−7x+3=0?",
             ["7/2","3/2","7","3"],0,4,"Sum = −b/a = 7/2.","Apply"),
    # AP
    Question("q_ap_1","arith_prog","10th term of AP: 3,7,11,15,…?",
             ["39","41","43","45"],0,3,"aₙ=3+(9×4)=39.","Apply"),
    Question("q_ap_2","arith_prog","Sum of first 20 terms of AP: 2,4,6,…?",
             ["380","400","420","440"],2,3,"S₂₀=10(4+38)=420.","Apply"),
    # Basic Geometry
    Question("q_geom_1","basic_geom","Vertically opposite angles are:",
             ["Supplementary","Complementary","Equal","Unrelated"],2,1,"Vertically opposite angles are always equal.","Remember"),
    Question("q_geom_2","basic_geom","Angles on a straight line sum to:",
             ["90°","180°","270°","360°"],1,1,"Angles on a straight line = 180° (linear pair).","Remember"),
    # Triangles
    Question("q_tri_1","triangles","In a right triangle with legs 3cm and 4cm, hypotenuse=?",
             ["5cm","6cm","7cm","8cm"],0,2,"Pythagoras: √(9+16)=5cm.","Apply"),
    Question("q_tri_2","triangles","Sum of angles of a triangle?",
             ["90°","180°","270°","360°"],1,1,"Angle sum property = 180°.","Remember"),
    Question("q_tri_3","triangles","An equilateral triangle has each angle equal to:",
             ["45°","60°","90°","30°"],1,1,"180°÷3=60°.","Understand"),
    # Circles
    Question("q_circ_1","circles","Central angle = ___× inscribed angle (same arc):",
             ["Half","Equal","Double","Four times"],2,3,"Central angle theorem.","Understand"),
    Question("q_circ_2","circles","A tangent to a circle is ___ to the radius at point of contact:",
             ["Parallel","Perpendicular","Equal","Unrelated"],1,3,"Tangent-radius theorem.","Remember"),
    # Trigonometry
    Question("q_trig_1","trig_intro","sin θ = opposite / ?",
             ["Adjacent","Hypotenuse","Base","Perpendicular"],1,3,"SOH-CAH-TOA: sin = opp/hyp.","Remember"),
    Question("q_trig_2","trig_intro","If sin30°=0.5, what is cos60°?",
             ["0.5","√3/2","1","0"],0,3,"cos60°=sin30°=0.5 (complementary).","Understand"),
    Question("q_trig_3","trig_intro","tan45°=?",
             ["0","0.5","1","√2"],2,2,"tan45°=sin45°/cos45°=1.","Remember"),
    # Trig Identities
    Question("q_trigid_1","trig_id","sin²θ + cos²θ = ?",
             ["0","2","1","sin2θ"],2,3,"Fundamental Pythagorean identity.","Remember"),
    Question("q_trigid_2","trig_id","1 + tan²θ = ?",
             ["sin²θ","cos²θ","sec²θ","cosec²θ"],2,3,"Derived from sin²+cos²=1, divide by cos².","Understand"),
    # Perimeter & Area
    Question("q_per_1","perimeter","Area of a rectangle with length 8cm and width 5cm?",
             ["26cm²","40cm²","13cm","80cm²"],1,2,"Area = l × w = 8×5 = 40cm².","Apply"),
    Question("q_per_2","perimeter","Circumference of a circle with radius 7cm? (π≈22/7)",
             ["44cm","22cm","154cm","88cm"],0,2,"C=2πr=2×(22/7)×7=44cm.","Apply"),
    # Statistics
    Question("q_stat_1","statistics","Mean of {2,4,6,8,10}?",
             ["4","5","6","7"],2,2,"Sum=30, Count=5. Mean=6.","Apply"),
    Question("q_stat_2","statistics","Median of {3,7,1,9,5} (sorted)?",
             ["3","5","7","9"],1,3,"Sorted: 1,3,5,7,9. Middle=5.","Apply"),
    Question("q_stat_3","statistics","Mode of {2,3,3,4,5,3,2}?",
             ["2","3","4","5"],1,2,"3 appears 3 times — highest frequency.","Apply"),
    # Probability
    Question("q_prob_1","probability","A fair die is rolled. P(even number)?",
             ["1/3","1/2","2/3","1/6"],1,3,"Even: {2,4,6}=3 out of 6. P=1/2.","Apply"),
    Question("q_prob_2","probability","Two coins flipped. P(both heads)?",
             ["1/4","1/2","1/3","3/4"],0,3,"Sample space: {HH,HT,TH,TT}. P(HH)=1/4.","Apply"),
    Question("q_prob_3","probability","P(drawing an ace from 52 cards)?",
             ["1/13","1/4","1/52","4/13"],0,3,"4 aces in 52 cards: 4/52=1/13.","Apply"),
    # Limits
    Question("q_lim_1","limits","lim(x→2) of (x²−4)/(x−2)?",
             ["0","2","4","Undefined"],2,4,"Factor: (x+2)(x−2)/(x−2)=x+2→4.","Apply"),
    Question("q_lim_2","limits","lim(x→0) of sin(x)/x?",
             ["0","∞","1","Undefined"],2,4,"Standard limit: lim sin(x)/x = 1.","Remember"),
    # Derivatives
    Question("q_deriv_1","derivatives","d/dx(x³)?",
             ["x²","3x²","3x","x⁴/4"],1,4,"Power rule: nxⁿ⁻¹ = 3x².","Apply"),
    Question("q_deriv_2","derivatives","d/dx(sin x)?",
             ["cos x","−cos x","−sin x","sec x"],0,4,"Standard derivative of sin x = cos x.","Remember"),
    Question("q_deriv_3","derivatives","d/dx(eˣ)?",
             ["xeˣ","eˣ","eˣ⁻¹","1/eˣ"],1,4,"Derivative of eˣ is eˣ.","Remember"),
    # Coordinate Geometry
    Question("q_cg_1","coord_geom","Distance between (0,0) and (3,4)?",
             ["3","4","5","7"],2,3,"√(3²+4²)=√25=5.","Apply"),
    Question("q_cg_2","coord_geom","Midpoint of (2,4) and (6,8)?",
             ["(4,6)","(3,5)","(8,12)","(2,4)"],0,3,"((2+6)/2,(4+8)/2)=(4,6).","Apply"),
    # Vectors
    Question("q_vec_1","vectors","If |a|=3 and |b|=4 perpendicular, |a+b|?",
             ["7","5","1","12"],1,4,"|a+b|²=9+16=25→5.","Apply"),
    # Motion
    Question("q_mot_1","motion","Body at 10m/s accelerates at 2m/s². Speed after 5s?",
             ["15m/s","20m/s","25m/s","12m/s"],1,3,"v=u+at=10+10=20m/s.","Apply"),
    Question("q_mot_2","motion","Distance covered by a body at constant 5m/s in 10s?",
             ["2m","50m","15m","500m"],1,2,"d=v×t=5×10=50m.","Apply"),
    # Forces
    Question("q_force_1","forces","Newton's 2nd law: F=?",
             ["mv","ma","mv²","m/a"],1,3,"Force = mass × acceleration.","Remember"),
    # Energy
    Question("q_energy_1","energy","Kinetic energy of 2kg mass at 3m/s?",
             ["6J","9J","12J","3J"],1,3,"KE=½mv²=½×2×9=9J.","Apply"),
]

QB_MAP: Dict[str, List[Question]] = {}
for q in QUESTION_BANK:
    QB_MAP.setdefault(q.topic_id, []).append(q)


def get_questions_for_topic(topic_id: str, difficulty: Optional[int] = None) -> List[Question]:
    qs = QB_MAP.get(topic_id, [])
    if difficulty is not None:
        filtered = [q for q in qs if q.difficulty == difficulty]
        if filtered:
            return filtered
    return qs
