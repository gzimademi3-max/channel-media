"""Test «early» (21.12.2026, Idee aus der Zusammenarbeit mit Antigravity): erste rote Linie früher (rund 3 s statt 5–7 s): vorne 3 Stiftreihen weniger, dafür kurz vor dem Ziel. Ehrliche Simulation wie marble_glow."""
import marble_glow as G
def make(ep, out, preview=None): return G.make(dict(ep, early=True), out, preview)
