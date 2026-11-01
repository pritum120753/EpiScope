"""Deterministic chunked synthetic encounter generator for the EpiScope prototype."""
import argparse, csv, hashlib, os, random
from datetime import date, timedelta
import numpy as np

DISTRICTS = [
    "Bagerhat", "Bandarban", "Barguna", "Barisal", "Bhola",
    "Bogra", "Brahamanbaria", "Chandpur", "Chittagong", "Chuadanga",
    "Comilla", "Cox's Bazar", "Dhaka", "Dinajpur", "Faridpur",
    "Feni", "Gaibandha", "Gazipur", "Gopalganj", "Habiganj",
    "Jamalpur", "Jessore", "Jhalokati", "Jhenaidah", "Joypurhat",
    "Khagrachhari", "Khulna", "Kishoreganj", "Kurigram", "Kushtia",
    "Lakshmipur", "Lalmonirhat", "Madaripur", "Magura", "Manikganj",
    "Maulvibazar", "Meherpur", "Munshiganj", "Mymensingh", "Naogaon",
    "Narail", "Narayanganj", "Narsingdi", "Natore", "Nawabganj",
    "Netrakona", "Nilphamari", "Noakhali", "Pabna", "Panchagarh",
    "Patuakhali", "Pirojpur", "Rajbari", "Rajshahi", "Rangamati",
    "Rangpur", "Satkhira", "Shariatpur", "Sherpur", "Sirajganj",
    "Sunamganj", "Sylhet", "Tangail", "Thakurgaon"
]
print("Total districts:", len(DISTRICTS))
print("Unique districts:", len(set(DISTRICTS)))
DISEASES = [("DENGUE","A90"),("DIARRHOEA","A09"),("ILI","J11"),("MALARIA","B50")]
FACILITIES = [f"FAC{i:04d}" for i in range(1, 701)]

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--output", default="data/raw/encounters.csv")
    p.add_argument("--rows", type=int, default=None)
    p.add_argument("--scale", type=float, default=0.01, help="SF=1 targets 25,000,000 rows")
    p.add_argument("--seed", type=int, default=4345)
    p.add_argument("--start", default="2021-01-01")
    p.add_argument("--end", default="2025-12-31")
    p.add_argument("--chunk-size", type=int, default=100000)
    p.add_argument("--id-offset", type=int, default=0)
    a=p.parse_args()
    n=a.rows if a.rows is not None else max(1000, int(25_000_000*a.scale))
    if n < 1: raise SystemExit("rows must be positive")
    random.seed(a.seed); rng=np.random.default_rng(a.seed)
    start=date.fromisoformat(a.start); end=date.fromisoformat(a.end)
    span=(end-start).days
    os.makedirs(os.path.dirname(a.output) or ".", exist_ok=True)
    headers=["encounter_id","patient_id","district","facility_id","disease","icd10","onset_date","report_date","age","sex","lab_confirmed","admitted","outcome","batch_id"]
    # Chunking avoids holding the full synthetic data set in memory.
    with open(a.output,"w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=headers); w.writeheader()
        for offset in range(0,n,a.chunk_size):
            batch=min(a.chunk_size,n-offset); rows=[]
            for j in range(batch):
                idx=a.id_offset + offset + j
                dcode,icd=DISEASES[int(rng.choice(4,p=[.48,.28,.19,.05]))]
                # Disease-specific seasonal signal plus district heterogeneity.
                day=int(rng.integers(0,span+1)); onset=start+timedelta(days=day)
                month=onset.month
                seasonal=1.0
                if dcode=="DENGUE": seasonal=2.8 if month in (7,8,9,10) else 0.7
                elif dcode=="DIARRHOEA": seasonal=1.7 if month in (4,5,6) else 0.9
                elif dcode=="ILI": seasonal=1.5 if month in (12,1,2) else 0.85
                elif dcode=="MALARIA": seasonal=2.3 if month in (5,6,7,8) else 0.55
                # Random delay 0-21 days, right-skewed.
                delay=min(21,int(rng.gamma(shape=1.5,scale=2.3)))
                report=onset+timedelta(days=delay)
                district=DISTRICTS[int(rng.integers(0,len(DISTRICTS)))]
                # Slightly more malaria in Hill Tracts.
                if dcode=="MALARIA" and rng.random()<0.35: district=random.choice(["Bandarban","Rangamati","Khagrachhari"])
                age=int(np.clip(rng.normal(29,19),-2,105))
                sex=random.choice(["F","M","U"])
                severe=rng.random() < min(.45,.025*seasonal)
                admitted=bool(severe and rng.random()<.65)
                lab=bool(rng.random() < .28)
                outcome="ADMITTED" if admitted else ("RECOVERED" if rng.random()<.94 else "UNKNOWN")
                facility=random.choice(FACILITIES)
                # Inject a small number of deliberate defects for quality pipeline testing.
                if rng.random()<.005: facility="ORPHAN_"+str(idx)
                if rng.random()<.01: age= random.choice([-4,130])
                eid=f"ENC{idx:012d}"
                if idx>0 and rng.random()<.02: eid=f"ENC{idx-1:012d}"  # deliberate duplicate IDs
                pid=hashlib.sha256(f"synthetic-patient-{int(rng.integers(0, max(1,n//3)))}".encode()).hexdigest()[:20]
                rows.append({"encounter_id":eid,"patient_id":pid,"district":district,"facility_id":facility,
                  "disease":dcode,"icd10":icd,"onset_date":onset.isoformat(),"report_date":report.isoformat(),
                  "age":age,"sex":sex,"lab_confirmed":str(lab).lower(),"admitted":str(admitted).lower(),
                  "outcome":outcome,"batch_id":f"seed_{a.seed}"})
            w.writerows(rows)
    print(f"Generated {n:,} synthetic rows at {a.output}; seed={a.seed}; scale={a.scale}")

if __name__=="__main__": main()
