"""Spot It Fast – A/B «flip» (Viral Radar 20.12.2026): gleiches Raster, gleiche 3 Runden, aber alle Emojis sind gleich und eines ist gespiegelt, gekippt oder auf dem Kopf."""
import glowkit as K, spotit_glow as G
T = ["One Emoji Is Turned – Find It In 5 Seconds 👀", "Same Emoji, But One Is Flipped – 3 Rounds 🔍", "Which One Is Upside Down? 3 Grids, 3 Finds 🙃", "All The Same… Except One Is Turned 👀", "Find The Flipped One Before The Timer Ends ⏱️",
     "One Of 80 Is Facing The Wrong Way 🔍", "Can You Find The Emoji That Got Turned? ⏱️", "Left, Right Or Upside Down? Find The Odd One 👀", "Same Picture, Wrong Direction – Can You See It? 🔍", "Who Turned This Emoji? 3 Rounds, Getting Harder ⏱️",
     "Spot The One That Is Tipped Over 👀", "Flipped Emoji Test – Score Yourself /3 🔍",
     "Every Emoji Points The Same Way… Except One 👀", "Mirror, Mirror: Which Emoji Is Flipped? 🪞", "Turned By 90 Degrees – Find It Fast ⏱️", "One Of Them Fell Over – Which One? 🔍", "Spin Check: Find The Rotated Emoji 🔄", "Is It Mirrored Or Tipped? Find The Odd One 👀"]


def make(ep, out, preview=None):
    n = ep["n"]
    if preview is None: K.render(G.Video(n, True), out)
    d = ("Every emoji in the grid is the same, but one is turned or flipped. Can you find it before the timer runs out? 3 rounds, each one harder. Comment your score (1/3, 2/3 or 3/3)! 👇\n\n"
         "Emoji: Noto Color Emoji (SIL Open Font License).\n\n#shorts #oddoneout #findthedifference #eyetest #puzzle")
    return {"title": T[(n + ep.get("tshift", 0)) % len(T)] + " #shorts", "description": d, "tags": ["odd one out", "find the emoji", "eye test", "find the difference", "puzzle", "brain game"], "kids": "no"}


if __name__ == "__main__": K.cli(lambda n: G.Video(n, True), lambda v: dict(dauer=v.dur, paare=[(r["a"], r["fl"], r["odd"]) for r in v.rounds], rang=[(round(x[0], 1), x[1], x[3]) for x in G.ranked(True)]))
