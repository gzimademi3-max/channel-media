"""The Bounce Lab – nur «Ball wächst» (bounce_glow2 «grow», unverändert). Eigene Nummern: n -> 2n, damit das Verdoppeln (bounce_mehr) und das Wachsen getrennt zählen."""
import glowkit as K, bounce_glow2 as G
def make(ep, out, preview=None): return G.make(dict(ep, n=2 * ep["n"]), out, preview)
