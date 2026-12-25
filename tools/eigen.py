"""Laedt ein Programm als eigene Kopie, damit eine Variante Masse aendern kann, ohne das laufende Format zu beruehren."""
import importlib.util, os


def kopie(name, neu, **werte):
    sp = importlib.util.spec_from_file_location(neu, os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    for k, v in werte.items(): setattr(m, k, v)
    return m
