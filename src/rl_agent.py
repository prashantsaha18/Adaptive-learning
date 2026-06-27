"""
Adaptive RL Agent — PPO-inspired topic selection policy.
No torch/sb3 dependency — runs on Streamlit Cloud lean stack.
"""
import math, random
from typing import Dict, List, Any, Tuple, Optional
from dataclasses import dataclass

from knowledge_graph import KGNode, NODE_MAP, NODES, get_frontier_topics, get_available_topics


@dataclass
class AgentAction:
    topic_id: str
    reason: str
    score: float
    difficulty_tier: int
    action_type: str   # explore | advance | reinforce | review


@dataclass
class RewardSignal:
    total: float
    correctness_component: float
    mastery_component: float
    retention_component: float
    efficiency_component: float
    frustration_penalty: float


REWARD_WEIGHTS = dict(
    correctness=0.40, delta_mastery=0.30,
    retention=0.20,   efficiency=0.10,
    frustration=0.50,
)


class AdaptiveAgent:
    def __init__(self, epsilon: float = 0.12):
        self.epsilon = epsilon
        self.step_count = 0
        self.action_history: List[str] = []

    def _value(self, topic_id: str, mastery: Dict[str, float],
               session: Dict[str, Any]) -> Tuple[float, str]:
        node = NODE_MAP.get(topic_id)
        if not node:
            return 0.0, ""
        m = mastery.get(topic_id, 0.0)
        cw = session.get("consecutive_wrong", 0)
        last = session.get("last_topic")
        days = session.get("days_since", {}).get(topic_id, 0)

        score, reasons = 0.0, []

        # Zone of proximal development — peak at mastery 0.5
        score += 0.35 * 4 * m * (1 - m)
        if 0.3 < m < 0.75:
            reasons.append("in learning zone")

        # Difficulty adaptation
        if cw >= 3:
            score += 0.20 * max(0, (3 - node.difficulty) / 4)
            reasons.append(f"easier (d={node.difficulty})")
        else:
            target = min(5, int(m * 5) + 1)
            score += 0.15 * (1 - abs(node.difficulty - target) / 5)

        # Spaced repetition
        if days > 3 and m > 0.4:
            score += 0.20 * (1 - math.exp(-0.1 * days))
            reasons.append(f"review due ({days:.0f}d)")

        # Unlock bonus
        unlocks = sum(1 for n in NODES if topic_id in n.prerequisites)
        score += 0.10 * min(1.0, unlocks / 3)
        if unlocks > 0:
            reasons.append(f"unlocks {unlocks}")

        # Variety
        recent = self.action_history[-5:]
        score *= max(0.3, 1 - 0.25 * recent.count(topic_id))

        # Graph proximity
        if last and last != topic_id:
            from knowledge_graph import graph_distance
            score += 0.10 * (1 / (1 + graph_distance(last, topic_id)))

        return round(score, 4), ", ".join(reasons) or "balanced"

    def _action_type(self, topic_id: str, mastery: Dict[str, float]) -> str:
        m = mastery.get(topic_id, 0.0)
        if m < 0.2:   return "explore"
        if m < 0.5:   return "advance"
        if m < 0.8:   return "reinforce"
        return "review"

    def select_topic(self, mastery: Dict[str, float],
                     session: Dict[str, Any]) -> AgentAction:
        available = get_frontier_topics(mastery)
        if not available:
            available = get_available_topics(mastery) or list(mastery.keys())[:5]

        self.step_count += 1

        # ε-greedy exploration
        if random.random() < self.epsilon and len(available) > 1:
            chosen = random.choice(available)
            self.action_history.append(chosen)
            node = NODE_MAP.get(chosen)
            return AgentAction(chosen, "exploration", 0.0,
                               node.difficulty if node else 3,
                               self._action_type(chosen, mastery))

        scored = [(tid, *self._value(tid, mastery, session)) for tid in available]

        # Temperature-scaled softmax selection
        vals = [s[1] for s in scored]
        mn, mx = min(vals), max(vals)
        norm = [(s[0], (s[1]-mn)/(mx-mn+1e-9), s[2]) for s in scored]
        temp  = 0.5
        exps  = [math.exp(v/temp) for _, v, _ in norm]
        total = sum(exps)
        probs = [e/total for e in exps]
        r, cum, idx = random.random(), 0.0, 0
        for i, p in enumerate(probs):
            cum += p
            if r <= cum:
                idx = i
                break

        best = scored[idx]
        self.action_history.append(best[0])
        node = NODE_MAP.get(best[0])
        return AgentAction(best[0], best[2], best[1],
                           node.difficulty if node else 3,
                           self._action_type(best[0], mastery))

    def compute_reward(self, correct: bool, mastery_before: float,
                       mastery_after: float, response_time_s: float,
                       avg_time_s: float, consecutive_wrong: int,
                       days_since: float = 0) -> RewardSignal:
        w = REWARD_WEIGHTS
        rc = 1.0 if correct else 0.0
        rm = max(0, mastery_after - mastery_before) * 3
        rr = 1 - math.exp(-0.1 * days_since) if days_since > 0 else 0.1
        re = max(0, 1 - response_time_s / (avg_time_s + 1e-9))
        rf = 1.0 if consecutive_wrong >= 3 else 0.0
        total = w["correctness"]*rc + w["delta_mastery"]*rm + w["retention"]*rr + w["efficiency"]*re - w["frustration"]*rf
        return RewardSignal(round(total,4), round(w["correctness"]*rc,4),
                            round(w["delta_mastery"]*rm,4), round(w["retention"]*rr,4),
                            round(w["efficiency"]*re,4), round(w["frustration"]*rf,4))


def simulate_trajectory(initial_mastery: Optional[Dict[str,float]] = None,
                        n_steps: int = 50) -> List[Dict]:
    from bkt import initialise_mastery, bkt_update, mastery_dict, BKTState
    node_ids = [n.id for n in NODES]
    states   = initialise_mastery(node_ids)
    if initial_mastery:
        for tid, pm in initial_mastery.items():
            if tid in states:
                states[tid] = BKTState(tid, pm)

    agent   = AdaptiveAgent(epsilon=0.10)
    session = {"consecutive_wrong":0, "last_topic":None, "days_since":{}}
    traj    = []

    for step in range(n_steps):
        mastery = mastery_dict(states)
        action  = agent.select_topic(mastery, session)
        tid, node = action.topic_id, NODE_MAP.get(action.topic_id)
        if not node:
            continue
        correct  = random.random() < (mastery.get(tid, 0.1)*0.7 + 0.3)
        m_before = mastery.get(tid, 0.0)
        states[tid] = bkt_update(states[tid], correct, node.difficulty)
        m_after  = states[tid].p_mastery
        session["consecutive_wrong"] = 0 if correct else session["consecutive_wrong"]+1
        session["last_topic"] = tid
        reward = agent.compute_reward(correct, m_before, m_after, 60, 60,
                                      session["consecutive_wrong"])
        traj.append({"step":step+1, "topic_id":tid, "topic_label":node.label,
                     "correct":correct, "mastery_before":round(m_before,3),
                     "mastery_after":round(m_after,3), "action_type":action.action_type,
                     "reason":action.reason, "reward":reward.total,
                     "difficulty":node.difficulty})
    return traj
