"""
Knowledge Graph Visualization — Pyvis + Plotly fallback.
Zero matplotlib dependency (no background_gradient anywhere).
"""
from typing import Dict, Optional, List
import math


def mastery_to_color(m: float) -> str:
    if m < 0.20: return "#E24B4A"
    if m < 0.40: return "#EF9F27"
    if m < 0.60: return "#BA7517"
    if m < 0.80: return "#639922"
    return "#1D9E75"


def mastery_to_label(m: float) -> str:
    if m < 0.20: return "Not started"
    if m < 0.40: return "Beginner"
    if m < 0.60: return "Developing"
    if m < 0.80: return "Proficient"
    return "Mastered"


def hex_to_rgba(hex_color: str, alpha: float = 0.15) -> str:
    """Convert #RRGGBB to rgba() — safe for Plotly (which rejects 8-digit hex)."""
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2],16), int(h[2:4],16), int(h[4:6],16)
    return f"rgba({r},{g},{b},{alpha})"


def get_graph_stats(mastery: Dict[str, float]) -> Dict:
    from knowledge_graph import NODES
    total = len(NODES)
    mastered   = sum(1 for n in NODES if mastery.get(n.id,0) >= 0.85)
    proficient = sum(1 for n in NODES if 0.60 <= mastery.get(n.id,0) < 0.85)
    developing = sum(1 for n in NODES if 0.20 <= mastery.get(n.id,0) < 0.60)
    not_started= sum(1 for n in NODES if mastery.get(n.id,0) < 0.20)
    avg        = sum(mastery.get(n.id,0) for n in NODES) / total if total else 0
    return dict(total=total, mastered=mastered, proficient=proficient,
                developing=developing, not_started=not_started,
                avg_mastery=round(avg,3),
                completion_pct=round(mastered/total*100,1) if total else 0)


def generate_pyvis_html(mastery: Dict[str, float],
                        current_topic: Optional[str] = None) -> str:
    try:
        from pyvis.network import Network
    except ImportError:
        return "<p style='color:#8B949E'>pyvis not available — see Plotly graph below.</p>"

    from knowledge_graph import NODES, EDGES

    net = Network(height="520px", width="100%",
                  bgcolor="#0D1117", font_color="#C9D1D9", directed=True)
    net.set_options("""
    {"nodes":{"borderWidth":2,"shadow":{"enabled":true,"size":8},"font":{"size":11,"face":"IBM Plex Mono, monospace","color":"#E6EDF3"}},
     "edges":{"arrows":{"to":{"enabled":true,"scaleFactor":0.6}},"color":{"color":"#30363D","highlight":"#58A6FF"},"smooth":{"type":"cubicBezier"},"width":1.2},
     "physics":{"hierarchicalRepulsion":{"nodeDistance":140,"centralGravity":0.0,"springLength":100,"springConstant":0.01,"damping":0.09},"solver":"hierarchicalRepulsion","minVelocity":0.75},
     "layout":{"hierarchical":{"enabled":true,"direction":"UD","sortMethod":"directed","levelSeparation":100,"nodeSpacing":120}},
     "interaction":{"hover":true,"tooltipDelay":200,"navigationButtons":false}}
    """)

    for node in NODES:
        m  = mastery.get(node.id, 0.0)
        c  = mastery_to_color(m)
        sz = 18 + int(m * 14)
        is_curr = node.id == current_topic
        title = (f"<b style='color:{c}'>{node.label}</b><br>"
                 f"Subject: {node.subject} · Class {node.class_level}<br>"
                 f"Difficulty: {'★'*node.difficulty+'☆'*(5-node.difficulty)}<br>"
                 f"Bloom: {node.bloom_level}<br>"
                 f"Mastery: <b>{m*100:.0f}%</b> — {mastery_to_label(m)}")
        net.add_node(node.id, label=node.label, title=title,
                     color={"background": c+"33", "border": "#F0C040" if is_curr else c,
                            "highlight": {"background": c+"88", "border":"#F0C040"}},
                     size=sz, borderWidth=4 if is_curr else 1.5,
                     font={"size":10,"color":"#E6EDF3"})

    for src, dst in EDGES:
        net.add_edge(src, dst, color="#30363D")

    import tempfile, os
    with tempfile.NamedTemporaryFile(suffix=".html", delete=False, mode="w") as f:
        tmp = f.name
    net.save_graph(tmp)
    with open(tmp) as f:
        html = f.read()
    os.unlink(tmp)
    return html


def build_plotly_graph(mastery: Dict[str, float],
                       current_topic: Optional[str] = None):
    """Plotly fallback when Pyvis is unavailable."""
    import plotly.graph_objects as go
    from knowledge_graph import NODES, EDGES, NODE_MAP

    # Simple circular layout
    n  = len(NODES)
    pos = {}
    for i, node in enumerate(NODES):
        ang = 2 * math.pi * i / n
        # Arrange by class level as radius
        r = node.class_level / 12 * 3
        pos[node.id] = (r * math.cos(ang), r * math.sin(ang))

    ex, ey = [], []
    for src, dst in EDGES:
        if src in pos and dst in pos:
            x0,y0 = pos[src]; x1,y1 = pos[dst]
            ex += [x0, x1, None]; ey += [y0, y1, None]

    nx_ = [pos[n.id][0] for n in NODES]
    ny_ = [pos[n.id][1] for n in NODES]
    nc  = [mastery_to_color(mastery.get(n.id, 0.0)) for n in NODES]
    ns  = [14 + mastery.get(n.id, 0.0)*18 for n in NODES]
    nl  = [n.label for n in NODES]
    nt  = [f"{n.label}<br>Mastery: {mastery.get(n.id,0)*100:.0f}%<br>{mastery_to_label(mastery.get(n.id,0))}"
           for n in NODES]

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=ex, y=ey, mode="lines",
        line=dict(width=0.7, color="#2A4060"), hoverinfo="none", showlegend=False))
    fig.add_trace(go.Scatter(x=nx_, y=ny_, mode="markers+text",
        marker=dict(size=ns, color=nc, line=dict(width=1.5,
            color=["#F0C040" if n.id==current_topic else c for n,c in zip(NODES,nc)])),
        text=nl, textposition="top center",
        textfont=dict(size=8, color="#8B949E"),
        hovertext=nt, hoverinfo="text", showlegend=False))
    fig.update_layout(
        height=480, showlegend=False, paper_bgcolor="#0A0D12", plot_bgcolor="#0F1419",
        margin=dict(l=10,r=10,t=10,b=10),
        xaxis=dict(showgrid=False,showticklabels=False,zeroline=False),
        yaxis=dict(showgrid=False,showticklabels=False,zeroline=False),
    )
    return fig
