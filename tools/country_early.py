"""Test «early» (21.12.2026, Idee aus der Zusammenarbeit mit Antigravity): erstes Aus unter 1,25 s, zweites unter 2,6 s: nur andere Startwerte. Ehrliche Simulation wie country_glow."""
import country_glow as G
def make(ep, out, preview=None): return G.make(dict(ep, early=True), out, preview)
