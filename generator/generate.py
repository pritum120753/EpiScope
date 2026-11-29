"""Deterministic chunked synthetic encounter generator for the EpiScope prototype."""

import argparse
import csv
import hashlib
import math
import os
import random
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
    "Sunamganj", "Sylhet", "Tangail", "Thakurgaon",
]

print("Total districts:", len(DISTRICTS))
print("Unique districts:", len(set(DISTRICTS)))

DISEASES = [
    ("DENGUE", "A90"),
    ("DIARRHOEA", "A09"),
    ("ILI", "J11"),
    ("MALARIA", "B50"),
]
FACILITIES = [f"FAC{i:04d}" for i in range(1, 701)]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="data/raw/encounters.csv")
    parser.add_argument("--rows", type=int, default=None)
    parser.add_argument(
        "--scale",
        type=float,
        default=0.01,
        help="SF=1 targets 25,000,000 rows",
    )
    parser.add_argument("--seed", type=int, default=4345)
    parser.add_argument("--start", default="2021-01-01")
    parser.add_argument("--end", default="2025-12-31")
    parser.add_argument("--chunk-size", type=int, default=100000)
    parser.add_argument("--id-offset", type=int, default=0)
    args = parser.parse_args()

    if args.rows is None:
        if not math.isfinite(args.scale) or args.scale <= 0:
            parser.error("--scale must be a finite positive number")
        row_count = max(1000, int(25_000_000 * args.scale))
    else:
        row_count = args.rows

    if row_count < 1:
        parser.error("--rows must be positive")
    if args.chunk_size < 1:
        parser.error("--chunk-size must be positive")
    if args.seed < 0:
        parser.error("--seed must be zero or greater")
    if args.id_offset < 0:
        parser.error("--id-offset must be zero or greater")

    try:
        start = date.fromisoformat(args.start)
        end = date.fromisoformat(args.end)
    except ValueError as exc:
        parser.error(f"--start and --end must be valid ISO dates: {exc}")
    if end < start:
        parser.error("--end must be on or after --start")

    random.seed(args.seed)
    rng = np.random.default_rng(args.seed)
    span = (end - start).days

    os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)
    headers = [
        "encounter_id",
        "patient_id",
        "district",
        "facility_id",
        "disease",
        "icd10",
        "onset_date",
        "report_date",
        "age",
        "sex",
        "lab_confirmed",
        "admitted",
        "outcome",
        "batch_id",
    ]

    # Chunking avoids holding the full synthetic data set in memory.
    with open(args.output, "w", newline="", encoding="utf-8") as output_file:
        writer = csv.DictWriter(output_file, fieldnames=headers)
        writer.writeheader()

        for offset in range(0, row_count, args.chunk_size):
            batch_size = min(args.chunk_size, row_count - offset)
            rows = []

            for j in range(batch_size):
                idx = args.id_offset + offset + j
                disease, icd10 = DISEASES[
                    int(rng.choice(4, p=[0.48, 0.28, 0.19, 0.05]))
                ]

                # Disease-specific seasonal signal plus district heterogeneity.
                day = int(rng.integers(0, span + 1))
                onset = start + timedelta(days=day)
                month = onset.month
                seasonal = 1.0

                if disease == "DENGUE":
                    seasonal = 2.8 if month in (7, 8, 9, 10) else 0.7
                elif disease == "DIARRHOEA":
                    seasonal = 1.7 if month in (4, 5, 6) else 0.9
                elif disease == "ILI":
                    seasonal = 1.5 if month in (12, 1, 2) else 0.85
                elif disease == "MALARIA":
                    seasonal = 2.3 if month in (5, 6, 7, 8) else 0.55

                # Random delay 0-21 days, right-skewed.
                delay = min(21, int(rng.gamma(shape=1.5, scale=2.3)))
                report = onset + timedelta(days=delay)
                district = DISTRICTS[int(rng.integers(0, len(DISTRICTS)))]

                # Slightly more malaria in Hill Tracts.
                if disease == "MALARIA" and rng.random() < 0.35:
                    district = random.choice(
                        ["Bandarban", "Rangamati", "Khagrachhari"]
                    )

                age = int(np.clip(rng.normal(29, 19), -2, 105))
                sex = random.choice(["F", "M", "U"])
                severe = rng.random() < min(0.45, 0.025 * seasonal)
                admitted = bool(severe and rng.random() < 0.65)
                lab_confirmed = bool(rng.random() < 0.28)
                outcome = (
                    "ADMITTED"
                    if admitted
                    else ("RECOVERED" if rng.random() < 0.94 else "UNKNOWN")
                )
                facility = random.choice(FACILITIES)

                # Inject a small number of deliberate defects for quality pipeline testing.
                if rng.random() < 0.005:
                    facility = "ORPHAN_" + str(idx)
                if rng.random() < 0.01:
                    age = random.choice([-4, 130])

                encounter_id = f"ENC{idx:012d}"
                if idx > 0 and rng.random() < 0.02:
                    encounter_id = f"ENC{idx - 1:012d}"  # deliberate duplicate IDs

                patient_id = hashlib.sha256(
                    (
                        "synthetic-patient-"
                        f"{int(rng.integers(0, max(1, row_count // 3)))}"
                    ).encode()
                ).hexdigest()[:20]

                rows.append(
                    {
                        "encounter_id": encounter_id,
                        "patient_id": patient_id,
                        "district": district,
                        "facility_id": facility,
                        "disease": disease,
                        "icd10": icd10,
                        "onset_date": onset.isoformat(),
                        "report_date": report.isoformat(),
                        "age": age,
                        "sex": sex,
                        "lab_confirmed": str(lab_confirmed).lower(),
                        "admitted": str(admitted).lower(),
                        "outcome": outcome,
                        "batch_id": f"seed_{args.seed}",
                    }
                )

            writer.writerows(rows)

    print(
        f"Generated {row_count:,} synthetic rows at {args.output}; "
        f"seed={args.seed}; scale={args.scale}"
    )


if __name__ == "__main__":
    main()
