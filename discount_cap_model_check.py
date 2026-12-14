# Python check of the Tableau Discount Cap What-If Model.
# Rebuilds every calculated field so the Tableau numbers can be verified.
# Khang Tran
import pandas as pd, numpy as np
f = "data/Sample - Superstore.xls"   # Tableau sample data (Orders sheet)
d=pd.read_excel(f,"Orders")
def run(d,cap=0.20,loss=0.02):
    x=d.copy()
    x["List Price"]=x.Sales/(1-x.Discount)
    x["Cost"]=x.Sales-x.Profit
    x["New Discount"]=np.minimum(x.Discount,cap)
    x["Points Removed"]=(x.Discount-x["New Discount"])*100
    x["Volume Kept"]=np.maximum(0,1-loss*x["Points Removed"])
    x["New Sales"]=x["List Price"]*(1-x["New Discount"])*x["Volume Kept"]
    x["New Cost"]=x.Cost*x["Volume Kept"]
    x["New Profit"]=x["New Sales"]-x["New Cost"]
    x["Affected"]=x.Discount>cap
    return x
def band(v):
    return "0%" if v==0 else "1-10%" if v<=0.10 else "11-20%" if v<=0.20 else "21-30%" if v<=0.30 else "31-50%" if v<=0.50 else "51-80%"
if __name__=="__main__":
    x=run(d); x["Band"]=x.Discount.apply(band)
    k=pd.Series({"Sales":x.Sales.sum(),"New Sales":x["New Sales"].sum(),"Profit":x.Profit.sum(),"New Profit":x["New Profit"].sum()})
    k["Margin"]=k.Profit/k.Sales; k["New Margin"]=k["New Profit"]/k["New Sales"]; print(k.round(4)); print("affected lines",x.Affected.sum())
    for g in ["Band","Region","Sub-Category","Category"]:
        t=x.groupby(g)[["Sales","Profit","New Sales","New Profit"]].sum(); t["Change"]=t["New Profit"]-t.Profit
        t["Margin%"]=t.Profit/t.Sales*100; t["New Margin%"]=t["New Profit"]/t["New Sales"]*100
        print(t.sort_values("Change").round(1))
    grid=pd.DataFrame({f"{int(l*100)}%/pt":[run(d,c,l)["New Profit"].sum()/1000 for c in [0.1,0.15,0.2,0.25,0.3]] for l in [0.01,0.02,0.03,0.05]},index=["10%","15%","20%","25%","30%"]).round(0)
    print(grid)
