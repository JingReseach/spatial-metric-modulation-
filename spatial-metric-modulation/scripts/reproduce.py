"""Reproduce the published numerical companions and their static curves.
All calculations and CSV values use SI unless the header explicitly gives another unit.
The original standalone HTML remains unchanged.
"""
import csv
import json
import math
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
DATA, FIG = ROOT / "data", ROOT / "figures"
DATA.mkdir(exist_ok=True)
FIG.mkdir(exist_ok=True)
G, D0, ME0, MM0, RE0, RM0 = 6.67430e-11, 384400000., 5.9722e24, 7.342e22, 6371000., 1737400.
B0, B1, N = .999, .05, 1600
def coefficient(beta):
    if not 0 <= beta < 1:
        raise ValueError("beta must satisfy 0 <= beta < 1")
    return 1/(1-beta*beta)

def write(name, fields, rows):
    with (DATA / name).open("w", newline="", encoding="utf-8") as f:
        writer=csv.writer(f)
        writer.writerow(fields)
        writer.writerows(rows)

def geometry(scale):
    d=D0*scale
    a=RE0*scale
    b=d-RM0*scale
    return dict(scale=scale,D=d,A=a,B=b,gap=b-a,ME=ME0*scale**3,MM=MM0*scale**3)

def escape(r,g):
    return math.sqrt(2*G*(g["ME"]/r+g["MM"]/(g["D"]-r)))

def ratio(r,beta,mode,g):
    return beta if mode=="adaptive" else beta*escape(r,g)/escape(g["A"],g)

def nodes(beta,mode,g,n=N):
    for i in range(n+1):
        t=i/n
        r=g["A"]+g["gap"]*t*t
        q=ratio(r,beta,mode,g)
        jac=2*g["gap"]*t
        w=1 if i in (0,n) else (4 if i%2 else 2)
        f=coefficient(q)
        y=math.sqrt(f)*jac
        yield i,t,r,q,f,jac,w,y,w*y/(3*n)
def length(beta,mode,g,n=N):
    if mode=="adaptive":
        return g["gap"]*math.sqrt(coefficient(beta))
    return math.fsum(row[-1] for row in nodes(beta,mode,g,n))
def reduction(l0,l1):
    return 100*(1-l1/l0)
def pure(beta0,beta1):
    f0,f1=coefficient(beta0),coefficient(beta1)
    gap=1/math.sqrt(f0)
    return f0,f1,gap,1.,gap*math.sqrt(f1),reduction(1.,gap*math.sqrt(f1))

def save(fig,name):
    fig.savefig(FIG/(name+".png"),dpi=180,bbox_inches="tight",metadata={"Software":None})
    plt.close(fig)
plt.rcParams.update({"figure.figsize":(8,4.7),"font.size":11,"axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,"grid.alpha":.18,"figure.facecolor":"white","axes.facecolor":"white"})
sweep=sorted(set([i/1000 for i in range(1000)]+[.9999,B0,B1]))
f0,f1,dx,l0,l1,c=pure(B0,B1)
write("pure-default.csv",["beta_initial","beta_final","F_initial","F_final","coordinate_gap_m","initial_length_m","final_length_m","reduction_percent"],[[B0,B1,f0,f1,dx,l0,l1,c]])
write("pure-ratio-sweep.csv",["beta","F","metric_length_m","reduction_percent_vs_initial","initial_beta","fixed_final_beta","reduction_percent_vs_variable_initial"],[[b,coefficient(b),dx*math.sqrt(coefficient(b)),reduction(1,dx*math.sqrt(coefficient(b))),B0,B1,pure(b,B1)[-1]] for b in sweep])
fig,ax=plt.subplots(1,2,figsize=(11,4.6))
ax[0].plot(sweep,[dx*math.sqrt(coefficient(b)) for b in sweep],color="#17658b")
ax[0].scatter([B0,B1],[l0,l1],color="#c37324",zorder=3)
ax[0].axhline(dx,ls="--",color="gray",label="Fixed coordinate gap")
ax[0].set(yscale="log",xlabel="Velocity ratio β",ylabel="Model length (m)",title="Fixed coordinate gap; initial length 1 m")
ax[0].legend()
ax[1].plot(sweep,[pure(b,B1)[-1] for b in sweep],color="#17658b")
ax[1].scatter([B0],[c],color="#c37324",zorder=3)
ax[1].annotate(f"{c:.5f}%",(B0,c),xytext=(-80,-20),textcoords="offset points")
ax[1].set(xlabel="Initial ratio β₀",ylabel="Relative reduction (%)",title="Final ratio fixed at 0.05")
fig.suptitle("Model 1 · Pure velocity-ratio metric",fontweight="bold")
fig.tight_layout()
save(fig,"pure")
summary=[["pure","uniform",dx,l0,l1,c]]
for name,scale,caption in [("scaled-earth-moon",1/D0,"Model 2 · One-metre Earth–Moon"),("full-scale-earth-moon",1.,"Model 3 · Full-scale Earth–Moon")]:
    g=geometry(scale)
    (DATA/(name+"-constants.json")).write_text(json.dumps({"G_m3_kg_s2":G,"beta_initial":B0,"beta_final":B1,"simpson_intervals":N,**g},indent=2)+"\n")
    modes=["adaptive","fixed"]
    rows=[]
    for mode in modes:
        start,end=length(B0,mode,g),length(B1,mode,g)
        summary.append([name,mode,g["gap"],start,end,reduction(start,end)])
        for label,beta in [("initial",B0),("final",B1)]:
            ns=list(nodes(beta,mode,g))
            write(f"{name}-{mode}-{label}-quadrature.csv",["i","t","r_m","local_beta","F","dr_dt_m","simpson_weight","integrand_m","weighted_contribution_m"],ns)
            for loc,r in [("A",g["A"]),("midpoint",(g["A"]+g["B"])/2),("B",g["B"])]:
                ve=escape(r,g); v=ve/beta if mode=="adaptive" else escape(g["A"],g)/beta
                rows.append([mode,label,loc,r,ve,v,ve/v,coefficient(ve/v)])
        if mode=="fixed":
            refined=length(B0,mode,g,N*4)
            assert abs(refined-start)/refined<1e-6
    write(name+"-probes.csv",["mode","state","location","r_m","escape_speed_m_s","input_speed_m_s","local_beta","F"],rows)
    rb=sorted(set([i/1000 for i in range(1000)]+[B0,B1]))
    a0,fixed0=length(B0,"adaptive",g),length(B0,"fixed",g)
    out=[]
    for beta in rb:
        a,f=length(beta,"adaptive",g),length(beta,"fixed",g)
        out.append([beta,a,f,reduction(a0,a),reduction(fixed0,f)])
    write(name+"-ratio-sweep.csv",["reference_beta","adaptive_length_m","fixed_length_m","adaptive_reduction_percent","fixed_reduction_percent"],out)
    pos=[]
    for i in range(1001):
        u=i/1000
        r=g["A"]+u*g["gap"]
        ve=escape(r,g)
        pos.append([u,r,ve,ve/B0,ve/B1,escape(g["A"],g)/B0,escape(g["A"],g)/B1,B0,B1,ratio(r,B0,"fixed",g),ratio(r,B1,"fixed",g)])
    write(name+"-spatial-profile.csv",["fraction_A_to_B","r_m","escape_speed_m_s","adaptive_initial_v_m_s","adaptive_final_v_m_s","fixed_initial_v_m_s","fixed_final_v_m_s","adaptive_initial_beta","adaptive_final_beta","fixed_initial_beta","fixed_final_beta"],pos)
    fig,ax=plt.subplots(1,2,figsize=(11,4.6))
    ax[0].plot(rb,[x[3] for x in out],label="Adaptive",color="#17658b")
    ax[0].plot(rb,[x[4] for x in out],label="Fixed input",color="#c37324")
    ax[0].scatter([B1,B1],[reduction(a0,length(B1,"adaptive",g)),reduction(fixed0,length(B1,"fixed",g))],color=["#17658b","#c37324"])
    ax[0].set(xlabel="Final reference ratio β",ylabel="Relative reduction (%)",title="Initial reference ratio 0.999")
    ax[0].legend()
    ax[1].plot([x[0] for x in pos],[x[7] for x in pos],label="Adaptive initial",color="#17658b")
    ax[1].plot([x[0] for x in pos],[x[9] for x in pos],label="Fixed initial",color="#c37324")
    ax[1].plot([x[0] for x in pos],[x[8] for x in pos],label="Adaptive final",color="#17658b",ls="--")
    ax[1].plot([x[0] for x in pos],[x[10] for x in pos],label="Fixed final",color="#c37324",ls="--")
    ax[1].set(xlabel="Fraction of fixed interval (A to B)",ylabel="Local velocity ratio β(r)",title="Velocity-ratio spatial profiles")
    ax[1].legend(fontsize=9)
    fig.suptitle(caption,fontweight="bold")
    fig.tight_layout()
    save(fig,name)
write("summary.csv",["model","mode","coordinate_gap_m","initial_length_m","final_length_m","reduction_percent"],summary)
for row in summary:
    print(*row,sep=" | ")
assert all(abs(row[-1]-c)<1e-9 for row in summary if row[1] in ("uniform","adaptive"))
assert all(row[4]>=row[2] for row in summary)
print("All numerical assertions passed.")
