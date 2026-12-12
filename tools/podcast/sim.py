import json
def run(P=400000, down=0.20, close=0.03, rate=0.065, appr=0.035, tax=0.011, maint=0.01, ins0=1800, ins_g=0.03,
        rent0=2200, rent_g=0.035, ret=0.07, sell=0.06, invest_diff=True, yrs=30):
    loan=P*(1-down); r=rate/12; n=30*12; pay=loan*r/(1-(1+r)**-n)
    bal=loan; val=P; rent=rent0; ins=ins0; renter=P*(down+close); owner_inv=0.0
    mr=(1+ret)**(1/12)-1
    res=[{"y":0,"renter":renter,"owner":val*(1-sell)-bal}]
    for m in range(1,yrs*12+1):
        interest=bal*r; bal-=pay-interest
        oc=pay+val*(tax+maint)/12+ins/12; diff=oc-rent
        renter=renter*(1+mr)+(max(diff,0) if invest_diff else 0)
        owner_inv=owner_inv*(1+mr)+max(-diff,0)
        val*=(1+appr)**(1/12)
        if m%12==0:
            rent*=1+rent_g; ins*=1+ins_g
            res.append({"y":m//12,"renter":renter,"owner":val*(1-sell)-max(bal,0)+owner_inv})
    return pay,res
out={}
for name,kw in {"base":{},"rate4":{"rate":0.04},"appr2":{"appr":0.02},"spend":{"invest_diff":False}}.items():
    pay,res=run(**kw)
    out[name]={"pay":round(pay),"series":[{k:(round(v) if k!="y" else v) for k,v in d.items()} for d in res]}
    s=res; cross=next((d["y"] for d in s[1:] if d["owner"]>=d["renter"]),None)
    print(name,round(pay),"y5",round(s[5]["renter"]),round(s[5]["owner"]),"y10",round(s[10]["renter"]),round(s[10]["owner"]),"y30",round(s[30]["renter"]),round(s[30]["owner"]),"cross",cross)
json.dump(out,open("src/sim.json","w"))
