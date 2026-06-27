"""
AdaptLearn v3 — Full-featured adaptive learning platform.
New: XP/Levels, Achievements, Daily Challenge, Study Plan, Hints, Topic Explainer, Heatmap.
"""
import sys, os, time, random, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

st.set_page_config(page_title="AdaptLearn", page_icon="🧠",
                   layout="wide", initial_sidebar_state="expanded")

# ── FULL CSS ──────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&family=Inter:wght@300;400;500&family=JetBrains+Mono:wght@400;500&display=swap');
:root{
  --bg:#060B18;--surface:#0D1526;--card:#111D35;--cardhi:#162240;
  --border:#1E3058;--borderhi:#2C4880;--text:#E8EEF8;--muted:#6B82A8;--faint:#1A2A4A;
  --amber:#F5A623;--amber-dim:#3D2800;--amber-glow:rgba(245,166,35,.12);
  --teal:#00E5C3;--teal-dim:#003D34;--rose:#FF4D6D;--rose-dim:#3D0016;
  --purple:#A78BFA;--blue:#60A5FA;--green:#34D399;
  --font-d:'Space Grotesk',sans-serif;--font-b:'Inter',sans-serif;--font-m:'JetBrains Mono',monospace;
}
*,*::before,*::after{box-sizing:border-box}
html,body,[class*="css"]{font-family:var(--font-b)!important;background:var(--bg)!important;color:var(--text)!important}
.main .block-container{padding:0!important;max-width:100%!important;background:var(--bg)!important}
[data-testid="stMainBlockContainer"]{padding:2rem 2.5rem 3rem!important}
section[data-testid="stSidebar"]{background:var(--surface)!important;border-right:1px solid var(--border)!important}
section[data-testid="stSidebar"]>div:first-child{padding-top:0!important}
section[data-testid="stSidebar"] .block-container{padding:0 1rem 2rem!important}
[data-testid="metric-container"]{background:var(--card)!important;border:1px solid var(--border)!important;border-radius:10px!important;padding:14px!important}
[data-testid="metric-container"] label{color:var(--muted)!important;font-size:10px!important;font-family:var(--font-m)!important;text-transform:uppercase;letter-spacing:.1em}
[data-testid="metric-container"] [data-testid="stMetricValue"]{font-family:var(--font-d)!important;font-size:24px!important;font-weight:600!important;color:var(--text)!important}
.stButton>button{background:var(--card)!important;color:var(--text)!important;border:1px solid var(--borderhi)!important;border-radius:8px!important;font-family:var(--font-m)!important;font-size:12px!important;padding:10px 20px!important;transition:all .15s ease!important;letter-spacing:.03em}
.stButton>button:hover{background:var(--cardhi)!important;border-color:var(--amber)!important;color:var(--amber)!important}
.stTabs [data-baseweb="tab-list"]{gap:0;background:transparent;border-bottom:1px solid var(--border)!important;padding:0;margin-bottom:28px}
.stTabs [data-baseweb="tab"]{background:transparent!important;border:none!important;border-bottom:2px solid transparent!important;border-radius:0!important;color:var(--muted)!important;font-family:var(--font-m)!important;font-size:11px!important;text-transform:uppercase;letter-spacing:.08em;padding:12px 18px!important;margin-bottom:-1px!important}
.stTabs [aria-selected="true"]{background:transparent!important;color:var(--amber)!important;border-bottom:2px solid var(--amber)!important;font-weight:500!important}
.streamlit-expanderHeader{background:var(--card)!important;border:1px solid var(--border)!important;border-radius:8px!important;font-family:var(--font-m)!important;font-size:11px!important;color:var(--muted)!important}
.stSelectbox label,.stSlider label,.stRadio label,.stCheckbox label{color:var(--muted)!important;font-family:var(--font-m)!important;font-size:10px!important;text-transform:uppercase;letter-spacing:.08em}
::-webkit-scrollbar{width:4px;height:4px}
::-webkit-scrollbar-track{background:var(--bg)}
::-webkit-scrollbar-thumb{background:var(--border);border-radius:2px}
#MainMenu,footer,header{visibility:hidden}
[data-testid="stToolbar"]{display:none}

/* Component classes */
.eyebrow{font-family:var(--font-m);font-size:10px;text-transform:uppercase;letter-spacing:.15em;color:var(--muted);margin-bottom:14px;display:flex;align-items:center;gap:10px}
.eyebrow::after{content:'';flex:1;height:1px;background:var(--border)}
.badge{display:inline-block;font-family:var(--font-m);font-size:10px;padding:2px 8px;border-radius:4px;border:1px solid;margin-right:4px;letter-spacing:.04em}
.card{background:var(--card);border:1px solid var(--border);border-radius:12px;padding:20px 24px;margin-bottom:12px}
.card-hi{background:var(--cardhi);border:1px solid var(--borderhi);border-radius:12px;padding:20px 24px}
.kpi-grid{display:grid;gap:12px;margin-bottom:24px}
.kpi-grid-4{grid-template-columns:repeat(4,1fr)}
.kpi-grid-2{grid-template-columns:repeat(2,1fr)}
.kpi{background:var(--card);border:1px solid var(--border);border-radius:10px;padding:16px;text-align:center}
.kpi-val{font-family:var(--font-d);font-size:28px;font-weight:600}
.kpi-lbl{font-family:var(--font-m);font-size:10px;color:var(--muted);text-transform:uppercase;letter-spacing:.1em;margin-top:4px}
.kpi-sub{font-size:11px;margin-top:2px}

/* Question card */
.q-card{position:relative;background:var(--card);border:1px solid var(--border);border-radius:12px;padding:28px 32px;margin:20px 0;overflow:hidden}
.q-card::before{content:'';position:absolute;left:0;top:0;bottom:0;width:4px;border-radius:12px 0 0 12px}
.q-d1::before{background:var(--teal)}.q-d2::before{background:var(--blue)}.q-d3::before{background:var(--amber)}.q-d4::before{background:#F97316}.q-d5::before{background:var(--rose)}
.q-meta{font-family:var(--font-m);font-size:10px;color:var(--muted);text-transform:uppercase;letter-spacing:.12em;margin-bottom:14px}
.q-text{font-family:var(--font-d);font-size:18px;font-weight:400;color:var(--text);line-height:1.65}
.q-num{position:absolute;top:20px;right:24px;font-family:var(--font-m);font-size:32px;font-weight:700;color:var(--faint);line-height:1}

/* Answer options */
.opt{display:block;width:100%;background:var(--card);border:1px solid var(--border);border-radius:10px;padding:14px 18px;margin-bottom:10px;font-size:14px;color:var(--text);text-align:left;transition:all .15s}
.opt-lbl{display:inline-block;width:26px;height:26px;border:1px solid var(--borderhi);border-radius:6px;text-align:center;line-height:24px;font-family:var(--font-m);font-size:11px;color:var(--muted);margin-right:12px;vertical-align:middle}
.opt-correct{border-color:var(--teal)!important;background:var(--teal-dim)!important}.opt-correct .opt-lbl{border-color:var(--teal);color:var(--teal)}
.opt-wrong{border-color:var(--rose)!important;background:var(--rose-dim)!important}.opt-wrong .opt-lbl{border-color:var(--rose);color:var(--rose)}
.opt-neutral{opacity:.35}

/* Result cards */
.res{border-radius:10px;padding:18px 22px;margin:12px 0;border-left:4px solid}
.res-ok{background:var(--teal-dim);border-color:var(--teal);border:1px solid var(--teal);border-left:4px solid var(--teal)}
.res-err{background:var(--rose-dim);border-color:var(--rose);border:1px solid var(--rose);border-left:4px solid var(--rose)}
.res-hdr{font-family:var(--font-d);font-size:17px;font-weight:600;margin-bottom:8px}
.res-exp{font-size:13px;color:#B0C4DE;line-height:1.7}

/* Mastery ring */
.ring-wrap{background:var(--card);border:1px solid var(--border);border-radius:12px;padding:20px 16px;text-align:center}

/* XP bar */
.xp-bar-track{height:8px;background:var(--border);border-radius:4px;overflow:hidden;margin-top:6px}
.xp-bar-fill{height:100%;border-radius:4px;background:linear-gradient(90deg,var(--amber),#FF8C42);transition:width .6s ease}

/* Achievement badge */
.ach{display:flex;align-items:center;gap:12px;padding:10px 14px;border-radius:10px;border:1px solid;margin-bottom:8px}
.ach-icon{font-size:22px;width:36px;text-align:center}
.ach-name{font-family:var(--font-d);font-size:13px;font-weight:600}
.ach-desc{font-size:11px;color:var(--muted);margin-top:2px}
.ach-xp{font-family:var(--font-m);font-size:10px;margin-left:auto;padding:2px 8px;border-radius:12px;white-space:nowrap}

/* Daily challenge timer */
.timer{font-family:var(--font-m);font-size:40px;font-weight:700;text-align:center;letter-spacing:.05em}
.timer-warn{color:var(--rose)}
.timer-ok{color:var(--teal)}

/* Study plan */
.day-card{background:var(--card);border:1px solid var(--border);border-radius:10px;padding:14px 18px;margin-bottom:10px;border-left:4px solid}
.day-high{border-left-color:var(--rose)}
.day-med{border-left-color:var(--amber)}
.day-low{border-left-color:var(--teal)}

/* Hint box */
.hint-box{background:#1A2540;border:1px solid #2C4880;border-radius:8px;padding:14px 18px;margin:10px 0;font-size:13px;color:#B0C4DE}

/* Topic explainer */
.explainer{background:var(--surface);border:1px solid var(--border);border-radius:10px;padding:20px}
.formula-box{background:var(--bg);border:1px solid var(--borderhi);border-radius:6px;padding:12px 16px;font-family:var(--font-m);font-size:14px;color:var(--amber);margin:12px 0}

/* Prereq chain */
.prereq-chain{display:flex;align-items:center;flex-wrap:wrap;gap:6px;margin-bottom:20px;font-family:var(--font-m);font-size:11px}
.pchip{padding:3px 10px;border-radius:20px;border:1px solid var(--border);color:var(--muted)}
.pchip-curr{border-color:var(--amber);color:var(--amber);background:var(--amber-glow)}

/* Progress bars */
.prog-row{margin-bottom:12px}
.prog-hdr{display:flex;justify-content:space-between;font-size:12px;margin-bottom:5px}
.prog-track{height:6px;background:var(--border);border-radius:3px;overflow:hidden}
.prog-fill{height:100%;border-radius:3px;transition:width .6s ease}

/* Stat sidebar pills */
.stat-row{display:flex;gap:8px;margin-bottom:8px}
.spill{flex:1;background:var(--card);border:1px solid var(--border);border-radius:8px;padding:10px;text-align:center}
.spill-v{font-family:var(--font-d);font-size:20px;font-weight:600;color:var(--text)}
.spill-l{font-family:var(--font-m);font-size:9px;color:var(--muted);text-transform:uppercase;letter-spacing:.1em;margin-top:2px}

/* Reward panel */
.rw-panel{background:var(--card);border:1px solid var(--border);border-radius:10px;padding:14px;margin-top:10px}
.rw-row{display:flex;justify-content:space-between;align-items:center;padding:4px 0;border-bottom:1px solid var(--faint);font-family:var(--font-m);font-size:11px}
.rw-row:last-child{border-bottom:none}
.rw-k{color:var(--muted)}.rw-pos{color:var(--teal)}.rw-neg{color:var(--rose)}

/* Notification toast */
.toast{position:fixed;top:80px;right:24px;z-index:9999;min-width:260px;padding:14px 18px;
  border-radius:10px;font-family:var(--font-d);font-size:14px;font-weight:500;
  box-shadow:0 8px 32px rgba(0,0,0,.4);animation:slideIn .3s ease}
@keyframes slideIn{from{transform:translateX(110%);opacity:0}to{transform:translateX(0);opacity:1}}
@keyframes fadeup{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:translateY(0)}}
.fadeup{animation:fadeup .3s ease}

/* Log rows */
.log-row{display:flex;align-items:center;gap:10px;padding:7px 0;border-bottom:1px solid var(--faint);font-size:12px}
.log-row:last-child{border-bottom:none}

/* Heatmap cell */
.hm-cell{width:14px;height:14px;border-radius:3px;display:inline-block;margin:1px}

/* Sidebar logo */
.sb-logo{padding:24px 16px 20px;border-bottom:1px solid var(--border);margin-bottom:20px}

/* Agent panel */
.agent-panel{background:var(--card);border:1px solid var(--border);border-radius:10px;padding:14px;margin-top:10px}
.agent-pill{display:inline-block;font-family:var(--font-m);font-size:10px;padding:3px 10px;border-radius:20px;border:1px solid;text-transform:uppercase;letter-spacing:.06em}
</style>
""", unsafe_allow_html=True)

# ── Imports ───────────────────────────────────────────────────────────────────
from knowledge_graph import NODES, NODE_MAP, get_frontier_topics, get_subject_breakdown, get_available_topics
from bkt import BKTState, initialise_mastery, bkt_update, mastery_dict, QUESTION_BANK, QB_MAP, get_questions_for_topic
from rl_agent import AdaptiveAgent, simulate_trajectory
from graph_viz import get_graph_stats, mastery_to_color, mastery_to_label, hex_to_rgba
from gamification import (
    xp_for_answer, get_level, xp_to_next_level, LEVEL_NAMES, LEVEL_THRESHOLDS,
    ACHIEVEMENTS, ACHIEVEMENT_MAP, RARITY_COLORS, check_achievements,
    make_daily_challenge, DAILY_CHALLENGE_N, generate_study_plan,
    get_hint, TOPIC_EXPLANATIONS
)

# ── Constants ─────────────────────────────────────────────────────────────────
DIFF_COLORS = {1:"#00E5C3",2:"#3B82F6",3:"#F5A623",4:"#F97316",5:"#FF4D6D"}
ACTION_COLORS = {"explore":"#A78BFA","advance":"#60A5FA","reinforce":"#00E5C3","review":"#F5A623"}
SUBJ_COLORS   = {"Mathematics":"#F5A623","Physics":"#60A5FA"}

CHART_LAYOUT = dict(
    paper_bgcolor="#060B18", plot_bgcolor="#0D1526",
    font=dict(color="#6B82A8", size=11, family="JetBrains Mono"),
    margin=dict(l=10,r=10,t=10,b=10),
    legend=dict(bgcolor="#111D35", bordercolor="#1E3058", borderwidth=1),
)


# ── SVG helpers ───────────────────────────────────────────────────────────────
def mastery_ring(pct:int, color:str, size:int=110, label:str="") -> str:
    r = 38; circ = 2*3.14159*r
    fill = circ*pct/100; gap = circ-fill
    return f"""<svg width="{size}" height="{size}" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
      <defs><filter id="g{pct}"><feGaussianBlur stdDeviation="2.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>
      <circle cx="50" cy="50" r="{r}" fill="none" stroke="#1E3058" stroke-width="6"/>
      <circle cx="50" cy="50" r="{r}" fill="none" stroke="{color}" stroke-width="6" stroke-linecap="round"
        stroke-dasharray="{fill:.1f} {gap:.1f}" transform="rotate(-90 50 50)" filter="url(#g{pct})"
        style="transition:stroke-dasharray .8s cubic-bezier(.4,0,.2,1)"/>
      <text x="50" y="47" text-anchor="middle" font-family="Space Grotesk,sans-serif"
        font-size="18" font-weight="600" fill="{color}">{pct}%</text>
      <text x="50" y="62" text-anchor="middle" font-family="JetBrains Mono,monospace"
        font-size="8" fill="#6B82A8">{label}</text></svg>"""

def xp_ring(pct_float:float, xp:int, level:int) -> str:
    r=38; circ=2*3.14159*r; fill=circ*pct_float; gap=circ-fill
    return f"""<svg width="110" height="110" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
      <defs><filter id="gxp"><feGaussianBlur stdDeviation="2.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>
      <circle cx="50" cy="50" r="{r}" fill="none" stroke="#1E3058" stroke-width="6"/>
      <circle cx="50" cy="50" r="{r}" fill="none" stroke="#F5A623" stroke-width="6" stroke-linecap="round"
        stroke-dasharray="{fill:.1f} {gap:.1f}" transform="rotate(-90 50 50)" filter="url(#gxp)"/>
      <text x="50" y="44" text-anchor="middle" font-family="Space Grotesk,sans-serif"
        font-size="22" font-weight="700" fill="#F5A623">{level}</text>
      <text x="50" y="58" text-anchor="middle" font-family="JetBrains Mono,monospace"
        font-size="8" fill="#6B82A8">{LEVEL_NAMES[level]}</text>
      <text x="50" y="70" text-anchor="middle" font-family="JetBrains Mono,monospace"
        font-size="7" fill="#2C4880">{xp} XP</text></svg>"""


# ── Session State ─────────────────────────────────────────────────────────────
def _init():
    if "ready" in st.session_state: return
    ids = [n.id for n in NODES]
    st.session_state.bkt = initialise_mastery(ids)
    st.session_state.agent = AdaptiveAgent()
    st.session_state.cur_q = None
    st.session_state.cur_topic = None
    st.session_state.answered = False
    st.session_state.log = []
    st.session_state.rewards = []
    st.session_state.cw = 0
    st.session_state.n_correct = 0
    st.session_state.n_total = 0
    st.session_state.t_start = time.time()
    st.session_state.last_action = None
    st.session_state.last_reward = None
    # Gamification
    st.session_state.xp = 0
    st.session_state.streak = 0
    st.session_state.max_streak = 0
    st.session_state.achievements = []
    st.session_state.new_achievements = []
    st.session_state.topics_practiced = []
    st.session_state.subjects_practiced = []
    st.session_state.questions_without_hint = 0
    st.session_state.hint_used_this_q = False
    st.session_state.hint_level = 0
    st.session_state.hints_remaining = 3
    st.session_state.q_start_time = time.time()
    st.session_state.prev_cw = 0
    st.session_state.last_answer_time_s = 999
    st.session_state.daily_active = False
    st.session_state.daily_q_idx = 0
    st.session_state.daily_challenge = None
    st.session_state.daily_log = []
    st.session_state.daily_start_time = None
    st.session_state.difficulty_override = None
    st.session_state.daily_done = False
    st.session_state.accuracy_history = []   # list of (timestamp, correct)
    st.session_state.ready = True

_init()


def get_mastery(): return mastery_dict(st.session_state.bkt)

def pick_next(difficulty_override=None):
    mastery = get_mastery()
    session = {"consecutive_wrong":st.session_state.cw,
               "last_topic":st.session_state.cur_topic,"days_since":{}}
    action = st.session_state.agent.select_topic(mastery,session)
    st.session_state.last_action = action
    st.session_state.cur_topic = action.topic_id
    diff = difficulty_override or action.difficulty_tier
    qs = get_questions_for_topic(action.topic_id, diff)
    if not qs: qs = get_questions_for_topic(action.topic_id)
    if not qs: qs = random.sample(QUESTION_BANK, 1)
    recent = [e["q_id"] for e in st.session_state.log[-6:]]
    fresh  = [q for q in qs if q.id not in recent]
    st.session_state.cur_q = random.choice(fresh if fresh else qs)
    st.session_state.answered = False
    st.session_state.hint_used_this_q = False
    st.session_state.hint_level = 0
    st.session_state.hints_remaining = 3
    st.session_state.q_start_time = time.time()


def submit(selected:int, is_daily=False):
    q = st.session_state.cur_q
    if not q or st.session_state.answered: return
    correct = selected == q.correct_idx
    node = NODE_MAP.get(q.topic_id)
    diff = node.difficulty if node else 3
    m_before = get_mastery().get(q.topic_id, 0.0)
    st.session_state.bkt[q.topic_id] = bkt_update(
        st.session_state.bkt[q.topic_id], correct, diff)
    m_after = st.session_state.bkt[q.topic_id].p_mastery

    elapsed = time.time() - st.session_state.q_start_time
    st.session_state.last_answer_time_s = elapsed
    st.session_state.prev_cw = st.session_state.cw

    if correct:
        st.session_state.cw = 0
        st.session_state.n_correct += 1
        st.session_state.streak += 1
        st.session_state.max_streak = max(st.session_state.max_streak, st.session_state.streak)
        if not st.session_state.hint_used_this_q:
            st.session_state.questions_without_hint += 1
        gained_xp = xp_for_answer(True, diff, st.session_state.streak,
                                   elapsed, st.session_state.hint_used_this_q)
        st.session_state.xp += gained_xp
    else:
        st.session_state.cw += 1
        st.session_state.streak = 0
        gained_xp = 0

    st.session_state.n_total += 1
    if node:
        if q.topic_id not in st.session_state.topics_practiced:
            st.session_state.topics_practiced.append(q.topic_id)
        if node.subject not in st.session_state.subjects_practiced:
            st.session_state.subjects_practiced.append(node.subject)

    rw = st.session_state.agent.compute_reward(
        correct, m_before, m_after, elapsed, 60, st.session_state.cw)
    st.session_state.last_reward = rw
    st.session_state.rewards.append(rw.total)
    st.session_state.accuracy_history.append((time.time(), correct))

    entry = {"q_id":q.id,"topic_id":q.topic_id,
             "topic_label":node.label if node else q.topic_id,
             "correct":correct,"mastery_before":m_before,"mastery_after":m_after,
             "reward":rw.total,"selected":selected,"xp":gained_xp}
    st.session_state.log.append(entry)
    if is_daily:
        st.session_state.daily_log.append(entry)

    # Check achievements
    check_state = {
        "n_correct":st.session_state.n_correct,
        "n_total":st.session_state.n_total,
        "streak":st.session_state.streak,
        "max_streak":st.session_state.max_streak,
        "mastery":get_mastery(),
        "questions_without_hint":st.session_state.questions_without_hint,
        "topics_practiced":st.session_state.topics_practiced,
        "prev_consecutive_wrong":st.session_state.prev_cw,
        "last_answer_time_s":elapsed,
        "last_correct":correct,
        "subjects_practiced":st.session_state.subjects_practiced,
        "level":get_level(st.session_state.xp),
        "achievements":st.session_state.achievements,
    }
    new_ach = check_achievements(check_state)
    st.session_state.achievements = check_state["achievements"]
    if new_ach:
        st.session_state.new_achievements = new_ach
        st.session_state.xp += sum(a.xp_reward for a in new_ach)

    st.session_state.answered = True


# ═══════════════════════════════════════════════════════════════════════════
#  SIDEBAR
# ═══════════════════════════════════════════════════════════════════════════
with st.sidebar:
    mastery = get_mastery()
    stats   = get_graph_stats(mastery)
    acc     = st.session_state.n_correct / max(1, st.session_state.n_total) * 100
    mins    = (time.time() - st.session_state.t_start) / 60
    level   = get_level(st.session_state.xp)
    xp_left, xp_span, xp_pct = xp_to_next_level(st.session_state.xp)

    # Logo + XP ring
    st.markdown(f"""
    <div class="sb-logo">
      <div style="display:flex;align-items:center;gap:14px">
        <div>{xp_ring(xp_pct, st.session_state.xp, level)}</div>
        <div>
          <div style="font-family:var(--font-d);font-size:20px;font-weight:700;
               background:linear-gradient(135deg,#F5A623,#FF8C42);
               -webkit-background-clip:text;-webkit-text-fill-color:transparent">AdaptLearn</div>
          <div style="font-family:var(--font-m);font-size:10px;color:var(--muted);
               letter-spacing:.1em;text-transform:uppercase;margin-top:2px">
            {st.session_state.streak}🔥 Streak
          </div>
          <div style="margin-top:6px">
            <div style="display:flex;justify-content:space-between;font-family:var(--font-m);
                 font-size:9px;color:var(--muted);margin-bottom:3px">
              <span>XP to Level {level+1}</span><span>{xp_left} left</span>
            </div>
            <div class="xp-bar-track"><div class="xp-bar-fill" style="width:{xp_pct*100:.0f}%"></div></div>
          </div>
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # Stats
    st.markdown(f"""
    <div class="stat-row">
      <div class="spill"><div class="spill-v">{acc:.0f}%</div><div class="spill-l">Accuracy</div></div>
      <div class="spill"><div class="spill-v">{st.session_state.xp}</div><div class="spill-l">Total XP</div></div>
    </div>
    <div class="stat-row">
      <div class="spill"><div class="spill-v">{stats['mastered']}/{stats['total']}</div><div class="spill-l">Mastered</div></div>
      <div class="spill"><div class="spill-v">{mins:.0f}m</div><div class="spill-l">Session</div></div>
    </div>
    """, unsafe_allow_html=True)

    # Subject bars
    st.markdown('<div style="margin-top:20px"></div>', unsafe_allow_html=True)
    st.markdown('<div class="eyebrow">Subject Progress</div>', unsafe_allow_html=True)
    for subj, avg_m in get_subject_breakdown(mastery).items():
        pct = int(avg_m*100)
        sc  = SUBJ_COLORS.get(subj,"#A78BFA")
        st.markdown(f"""<div class="prog-row">
          <div class="prog-hdr"><span style="color:var(--text)">{subj}</span>
            <span style="font-family:var(--font-m);font-size:11px;color:{sc}">{pct}%</span></div>
          <div class="prog-track"><div class="prog-fill" style="width:{pct}%;background:{sc}"></div></div>
        </div>""", unsafe_allow_html=True)

    # Achievements count
    n_ach = len(st.session_state.achievements)
    st.markdown(f"""
    <div style="margin-top:16px;background:var(--card);border:1px solid var(--border);
         border-radius:10px;padding:12px 16px;display:flex;justify-content:space-between;
         align-items:center">
      <div>
        <div style="font-family:var(--font-d);font-size:16px;font-weight:600">
          🏆 {n_ach} / {len(ACHIEVEMENTS)}</div>
        <div style="font-family:var(--font-m);font-size:10px;color:var(--muted);
             text-transform:uppercase;letter-spacing:.08em;margin-top:2px">Achievements</div>
      </div>
      <div style="font-family:var(--font-m);font-size:10px;color:var(--amber)">
        {int(n_ach/len(ACHIEVEMENTS)*100)}% unlocked
      </div>
    </div>""", unsafe_allow_html=True)

    # RL agent + reward
    if st.session_state.last_action:
        a  = st.session_state.last_action
        ac = ACTION_COLORS.get(a.action_type,"#6B82A8")
        st.markdown(f"""<div style="margin-top:16px">
          <div class="eyebrow">RL Agent</div>
          <div class="agent-panel">
            <span class="agent-pill" style="color:{ac};border-color:{ac};background:{ac}18">{a.action_type.upper()}</span>
            <div style="font-size:12px;color:var(--text);margin-top:8px">{a.reason}</div>
            <div style="font-family:var(--font-m);font-size:10px;color:var(--muted);margin-top:4px">
              score:{a.score:.3f} &nbsp;·&nbsp; ε={st.session_state.agent.epsilon:.2f}</div>
          </div></div>""", unsafe_allow_html=True)

    if st.session_state.last_reward:
        r  = st.session_state.last_reward
        sign = "+" if r.total>=0 else ""
        rc = "var(--teal)" if r.total>=0 else "var(--rose)"
        st.markdown(f"""<div style="margin-top:10px">
          <div class="eyebrow">Reward R(s,a)</div>
          <div class="rw-panel">
            <div style="font-family:var(--font-d);font-size:22px;font-weight:600;
                 color:{rc};margin-bottom:8px">{sign}{r.total:.3f}</div>
            <div class="rw-row"><span class="rw-k">correctness</span>
              <span class="{'rw-pos' if r.correctness_component>=0 else 'rw-neg'}">{r.correctness_component:+.3f}</span></div>
            <div class="rw-row"><span class="rw-k">Δmastery</span>
              <span class="{'rw-pos' if r.mastery_component>=0 else 'rw-neg'}">{r.mastery_component:+.3f}</span></div>
            <div class="rw-row"><span class="rw-k">retention</span>
              <span class="rw-pos">{r.retention_component:+.3f}</span></div>
            <div class="rw-row"><span class="rw-k">efficiency</span>
              <span class="rw-pos">{r.efficiency_component:+.3f}</span></div>
            <div class="rw-row"><span class="rw-k">frustration</span>
              <span class="{'rw-neg' if r.frustration_penalty>0 else 'rw-pos'}">{-r.frustration_penalty:+.3f}</span></div>
          </div></div>""", unsafe_allow_html=True)

    st.markdown("<div style='margin-top:20px'></div>", unsafe_allow_html=True)
    if st.button("↺  Reset Session", use_container_width=True):
        for k in list(st.session_state.keys()): del st.session_state[k]
        st.rerun()


# ═══════════════════════════════════════════════════════════════════════════
#  ACHIEVEMENT TOAST (fires above everything)
# ═══════════════════════════════════════════════════════════════════════════
if st.session_state.new_achievements:
    ach = st.session_state.new_achievements[-1]
    rc, bg = RARITY_COLORS.get(ach.rarity, ("#94A3B8","#1E293B"))
    st.toast(f"{ach.icon} **{ach.name}** unlocked! +{ach.xp_reward} XP", icon="🏆")
    st.session_state.new_achievements = []


# ═══════════════════════════════════════════════════════════════════════════
#  HEADER
# ═══════════════════════════════════════════════════════════════════════════
st.markdown("""<div style="padding:28px 0 8px" class="fadeup">
  <div style="display:flex;align-items:baseline;gap:16px;margin-bottom:6px">
    <h1 style="font-family:'Space Grotesk',sans-serif;font-size:34px;font-weight:700;
         background:linear-gradient(135deg,#E8EEF8 30%,#F5A623);
         -webkit-background-clip:text;-webkit-text-fill-color:transparent;margin:0;letter-spacing:-.02em">
      Adaptive Learning Path</h1>
    <span style="font-family:'JetBrains Mono',monospace;font-size:10px;color:#F5A623;
          background:#3D280022;border:1px solid #F5A62344;border-radius:20px;padding:3px 12px;letter-spacing:.08em">
      NCERT · Class 6–12</span>
  </div>
  <p style="color:#6B82A8;font-size:14px;font-family:'Inter',sans-serif;margin:0">
    PPO RL agent · Bayesian Knowledge Tracing · XP &amp; Achievements · Daily Challenges
  </p></div>""", unsafe_allow_html=True)


# ── TABS ─────────────────────────────────────────────────────────────────────
t_learn, t_daily, t_kg, t_analytics, t_plan, t_achievements, t_simulate = st.tabs([
    "⚡  Learn", "🎯  Daily Challenge", "🕸  Knowledge Map",
    "📊  Analytics", "📅  Study Plan", "🏆  Achievements", "🤖  Simulate"])


# ═══════════════════════════════════════════════════════════════════════════
#  TAB 1 — LEARN
# ═══════════════════════════════════════════════════════════════════════════
with t_learn:
    # Difficulty selector
    col_diff_a, col_diff_b, col_diff_c = st.columns([2,1,1])
    with col_diff_b:
        diff_override = st.selectbox("Difficulty",
            ["Agent Decides","1 - Easy","2","3","4","5 - Hard"],
            label_visibility="collapsed")
        if diff_override != "Agent Decides":
            st.session_state.difficulty_override = int(diff_override[0])
        else:
            st.session_state.difficulty_override = None

    with col_diff_c:
        if st.button("⟳  New Question", use_container_width=True):
            pick_next(st.session_state.difficulty_override); st.rerun()

    if st.session_state.cur_q is None:
        pick_next(st.session_state.difficulty_override)

    q    = st.session_state.cur_q
    node = NODE_MAP.get(q.topic_id) if q else None
    if not q or not node: st.warning("No questions available."); st.stop()

    mastery = get_mastery()
    m_cur   = mastery.get(q.topic_id, 0.0)
    m_pct   = int(m_cur*100)
    mc      = mastery_to_color(m_cur)
    dc      = DIFF_COLORS.get(node.difficulty,"#F5A623")
    qnum    = len(st.session_state.log)+1

    # Topic header
    col_inf, col_ring = st.columns([3,1])
    with col_inf:
        st.markdown(f"""<div style="margin-bottom:14px">
          <span class="badge" style="color:{dc};border-color:{dc}44;background:{dc}11">{node.subject}</span>
          <span class="badge" style="color:var(--muted);border-color:var(--border)">Class {node.class_level}</span>
          <span class="badge" style="color:{dc};border-color:{dc}44">{'★'*node.difficulty}{'☆'*(5-node.difficulty)}</span>
          <span class="badge" style="color:var(--purple);border-color:#A78BFA44">{node.bloom_level}</span>
          <span class="badge" style="color:var(--amber);border-color:#F5A62344">+{node.difficulty*10}–{node.difficulty*10+50} XP</span>
        </div>
        <h2 style="font-family:'Space Grotesk',sans-serif;font-size:26px;font-weight:600;
             margin:0 0 6px;color:var(--text)">{node.label}</h2>
        <p style="color:var(--muted);font-size:13px;margin:0">{node.description}</p>""",
        unsafe_allow_html=True)

    with col_ring:
        st.markdown(f"""<div class="ring-wrap">
          <div style="font-family:var(--font-m);font-size:9px;color:var(--muted);
               text-transform:uppercase;letter-spacing:.12em;margin-bottom:8px">Topic Mastery</div>
          <div style="display:flex;justify-content:center">{mastery_ring(m_pct,mc,100,mastery_to_label(m_cur))}</div>
        </div>""", unsafe_allow_html=True)

    # Prereq chain
    if node.prerequisites:
        chips = []
        for pid in node.prerequisites:
            pn = NODE_MAP.get(pid)
            if pn:
                pm=mastery.get(pid,0.0); pmc=mastery_to_color(pm)
                chips.append(f'<span class="pchip" style="border-color:{pmc}44;color:{pmc}">{pn.label} {pm*100:.0f}%</span><span style="color:var(--faint)">→</span>')
        st.markdown(f'<div class="prereq-chain">{"".join(chips)}<span class="pchip pchip-curr">{node.label}</span></div>',
                    unsafe_allow_html=True)

    # Topic explainer
    if q.topic_id in TOPIC_EXPLANATIONS:
        exp = TOPIC_EXPLANATIONS[q.topic_id]
        with st.expander(f"📖  {node.label} — Concept Overview"):
            st.markdown(f"""<div class="explainer">
              <p style="font-size:14px;color:var(--text);line-height:1.7;margin-bottom:12px">{exp['summary']}</p>
              <div class="formula-box">{exp['formula']}</div>
              <div style="margin-top:12px">
                <div style="font-family:var(--font-m);font-size:10px;color:var(--muted);
                     text-transform:uppercase;letter-spacing:.1em;margin-bottom:8px">Key Facts</div>
                {"".join(f'<div style="font-size:13px;color:#B0C4DE;padding:3px 0">• {f}</div>' for f in exp['key_facts'])}
              </div>
              <div style="margin-top:12px;background:var(--bg);border:1px solid var(--borderhi);
                   border-radius:6px;padding:10px 14px;font-family:var(--font-m);font-size:12px;color:var(--teal)">
                Example: {exp['example']}</div>
            </div>""", unsafe_allow_html=True)

    # Question card
    st.markdown(f"""<div class="q-card q-d{node.difficulty} fadeup">
      <div class="q-num">Q{qnum}</div>
      <div class="q-meta">{q.bloom_level} &nbsp;·&nbsp; Difficulty {node.difficulty}/5 &nbsp;·&nbsp;
        <span style="color:var(--amber)">+{node.difficulty*10}–{node.difficulty*10+50} XP</span></div>
      <div class="q-text">{q.text}</div>
    </div>""", unsafe_allow_html=True)

    labels = ["A","B","C","D"]

    if not st.session_state.answered:
        # Hint system
        col_ha, col_hb = st.columns([3,1])
        with col_hb:
            if st.session_state.hints_remaining > 0:
                if st.button(f"💡 Hint ({st.session_state.hints_remaining} left) −5 XP",
                             use_container_width=True):
                    hint_txt = get_hint(q.text, q.options, q.correct_idx,
                                        q.explanation, st.session_state.hint_level)
                    st.session_state.hint_level += 1
                    st.session_state.hints_remaining -= 1
                    st.session_state.hint_used_this_q = True
                    st.session_state.xp = max(0, st.session_state.xp - 5)
                    st.session_state["last_hint"] = hint_txt
                    st.rerun()
            else:
                st.markdown('<div style="font-family:var(--font-m);font-size:10px;'
                            'color:var(--muted);text-align:center;padding:10px">No hints left</div>',
                            unsafe_allow_html=True)

        if "last_hint" in st.session_state and not st.session_state.answered:
            st.markdown(f'<div class="hint-box">{st.session_state["last_hint"]}</div>',
                        unsafe_allow_html=True)

        # Answer options
        cols = st.columns(2)
        for i, opt in enumerate(q.options):
            with cols[i%2]:
                if st.button(f"**{labels[i]}.**  {opt}", key=f"opt_{i}_{qnum}",
                             use_container_width=True):
                    if "last_hint" in st.session_state:
                        del st.session_state["last_hint"]
                    submit(i); st.rerun()
    else:
        last = st.session_state.log[-1]
        if last["correct"]:
            gain = last["mastery_after"]-last["mastery_before"]
            elapsed = st.session_state.last_answer_time_s
            speed_txt = f" · ⚡ {elapsed:.1f}s" if elapsed < 30 else ""
            st.markdown(f"""<div class="res res-ok fadeup">
              <div class="res-hdr" style="color:var(--teal)">
                ✓ &nbsp;Correct
                <span style="font-size:13px;font-weight:400;opacity:.8;margin-left:14px">
                  +{gain*100:.1f}% mastery &nbsp;·&nbsp;
                  <span style="color:var(--amber)">+{last['xp']} XP{speed_txt}</span>
                </span>
              </div>
              <div class="res-exp">{q.explanation}</div>
            </div>""", unsafe_allow_html=True)
            if st.session_state.streak > 1:
                st.markdown(f"""<div style="background:#1A1400;border:1px solid #F5A62344;
                  border-radius:8px;padding:10px 16px;font-family:var(--font-m);font-size:12px;
                  color:var(--amber);margin-bottom:8px">
                  🔥 {st.session_state.streak} streak! Keep going!</div>""",
                  unsafe_allow_html=True)
        else:
            co = q.options[q.correct_idx]
            st.markdown(f"""<div class="res res-err fadeup">
              <div class="res-hdr" style="color:var(--rose)">✗ &nbsp;Incorrect</div>
              <div style="font-size:12px;font-family:var(--font-m);color:var(--muted);margin-bottom:8px">
                Correct: <span style="color:var(--teal)">{co}</span></div>
              <div class="res-exp">{q.explanation}</div>
            </div>""", unsafe_allow_html=True)

        # Option review
        for i, opt in enumerate(q.options):
            if i==q.correct_idx:   cls="opt-correct"; icon="✓"
            elif i==last["selected"] and not last["correct"]: cls="opt-wrong"; icon="✗"
            else: cls="opt-neutral"; icon=labels[i]
            st.markdown(f'<div class="opt {cls}"><span class="opt-lbl">{icon}</span>'
                        f'<span style="font-size:14px">{opt}</span></div>',
                        unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("→ &nbsp; Next Question", key="next_main"):
            pick_next(st.session_state.difficulty_override); st.rerun()

    # Session log
    if st.session_state.log:
        with st.expander(f"Session Log — {len(st.session_state.log)} questions"):
            for e in reversed(st.session_state.log[-15:]):
                ic = "var(--teal)" if e["correct"] else "var(--rose)"
                ix = "✓" if e["correct"] else "✗"
                xp_s = f"+{e.get('xp',0)} XP" if e["correct"] else ""
                st.markdown(f"""<div class="log-row">
                  <span style="color:{ic};width:16px;font-weight:600">{ix}</span>
                  <span style="font-family:var(--font-m);font-size:10px;color:var(--muted);width:40px">{e['mastery_after']*100:.0f}%</span>
                  <span style="color:var(--text);flex:1">{e['topic_label']}</span>
                  <span style="font-family:var(--font-m);font-size:10px;color:var(--amber)">{xp_s}</span>
                  <span style="font-family:var(--font-m);font-size:10px;
                       color:{'var(--teal)' if e['reward']>=0 else 'var(--rose)'};margin-left:8px">R={e['reward']:+.3f}</span>
                </div>""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════
#  TAB 2 — DAILY CHALLENGE
# ═══════════════════════════════════════════════════════════════════════════
with t_daily:
    mastery = get_mastery()

    if not st.session_state.daily_active and not st.session_state.daily_done:
        # Pre-challenge screen
        dc_obj = make_daily_challenge(mastery)
        st.markdown("""<div style="text-align:center;padding:20px 0 32px">
          <div style="font-size:48px;margin-bottom:12px">🎯</div>
          <h2 style="font-family:'Space Grotesk',sans-serif;font-size:28px;font-weight:700;
               color:var(--text);margin:0 0 8px">Daily Challenge</h2>
          <p style="color:var(--muted);font-size:14px;margin-bottom:28px">
            5 questions · 2 minute timer · Bonus XP for perfect score</p>
        </div>""", unsafe_allow_html=True)

        col_dc1, col_dc2, col_dc3 = st.columns(3)
        col_dc1.metric("Questions", DAILY_CHALLENGE_N)
        col_dc2.metric("Time Limit", "2 min")
        col_dc3.metric("Max XP", "300")

        st.markdown("<br>", unsafe_allow_html=True)

        # Preview topics
        st.markdown('<div class="eyebrow">Today\'s Topics</div>', unsafe_allow_html=True)
        topic_cols = st.columns(5)
        for i, tid in enumerate(dc_obj.topic_ids):
            nd = NODE_MAP.get(tid)
            if nd:
                m = mastery.get(tid, 0.0)
                mc2 = mastery_to_color(m)
                topic_cols[i].markdown(f"""<div style="background:var(--card);border:1px solid var(--border);
                  border-radius:8px;padding:12px;text-align:center">
                  <div style="font-size:11px;font-family:var(--font-m);color:var(--muted);margin-bottom:4px">#{i+1}</div>
                  <div style="font-size:12px;font-weight:500;color:var(--text)">{nd.label}</div>
                  <div style="font-family:var(--font-m);font-size:10px;color:{mc2};margin-top:4px">{m*100:.0f}%</div>
                </div>""", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("▶ &nbsp; Start Challenge", use_container_width=False, type="primary"):
            st.session_state.daily_challenge = dc_obj
            st.session_state.daily_active   = True
            st.session_state.daily_q_idx    = 0
            st.session_state.daily_log      = []
            st.session_state.daily_start_time = time.time()
            st.session_state.daily_done     = False
            # Load first question
            tid = dc_obj.topic_ids[0]
            qs  = get_questions_for_topic(tid)
            if not qs: qs = random.sample(QUESTION_BANK, 1)
            st.session_state.cur_q    = random.choice(qs)
            st.session_state.cur_topic= tid
            st.session_state.answered = False
            st.session_state.hint_used_this_q = False
            st.session_state.hint_level = 0
            st.session_state.hints_remaining = 3
            st.session_state.q_start_time = time.time()
            st.rerun()

    elif st.session_state.daily_active and not st.session_state.daily_done:
        dc_obj = st.session_state.daily_challenge
        q_idx  = st.session_state.daily_q_idx
        elapsed_total = time.time() - st.session_state.daily_start_time
        remaining     = max(0, dc_obj.time_limit_s - elapsed_total)

        # Timer + progress
        timer_cls = "timer-warn" if remaining < 30 else "timer-ok"
        mins_r    = int(remaining//60)
        secs_r    = int(remaining%60)

        col_prog, col_timer = st.columns([3,1])
        with col_prog:
            prog_pct = (q_idx / DAILY_CHALLENGE_N) * 100
            st.markdown(f"""<div style="margin-bottom:16px">
              <div style="display:flex;justify-content:space-between;font-family:var(--font-m);
                   font-size:11px;color:var(--muted);margin-bottom:6px">
                <span>Question {q_idx+1} of {DAILY_CHALLENGE_N}</span>
                <span>{int(prog_pct)}% complete</span></div>
              <div style="height:8px;background:var(--border);border-radius:4px;overflow:hidden">
                <div style="height:100%;width:{prog_pct}%;
                     background:linear-gradient(90deg,var(--amber),#FF8C42);
                     border-radius:4px;transition:width .4s"></div></div>
            </div>""", unsafe_allow_html=True)
        with col_timer:
            st.markdown(f'<div class="timer {timer_cls}">{mins_r}:{secs_r:02d}</div>',
                        unsafe_allow_html=True)

        # Time's up
        if remaining <= 0:
            st.session_state.daily_done   = True
            st.session_state.daily_active = False
            st.rerun()

        q    = st.session_state.cur_q
        node = NODE_MAP.get(q.topic_id) if q else None

        if q and node:
            dc2 = DIFF_COLORS.get(node.difficulty,"#F5A623")
            st.markdown(f"""<div class="q-card q-d{node.difficulty}">
              <div class="q-num">{q_idx+1}</div>
              <div class="q-meta">{node.label} &nbsp;·&nbsp; {q.bloom_level}</div>
              <div class="q-text">{q.text}</div>
            </div>""", unsafe_allow_html=True)

            labels2 = ["A","B","C","D"]
            if not st.session_state.answered:
                cols2 = st.columns(2)
                for i, opt in enumerate(q.options):
                    with cols2[i%2]:
                        if st.button(f"**{labels2[i]}.**  {opt}",
                                     key=f"dc_opt_{i}_{q_idx}", use_container_width=True):
                            submit(i, is_daily=True); st.rerun()
            else:
                last2 = st.session_state.daily_log[-1] if st.session_state.daily_log else {}
                ok    = last2.get("correct", False)
                fc    = "var(--teal)" if ok else "var(--rose)"
                fx    = "✓ Correct!" if ok else f"✗ Incorrect — {q.options[q.correct_idx]}"
                st.markdown(f"""<div style="background:{'var(--teal-dim)' if ok else 'var(--rose-dim)'};
                  border:1px solid {fc};border-radius:8px;padding:12px 16px;margin:8px 0;
                  font-family:var(--font-d);font-size:15px;color:{fc}">{fx}</div>
                  <div style="font-size:13px;color:#B0C4DE;margin-bottom:12px">{q.explanation}</div>""",
                  unsafe_allow_html=True)

                next_idx = q_idx + 1
                if next_idx >= DAILY_CHALLENGE_N:
                    if st.button("🏁 &nbsp; Finish Challenge"):
                        st.session_state.daily_done   = True
                        st.session_state.daily_active = False
                        # Award XP
                        n_corr = sum(1 for e in st.session_state.daily_log if e["correct"])
                        if n_corr == DAILY_CHALLENGE_N:
                            st.session_state.xp += 300
                        elif n_corr >= 3:
                            st.session_state.xp += 100
                        if n_corr == DAILY_CHALLENGE_N:
                            check_state2 = {
                                "n_correct":st.session_state.n_correct,
                                "n_total":st.session_state.n_total,
                                "streak":st.session_state.streak,
                                "max_streak":st.session_state.max_streak,
                                "mastery":get_mastery(),
                                "questions_without_hint":st.session_state.questions_without_hint,
                                "topics_practiced":st.session_state.topics_practiced,
                                "prev_consecutive_wrong":0,
                                "last_answer_time_s":60,
                                "last_correct":True,
                                "subjects_practiced":st.session_state.subjects_practiced,
                                "level":get_level(st.session_state.xp),
                                "achievements":st.session_state.achievements,
                            }
                            new_a2 = check_achievements(check_state2)
                            st.session_state.achievements = check_state2["achievements"]
                            if new_a2:
                                st.session_state.new_achievements = new_a2
                                st.session_state.xp += sum(a.xp_reward for a in new_a2)
                        st.rerun()
                else:
                    if st.button(f"→ &nbsp; Question {next_idx+1}"):
                        tid2 = dc_obj.topic_ids[next_idx]
                        qs2  = get_questions_for_topic(tid2)
                        if not qs2: qs2 = random.sample(QUESTION_BANK, 1)
                        st.session_state.cur_q    = random.choice(qs2)
                        st.session_state.cur_topic= tid2
                        st.session_state.daily_q_idx = next_idx
                        st.session_state.answered = False
                        st.session_state.hint_used_this_q = False
                        st.session_state.hint_level = 0
                        st.session_state.hints_remaining = 3
                        st.session_state.q_start_time = time.time()
                        st.rerun()

    else:  # Daily done
        dl = st.session_state.daily_log
        n_corr = sum(1 for e in dl if e["correct"])
        total_time = time.time() - (st.session_state.daily_start_time or time.time())
        perfect = n_corr == DAILY_CHALLENGE_N

        if perfect:
            st.markdown("""<div style="text-align:center;padding:30px 0">
              <div style="font-size:64px;margin-bottom:12px">⭐</div>
              <h2 style="font-family:'Space Grotesk',sans-serif;font-size:28px;font-weight:700;
                   color:var(--amber)">Perfect Score!</h2>
              <p style="color:var(--muted)">You nailed every question. +300 XP awarded!</p>
            </div>""", unsafe_allow_html=True)
        else:
            emoji = "🎉" if n_corr >= 3 else "💪"
            xp_awarded = 100 if n_corr >= 3 else 0
            st.markdown(f"""<div style="text-align:center;padding:30px 0">
              <div style="font-size:64px;margin-bottom:12px">{emoji}</div>
              <h2 style="font-family:'Space Grotesk',sans-serif;font-size:28px;font-weight:700;
                   color:var(--text)">Challenge Complete</h2>
              <p style="color:var(--muted)">
                {n_corr}/{DAILY_CHALLENGE_N} correct · +{xp_awarded} XP</p>
            </div>""", unsafe_allow_html=True)

        c1,c2,c3 = st.columns(3)
        c1.metric("Correct", f"{n_corr}/{DAILY_CHALLENGE_N}")
        c2.metric("Accuracy", f"{n_corr/DAILY_CHALLENGE_N*100:.0f}%")
        c3.metric("Time", f"{int(total_time)}s")

        if st.button("↺ &nbsp; Try Again Tomorrow"):
            st.session_state.daily_done   = False
            st.session_state.daily_active = False
            st.session_state.daily_log    = []
            st.rerun()


# ═══════════════════════════════════════════════════════════════════════════
#  TAB 3 — KNOWLEDGE MAP
# ═══════════════════════════════════════════════════════════════════════════
with t_kg:
    mastery = get_mastery()
    stats   = get_graph_stats(mastery)

    # KPI grid
    kpi_color = ["var(--teal)","#3B82F6","var(--amber)","var(--rose)"]
    kpi_vals  = [stats["mastered"],stats["proficient"],stats["developing"],stats["not_started"]]
    kpi_lbls  = ["Mastered","Proficient","Developing","Not Started"]
    kpi_subs  = [f"{stats['completion_pct']}% done","60–85%","20–60%","<20%"]
    kpi_row   = "".join(f'<div class="kpi" style="border-top:2px solid {kpi_color[i]}">'
                        f'<div class="kpi-val" style="color:{kpi_color[i]}">{kpi_vals[i]}</div>'
                        f'<div class="kpi-lbl">{kpi_lbls[i]}</div>'
                        f'<div class="kpi-sub" style="color:{kpi_color[i]}">{kpi_subs[i]}</div>'
                        f'</div>' for i in range(4))
    st.markdown(f'<div class="kpi-grid kpi-grid-4">{kpi_row}</div>', unsafe_allow_html=True)

    st.markdown('<div class="eyebrow">Interactive Knowledge Graph</div>', unsafe_allow_html=True)
    st.caption("Node size = mastery · Color: rose→amber→teal = not started→developing→mastered · Gold border = current topic")

    try:
        from graph_viz import generate_pyvis_html
        html_kg = generate_pyvis_html(mastery, st.session_state.cur_topic)
        if "not available" in html_kg: raise ImportError
        st.components.v1.html(html_kg, height=540)
    except Exception:
        from graph_viz import build_plotly_graph
        fig_kg = build_plotly_graph(mastery, st.session_state.cur_topic)
        fig_kg.update_layout(paper_bgcolor="#060B18",plot_bgcolor="#0D1526")
        st.plotly_chart(fig_kg, use_container_width=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="eyebrow">Concept Mastery Detail</div>', unsafe_allow_html=True)
    filt = st.selectbox("Filter", ["All"]+sorted({n.subject for n in NODES}),
                        label_visibility="collapsed")
    rows = []
    for nd in sorted(NODES, key=lambda n: mastery.get(n.id,0), reverse=True):
        if filt != "All" and nd.subject != filt: continue
        m = mastery.get(nd.id, 0.0)
        rows.append({"Topic":nd.label,"Subject":nd.subject,"Class":nd.class_level,
                     "★":nd.difficulty,"Mastery":m,"Status":mastery_to_label(m),"Bloom":nd.bloom_level})
    st.dataframe(pd.DataFrame(rows), use_container_width=True, height=360,
                 hide_index=True,
                 column_config={"Mastery":st.column_config.ProgressColumn(
                     "Mastery",format="%.0f%%",min_value=0,max_value=1)})


# ═══════════════════════════════════════════════════════════════════════════
#  TAB 4 — ANALYTICS
# ═══════════════════════════════════════════════════════════════════════════
with t_analytics:
    if not st.session_state.log:
        st.markdown("""<div style="text-align:center;padding:80px;color:var(--muted)">
          <div style="font-size:52px;margin-bottom:16px;opacity:.4">◎</div>
          <div style="font-family:'Space Grotesk',sans-serif;font-size:22px;color:var(--text);margin-bottom:8px">
            No data yet</div>
          <div>Answer questions in the Learn tab.</div></div>""", unsafe_allow_html=True)
    else:
        log_df = pd.DataFrame(st.session_state.log)
        log_df["q_num"]       = range(1,len(log_df)+1)
        log_df["rolling_acc"] = log_df["correct"].expanding().mean()
        gain_avg = (log_df["mastery_after"]-log_df["mastery_before"]).mean()*100

        # KPI cards
        st.markdown(f"""<div class="kpi-grid kpi-grid-4">
          <div class="kpi" style="border-top:2px solid var(--teal)">
            <div class="kpi-val" style="color:var(--teal)">{log_df['correct'].mean()*100:.1f}%</div>
            <div class="kpi-lbl">Accuracy</div></div>
          <div class="kpi" style="border-top:2px solid #3B82F6">
            <div class="kpi-val" style="color:#3B82F6">+{gain_avg:.2f}%</div>
            <div class="kpi-lbl">Avg Mastery Gain</div></div>
          <div class="kpi" style="border-top:2px solid var(--amber)">
            <div class="kpi-val" style="color:var(--amber)">{log_df['reward'].sum():.2f}</div>
            <div class="kpi-lbl">Total Reward</div></div>
          <div class="kpi" style="border-top:2px solid var(--purple)">
            <div class="kpi-val" style="color:var(--purple)">{st.session_state.xp}</div>
            <div class="kpi-lbl">Total XP</div></div>
        </div>""", unsafe_allow_html=True)

        col_l, col_r = st.columns(2)
        with col_l:
            st.markdown('<div class="eyebrow">Rolling Accuracy &amp; Reward</div>', unsafe_allow_html=True)
            fig1 = make_subplots(specs=[[{"secondary_y":True}]])
            fig1.add_trace(go.Scatter(x=log_df["q_num"],y=log_df["rolling_acc"]*100,
                name="Accuracy %",line=dict(color="#00E5C3",width=2.5),
                fill="tozeroy",fillcolor=hex_to_rgba("#00E5C3",.06)),secondary_y=False)
            fig1.add_trace(go.Scatter(x=log_df["q_num"],y=log_df["reward"],
                name="Reward",line=dict(color="#F5A623",width=1.5,dash="dot")),secondary_y=True)
            fig1.update_layout(**CHART_LAYOUT,height=280)
            fig1.update_yaxes(gridcolor="#1E3058",secondary_y=False,title_text="Accuracy %")
            fig1.update_yaxes(gridcolor="#1E3058",secondary_y=True,title_text="Reward")
            fig1.update_xaxes(gridcolor="#1E3058",title_text="Question #")
            st.plotly_chart(fig1, use_container_width=True)

        with col_r:
            st.markdown('<div class="eyebrow">Mastery Distribution</div>', unsafe_allow_html=True)
            s2 = get_graph_stats(get_mastery())
            fig2 = go.Figure(go.Bar(
                x=["Not Started","Developing","Proficient","Mastered"],
                y=[s2["not_started"],s2["developing"],s2["proficient"],s2["mastered"]],
                marker_color=["#FF4D6D","#F5A623","#3B82F6","#00E5C3"],
                marker_line_width=0,
                text=[s2["not_started"],s2["developing"],s2["proficient"],s2["mastered"]],
                textposition="outside",textfont=dict(family="JetBrains Mono",size=12,color="#E8EEF8")))
            fig2.update_layout(**CHART_LAYOUT,height=280,showlegend=False)
            fig2.update_xaxes(gridcolor="#1E3058"); fig2.update_yaxes(gridcolor="#1E3058")
            st.plotly_chart(fig2, use_container_width=True)

        # Per-topic trajectories
        st.markdown('<div class="eyebrow">Per-Topic Mastery Trajectory</div>', unsafe_allow_html=True)
        top_topics = log_df.groupby("topic_id")["mastery_after"].max().nlargest(8).index.tolist()
        clrs = ["#00E5C3","#F5A623","#60A5FA","#A78BFA","#FF4D6D","#F97316","#34D399","#FBBF24"]
        fig3 = go.Figure()
        for i,tid in enumerate(top_topics):
            tdf2 = log_df[log_df["topic_id"]==tid]
            fig3.add_trace(go.Scatter(x=tdf2["q_num"],y=tdf2["mastery_after"]*100,
                name=NODE_MAP[tid].label if tid in NODE_MAP else tid,
                line=dict(color=clrs[i%len(clrs)],width=2),
                mode="lines+markers",marker=dict(size=5)))
        fig3.add_hline(y=85,line_dash="dash",line_color="#2C4880",
                       annotation_text="Mastery threshold",
                       annotation_font=dict(size=10,color="#6B82A8"))
        fig3.update_layout(**CHART_LAYOUT,height=300)
        fig3.update_xaxes(gridcolor="#1E3058",title_text="Question #")
        fig3.update_yaxes(gridcolor="#1E3058",title_text="Mastery %",range=[0,108])
        st.plotly_chart(fig3, use_container_width=True)

        # Accuracy heatmap (calendar style)
        if len(st.session_state.accuracy_history) > 0:
            st.markdown('<div class="eyebrow">Accuracy Heatmap (Last 50 Questions)</div>',
                        unsafe_allow_html=True)
            hist = st.session_state.accuracy_history[-50:]
            cells = ""
            for _, correct in hist:
                col = "#00E5C3" if correct else "#FF4D6D"
                cells += f'<div class="hm-cell" style="background:{col};opacity:.85" title="{"Correct" if correct else "Wrong"}"></div>'
            st.markdown(f'<div style="display:flex;flex-wrap:wrap;gap:2px;padding:16px;'
                        f'background:var(--card);border:1px solid var(--border);border-radius:10px">'
                        f'{cells}</div>', unsafe_allow_html=True)

        # XP progression
        if log_df["xp"].sum() > 0:
            st.markdown('<div class="eyebrow">XP Earned Per Question</div>', unsafe_allow_html=True)
            fig_xp = go.Figure()
            fig_xp.add_trace(go.Bar(x=log_df["q_num"], y=log_df["xp"],
                marker_color=["#F5A623" if x>0 else "#1E3058" for x in log_df["xp"]],
                marker_line_width=0))
            fig_xp.add_trace(go.Scatter(x=log_df["q_num"],
                y=log_df["xp"].expanding().sum(),
                name="Cumulative XP",line=dict(color="#A78BFA",width=2),
                yaxis="y2"))
            fig_xp_layout = {**CHART_LAYOUT,
                "height":240,
                "yaxis2":dict(overlaying="y",side="right",gridcolor="#1E3058",title="Cumulative XP")}
            fig_xp.update_layout(**fig_xp_layout)
            fig_xp.update_xaxes(gridcolor="#1E3058",title_text="Question #")
            fig_xp.update_yaxes(gridcolor="#1E3058",title_text="XP per Question")
            st.plotly_chart(fig_xp, use_container_width=True)


# ═══════════════════════════════════════════════════════════════════════════
#  TAB 5 — STUDY PLAN
# ═══════════════════════════════════════════════════════════════════════════
with t_plan:
    mastery = get_mastery()
    plan    = generate_study_plan(mastery)
    stats2  = get_graph_stats(mastery)

    st.markdown("""<div style="margin-bottom:24px">
      <h2 style="font-family:'Space Grotesk',sans-serif;font-size:22px;font-weight:600;margin:0 0 6px">
        Personalised 7-Day Study Plan</h2>
      <p style="color:var(--muted);font-size:14px;margin:0">
        Generated from your current mastery state using BKT posteriors and prerequisite graph analysis.</p>
    </div>""", unsafe_allow_html=True)

    # Summary
    col_p1, col_p2, col_p3 = st.columns(3)
    col_p1.metric("Topics to Master", stats2["not_started"] + stats2["developing"])
    col_p2.metric("Already Mastered", stats2["mastered"])
    col_p3.metric("Weekly Minutes", sum(s.duration_min for s in plan))

    st.markdown("<br>", unsafe_allow_html=True)
    prio_cls  = {"high":"day-high","medium":"day-med","low":"day-low"}
    prio_icon = {"high":"🔴","medium":"🟡","low":"🟢"}

    for session in plan:
        cls  = prio_cls.get(session.priority,"day-med")
        icon = prio_icon.get(session.priority,"🟡")

        topic_chips = ""
        for tid in session.topics:
            nd = NODE_MAP.get(tid)
            if nd:
                m = mastery.get(tid, 0.0)
                mc2 = mastery_to_color(m)
                topic_chips += (f'<span style="background:var(--surface);border:1px solid {mc2}44;'
                                f'border-radius:20px;padding:3px 10px;font-family:var(--font-m);'
                                f'font-size:10px;color:{mc2};margin-right:6px">'
                                f'{nd.label} {m*100:.0f}%</span>')

        st.markdown(f"""<div class="day-card {cls}">
          <div style="display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:10px">
            <div>
              <div style="font-family:'Space Grotesk',sans-serif;font-size:16px;font-weight:600;
                   color:var(--text)">{icon} &nbsp;{session.day}</div>
              <div style="font-size:13px;color:var(--muted);margin-top:2px">{session.focus}</div>
            </div>
            <div style="font-family:var(--font-m);font-size:11px;color:var(--amber);
                 background:var(--amber-dim);border-radius:6px;padding:4px 10px;white-space:nowrap">
              {session.duration_min} min</div>
          </div>
          <div>{topic_chips}</div>
        </div>""", unsafe_allow_html=True)

    # Weak topics deep dive
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="eyebrow">Priority Focus Areas</div>', unsafe_allow_html=True)
    weak = sorted([(n, mastery.get(n.id,0)) for n in NODES],
                  key=lambda x: x[1])[:8]
    for nd2, m2 in weak:
        mc3 = mastery_to_color(m2)
        pct3 = int(m2*100)
        dc3  = DIFF_COLORS.get(nd2.difficulty,"#F5A623")
        st.markdown(f"""<div style="display:flex;align-items:center;gap:14px;padding:10px 0;
          border-bottom:1px solid var(--faint)">
          <div style="width:120px;flex-shrink:0">
            <div style="height:6px;background:var(--border);border-radius:3px;overflow:hidden">
              <div style="height:100%;width:{pct3}%;background:{mc3};border-radius:3px"></div></div>
            <div style="font-family:var(--font-m);font-size:10px;color:{mc3};margin-top:3px">{pct3}%</div>
          </div>
          <div style="flex:1">
            <div style="font-size:13px;font-weight:500;color:var(--text)">{nd2.label}</div>
            <div style="font-size:11px;color:var(--muted)">{nd2.subject} · Class {nd2.class_level}</div>
          </div>
          <span style="font-family:var(--font-m);font-size:10px;color:{dc3}">
            {'★'*nd2.difficulty}</span>
        </div>""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════
#  TAB 6 — ACHIEVEMENTS
# ═══════════════════════════════════════════════════════════════════════════
with t_achievements:
    unlocked = set(st.session_state.achievements)
    n_unlocked = len(unlocked)

    st.markdown(f"""<div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:24px">
      <div>
        <h2 style="font-family:'Space Grotesk',sans-serif;font-size:22px;font-weight:600;margin:0 0 4px">
          Achievements</h2>
        <p style="color:var(--muted);font-size:14px;margin:0">
          {n_unlocked} / {len(ACHIEVEMENTS)} unlocked &nbsp;·&nbsp; {n_unlocked/len(ACHIEVEMENTS)*100:.0f}% complete</p>
      </div>
      <div style="font-family:'Space Grotesk',sans-serif;font-size:32px;font-weight:700;color:var(--amber)">
        🏆 {n_unlocked}</div>
    </div>""", unsafe_allow_html=True)

    # Progress bar
    prog_pct_ach = n_unlocked / len(ACHIEVEMENTS)
    st.markdown(f"""<div style="margin-bottom:28px">
      <div class="xp-bar-track" style="height:10px">
        <div class="xp-bar-fill" style="width:{prog_pct_ach*100:.0f}%"></div></div>
    </div>""", unsafe_allow_html=True)

    # Group by rarity
    for rarity in ["legendary","epic","rare","common"]:
        group = [a for a in ACHIEVEMENTS if a.rarity == rarity]
        rc2, bg2 = RARITY_COLORS[rarity]
        emoji_r = {"legendary":"👑","epic":"💜","rare":"🔵","common":"⚪"}[rarity]
        st.markdown(f'<div class="eyebrow">{emoji_r} {rarity.title()}</div>', unsafe_allow_html=True)

        cols_ach = st.columns(2)
        for j, ach in enumerate(group):
            is_done = ach.id in unlocked
            border_col = rc2 if is_done else "#1E3058"
            bg_col     = bg2 if is_done else "var(--card)"
            opacity    = "1" if is_done else ".45"
            lock_icon  = ach.icon if is_done else "🔒"
            with cols_ach[j%2]:
                st.markdown(f"""<div class="ach" style="background:{bg_col};border-color:{border_col};opacity:{opacity}">
                  <div class="ach-icon">{lock_icon}</div>
                  <div>
                    <div class="ach-name" style="color:{'var(--text)' if is_done else 'var(--muted)'}">{ach.name}</div>
                    <div class="ach-desc">{ach.desc}</div>
                  </div>
                  <div class="ach-xp" style="background:{bg2};color:{rc2};border:1px solid {border_col}">
                    +{ach.xp_reward} XP</div>
                </div>""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════
#  TAB 7 — SIMULATE
# ═══════════════════════════════════════════════════════════════════════════
with t_simulate:
    st.markdown("""<div style="margin-bottom:24px">
      <h2 style="font-family:'Space Grotesk',sans-serif;font-size:22px;font-weight:600;margin:0 0 6px">
        Agent Simulation</h2>
      <p style="color:var(--muted);font-size:14px;margin:0">
        Watch the RL policy navigate the knowledge graph. Behaviour-cloned student model responds
        with P(correct) = mastery × 0.7 + 0.3.</p></div>""", unsafe_allow_html=True)

    col_s1,col_s2,col_s3 = st.columns(3)
    with col_s1: n_steps = st.slider("Steps",20,150,60,step=10)
    with col_s2: start_lvl = st.selectbox("Starting level",
        ["Complete beginner","Some basics","Intermediate"])
    with col_s3:
        st.markdown("""<div style="background:var(--card);border:1px solid var(--border);
          border-radius:8px;padding:14px;font-family:var(--font-m);font-size:11px;
          color:var(--muted);margin-top:26px;line-height:1.8">
          <span style="color:var(--amber)">ε</span> = 0.10 (exploration)<br>
          <span style="color:var(--amber)">threshold</span> = 0.85 mastery</div>""",
          unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("▶ &nbsp; Run Simulation"):
        init_m2 = {}
        if start_lvl == "Some basics":
            for nd in NODES:
                if nd.difficulty<=2: init_m2[nd.id] = random.uniform(.3,.6)
        elif start_lvl == "Intermediate":
            for nd in NODES:
                if nd.difficulty<=3: init_m2[nd.id] = random.uniform(.4,.75)

        with st.spinner("Simulating..."):
            traj2 = simulate_trajectory(init_m2, n_steps)

        if not traj2:
            st.warning("No steps generated.")
        else:
            tdf3 = pd.DataFrame(traj2)
            st.markdown(f"""<div class="kpi-grid kpi-grid-4">
              <div class="kpi"><div class="kpi-val">{n_steps}</div><div class="kpi-lbl">Steps</div></div>
              <div class="kpi"><div class="kpi-val" style="color:var(--teal)">{tdf3['correct'].mean()*100:.1f}%</div><div class="kpi-lbl">Accuracy</div></div>
              <div class="kpi"><div class="kpi-val" style="color:var(--amber)">{tdf3['reward'].mean():.3f}</div><div class="kpi-lbl">Avg Reward</div></div>
              <div class="kpi"><div class="kpi-val" style="color:var(--purple)">{tdf3['topic_id'].nunique()}</div><div class="kpi-lbl">Topics</div></div>
            </div>""", unsafe_allow_html=True)

            fig_sim2 = make_subplots(rows=2,cols=2,
                subplot_titles=["Reward per Step","Mastery Gain Distribution",
                                "Action Types","Topics Covered"],
                vertical_spacing=.20,horizontal_spacing=.12)
            smooth3 = tdf3["reward"].rolling(5,min_periods=1).mean()
            fig_sim2.add_trace(go.Scatter(x=tdf3["step"],y=tdf3["reward"],mode="markers",
                marker=dict(size=3,color="#1E3058"),showlegend=False),row=1,col=1)
            fig_sim2.add_trace(go.Scatter(x=tdf3["step"],y=smooth3,
                line=dict(color="#F5A623",width=2),showlegend=False),row=1,col=1)
            gains3 = (tdf3["mastery_after"]-tdf3["mastery_before"])*100
            fig_sim2.add_trace(go.Histogram(x=gains3,nbinsx=20,marker_color="#00E5C3",
                marker_line_width=0,showlegend=False),row=1,col=2)
            ac3 = tdf3["action_type"].value_counts()
            fig_sim2.add_trace(go.Bar(x=ac3.index,y=ac3.values,
                marker_color=["#A78BFA","#60A5FA","#00E5C3","#F5A623"][:len(ac3)],
                marker_line_width=0,showlegend=False),row=2,col=1)
            seen3,cum3 = set(),[]
            for _,rt in tdf3.iterrows():
                seen3.add(rt["topic_id"]); cum3.append(len(seen3))
            fig_sim2.add_trace(go.Scatter(x=tdf3["step"],y=cum3,
                line=dict(color="#A78BFA",width=2),
                fill="tozeroy",fillcolor=hex_to_rgba("#A78BFA",.08),
                showlegend=False),row=2,col=2)
            fig_sim2.update_layout(**CHART_LAYOUT,height=500)
            for k3 in vars(fig_sim2.layout):
                if k3.startswith(("xaxis","yaxis")):
                    try: getattr(fig_sim2.layout,k3).update(gridcolor="#1E3058")
                    except: pass
            fig_sim2.update_annotations(font=dict(color="#6B82A8",size=11,family="JetBrains Mono"))
            st.plotly_chart(fig_sim2, use_container_width=True)

            st.markdown('<div class="eyebrow">Trajectory Log</div>', unsafe_allow_html=True)
            disp3 = tdf3[["step","topic_label","correct","mastery_before","mastery_after",
                           "action_type","reward","reason"]].rename(columns={
                "step":"#","topic_label":"Topic","correct":"✓","mastery_before":"Before",
                "mastery_after":"After","action_type":"Action","reward":"Reward","reason":"Reason"})
            st.dataframe(disp3,height=340,use_container_width=True,hide_index=True,
                column_config={
                    "After": st.column_config.ProgressColumn("After",format="%.2f",min_value=0,max_value=1),
                    "Before":st.column_config.NumberColumn("Before",format="%.2f"),
                    "Reward":st.column_config.NumberColumn("Reward",format="%+.3f")})
