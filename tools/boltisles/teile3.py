s=open('teile2.py').read()
s=s.replace("('werfer','faust','propeller')","('rollen','saug','hammer','antenne','magnet','haken','duesen')").replace("if(t==='propeller'){","if(t==='rollen'||t==='saug'||t==='duesen'){for(const b of g.A().bein)h.add(b);h.rotation.y=.65;}else if(t==='antenne'||t==='magnet'){h.add(g.A().kopf);h.rotation.y=.4;}else if(t==='propeller'){")
exec(compile(s,'t3','exec'))
