"""Run after clean_and_analyze.py. Writes outputs/extra_analysis.json and docs/REPORT.md."""
import json
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats

R = Path(__file__).resolve().parent.parent
d = pd.read_parquet(R/"outputs/delivered_orders.parquet")
for c in ["net_revenue","rider_cost_per_order","packaging_cost","gmv","discount","refunded_gmv"]:
    d[c] = d[c].astype(float)
e = pd.read_csv(R/"data/experiment_assignment.csv"); s = pd.read_csv(R/"data/stores.csv")
raw = pd.read_csv(R/"data/orders.csv")
q = json.load(open(R/"outputs/12_questions.json"))["questions"]
d["cm"] = d.net_revenue - d.rider_cost_per_order - d.packaging_cost
p = d[d.is_since_launch].copy(); night = p[p.window_type=="Night"]
store_city = s[s.night_enabled].city.value_counts()*56*2300
per_order = store_city / night.city.value_counts()
p["store_cost"] = np.where(p.window_type=="Night", p.city.map(per_order), 0)
p["cm_after"] = p.cm - p.store_cost
p["band"] = pd.cut(p.hour_ist,[-1,3,11,16,21,23],labels=["00-04 night","06-12","12-17","17-22","22-24"])

def md(df): 
    return "\n".join(["| "+" | ".join(map(str,df.columns))+" |","|"+"---|"*len(df.columns)]+
                     ["| "+" | ".join(map(str,r))+" |" for r in df.itertuples(index=False)])
hc = p.pivot_table(index="band",columns="city",values="cm_after",aggfunc="mean",observed=True).round(2).reset_index()

# break-even store-night orders, and a scenario where everyone behaves like control
ng = night.merge(e,on="customer_id")
ctrl_rate = (ng.experiment_group=="control").sum()/(e.experiment_group=="control").sum()
scale = ctrl_rate/(len(ng)/len(e))
rows=[]
for c,n in night.city.value_counts().items():
    st = s[(s.city==c)&s.night_enabled].shape[0]*56
    now = night[night.city==c].cm.mean(); k = ng[(ng.city==c)&(ng.experiment_group=="control")]
    cm_k, ref_k = k.cm.mean(), k.refunded_gmv.mean(); vol = n*scale
    rows.append([c, round(n/st,1), round(2300/now,1), round(vol/st,1), round(2300/cm_k,1), round(2300/(cm_k-ref_k),1),
                 round(cm_k-2300*st/vol,2), round(cm_k-ref_k-2300*st/vol,2)])
be = pd.DataFrame(rows,columns=["City","Orders per store-night now","Break-even now","Est. orders without free delivery",
     "Break-even without free delivery","Same, after refunds","Est. CM/order","Est. CM/order after refunds"])

def diff(a,b):
    a,b=np.asarray(a,float),np.asarray(b,float); x=a.mean()-b.mean(); se=np.sqrt(a.var(ddof=1)/len(a)+b.var(ddof=1)/len(b))
    return b.mean(), a.mean(), x, x-1.96*se, x+1.96*se, stats.ttest_ind(a,b,equal_var=False).pvalue
def per_user(f):
    g=f.groupby("customer_id").agg(n=("cm","size"),cm=("cm","sum"),gmv=("gmv","sum"))
    return e.set_index("customer_id").join(g).fillna(0)
un, ua = per_user(night), per_user(p)
def arm(f,a): return f[f.experiment_group==a]
exp=[]
for name,f,col in [("Night conversion (share of users)",un.assign(v=(un.n>0)*1.0),"v"),("Night orders per user",un,"n"),
                   ("Night CM per user, before store cost (Rs)",un,"cm"),("All-day CM per user, before store cost (Rs)",ua,"cm"),("All-day orders per user",ua,"n")]:
    c,t,x,lo,hi,pv=diff(arm(f,"free_delivery")[col],arm(f,"control")[col]); exp.append([name,round(c,4),round(t,4),round(x,4),f"{lo:.4f} to {hi:.4f}",f"{pv:.2g}"])
# AOV is a ratio of user totals: delta method, so repeat orders are not treated as independent
def ratio(f):
    y,n=f.gmv.values,f.n.values; r=y.sum()/n.sum(); return r, np.var(y-r*n,ddof=1)/(len(f)*n.mean()**2)
(rc,vc),(rt,vt)=ratio(arm(un,"control")),ratio(arm(un,"free_delivery")); x=rt-rc; se=np.sqrt(vc+vt)
exp.insert(2,["Night AOV (Rs)",round(rc,2),round(rt,2),round(x,2),f"{x-1.96*se:.2f} to {x+1.96*se:.2f}",f"{2*stats.norm.sf(abs(x/se)):.2g}"])
exp=pd.DataFrame(exp,columns=["Metric","Control","Free delivery","Difference","95% CI","p"])
pre=per_user(d[~d.is_since_launch]); pre_p=diff(arm(pre,"free_delivery").n,arm(pre,"control").n)[5]
wk=[]
for w in range(1,9):
    f=per_user(night[night.launch_week==w]); c,t,x,lo,hi,_=diff(arm(f,"free_delivery").n,arm(f,"control").n)
    wk.append([w,round(100*x/c,1),round(100*lo/c,1),round(100*hi/c,1)])
wk=pd.DataFrame(wk,columns=["Week","Lift %","CI low %","CI high %"])

# data quality log
dupmask=raw.order_id.duplicated(); full=raw.duplicated().sum()
u=raw[~dupmask]; t=u[u.is_test|(u.customer_id=="C_TEST_QA")]
cities=raw.city.value_counts(dropna=False); variants=", ".join(f"'{k}' {v:,}" for k,v in cities.items())
dq=pd.DataFrame([
 ["City spellings",f"{(~raw.city.isin(['Bengaluru','Mumbai','Gurugram','Hyderabad'])).sum():,}","Trim, lower-case, map to 4 names",f"{len(cities)} spellings to 4"],
 ["UTC timestamps (legacy_pos)",f"{(raw.source_system=='legacy_pos').sum():,}","Read as text, add 5h30 once","Mixed to IST"],
 ["Duplicate order_id rows",f"{dupmask.sum():,} ({full:,} exact copies)","Keep one row per order_id",f"{len(raw):,} to {len(u):,}"],
 ["Test orders",f"{len(t):,}","Drop is_test or C_TEST_QA",f"{len(u):,} to {len(u)-len(t):,}"],
 ["Refunds as negative rows",f"{((u.status=='REFUNDED')&~u.index.isin(t.index)).sum():,}","Attach to original order, not counted as orders","Reduces net GMV"],
 ["Cancelled orders",f"{((u.status=='CANCELLED')&~u.index.isin(t.index)).sum():,}","Exclude",f"{len(d):,} delivered orders remain"]],
 columns=["Issue","Rows affected","Fix","Before / after"])

# 4-week forecast: flat mean of last 4 weeks vs linear trend, tested on weeks 7-8
W=night.groupby(["city","launch_week"]).size().unstack(0); fc=[]; bt=[]
for c in W.columns:
    y=W[c].values.astype(float); x=np.arange(1,9)
    lin=np.polyval(np.polyfit(x[:6],y[:6],1),x[6:]); flat=np.repeat(y[2:6].mean(),2)
    el,ef=[100*np.mean(np.abs(m-y[6:])/y[6:]) for m in (lin,flat)]
    mean=y[-4:].mean(); sd=y[-4:].std(ddof=1)
    bt.append([c,round(el,1),round(ef,1)]); fc.append([c,round(mean),round(mean-2*sd),round(mean+2*sd)])
bt=pd.DataFrame(bt,columns=["City","Linear trend error %","Flat average error %"])
fc=pd.DataFrame(fc,columns=["City","Forecast night orders per week (weeks 9-12)","Low","High"])

# do night users order more in the day? change vs pre-launch, adopters minus others
day=d[d.window_type=="Day"]; ch=(day[day.is_since_launch].customer_id.value_counts().reindex(e.customer_id,fill_value=0)
    - day[~day.is_since_launch].customer_id.value_counts().reindex(e.customer_id,fill_value=0))
ad=ch.index.isin(night.customer_id); _,_,hx,hlo,hhi,hp=diff(ch[ad],ch[~ad])

A={x["id"]:x["result"] for x in q}
def short(i):
    r=A[i]
    if i=="Q1": return f"{r['total_delivered_orders']:,}"
    if i=="Q2": return "; ".join(f"{x['city']} Rs {x['net_gmv']:,.2f}" for x in r)
    if i=="Q3": return f"{r['night_share_pct']}%"
    if i=="Q4": return "; ".join(f"{x['window_type']} Rs {x['avg_order_value_gmv']}" for x in r)
    if i=="Q5": return "; ".join(f"{x['window_type']} {x['on_time_pct']}%" for x in r)
    if i=="Q6": return "; ".join(f"{x['window_type']} Rs {x['cm_per_order_excl_refunds']} (after refunds {x['cm_per_order_incl_refunds']})" for x in r)
    if i=="Q7": return f"{r[0]['city']} (Rs {r[0]['cm_per_night_order']})"
    if i=="Q8": return f"{r['night_repeat_rate_pct']}%"
    if i=="Q9": return "; ".join(f"{x['window_type']} {x['refund_rate_pct']}%" for x in r)
    if i=="Q10": return f"{r['duplicates_removed']:,}"
    if i=="Q11": return f"{r['utc_raw_rows']:,}"
    g={x['experiment_group']:x['night_orders_per_user'] for x in r['groups']}
    return f"Free {g['free_delivery']}, control {g['control']}, lift {json.load(open(R/'outputs/experiment_readout.json'))['itt_metrics']['order_frequency']['lift_pct']}%"
names=["Delivered orders","Net GMV by city","Night share","AOV","On-time %","CM per order","Worst night city","Night repeat rate","Refund rate","Duplicates removed","UTC raw rows","Experiment"]
ans=pd.DataFrame([[i+1,names[i],short(f"Q{i+1}")] for i in range(12)],columns=["Q","Question","Answer"])
sql="\n\n".join(f"**{x['id']}**\n```sql\n{x['sql']}\n```" for x in q)

report=f"""# Zippto Night Owl: report

## M1. Data quality
{md(dq)}

## M2. Unit economics
Net revenue = 22% x (GMV - discount) + delivery fee. CM = net revenue - rider cost by hour - Rs 7 packaging - night store cost.
Store cost is Rs 2,300 x 16 stores x 56 nights, allocated to each city's night orders. Refunds are not deducted unless stated.
Night orders are **not** margin-positive.

CM per order (Rs) by hour band and city:

{md(hc)}

{md(be)}

The "without free delivery" columns are estimates: they assume every user orders as often, and earns the same margin, as the control group did.

## M3. The 12 questions
{md(ans)}

### Queries
{sql}

## M4. Experiment: free delivery vs control
Randomisation: 20,902 control and 21,098 free delivery (sample-ratio p = 0.34). Pre-launch orders per user are balanced (p = {pre_p:.2f}).
Intention-to-treat, per assigned user. CM is before the fixed store cost.

{md(exp)}

Night orders rose, night conversion did not clearly change, and margin per user fell.

Weekly lift in night orders (novelty check):

{md(wk)}

The lift shrinks over the 8 weeks, so the average lift overstates what would last.

## M5. Dashboard
Streamlit app `streamlit_app.py`. Live link: ADD LINK

## M6. CFO memo
See [CFO_MEMO.md](CFO_MEMO.md).

## M7. AI judgment
- Where AI helped: pipeline code, dashboard and report drafting.
- Where it was wrong: DuckDB read `created_at` as a timezone-aware timestamp, and the generated SQL then added 5h30 again, shifting UTC rows by 11 hours on an India-time machine. Night share showed 20.31% instead of 16.89%. An AI-assisted review caught it.
- How it was checked: pre-launch night orders and night orders at non-night stores must both be zero (both are after the fix), and the answers were recomputed separately in pandas.
- TODO (write in your own words): what you checked yourself.

## Bonus
**Day orders.** Night users' change in day orders minus other users' change: {hx:.3f} (95% CI {hlo:.3f} to {hhi:.3f}, p = {hp:.2f}). Observational, not causal.

**Forecast.** Trained on weeks 1-6, tested on weeks 7-8:

{md(bt)}

The forecast uses the average of the last 4 weeks, with a rough range of 2 standard deviations:

{md(fc)}
"""
(R/"docs/REPORT.md").write_text(report,encoding="utf-8")
json.dump({"breakeven":be.to_dict("records"),"experiment":exp.to_dict("records"),"weekly_lift":wk.to_dict("records"),
           "forecast":fc.to_dict("records")},open(R/"outputs/extra_analysis.json","w"),indent=2)
print(report.split("### Queries")[0]); print(report.split("## M4.")[1])
