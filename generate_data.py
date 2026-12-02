from pathlib import Path
import numpy as np
import pandas as pd

RANDOM_SEED = 42
NUM_PARTICIPANTS = 30

DATA_PATH = Path(__file__).resolve().parent / "data" / "experimental_data.csv"

def generate_experiment_data(num_participants: int = NUM_PARTICIPANTS, random_seed: int = RANDOM_SEED) -> pd.DataFrame: 
    rng = np.random.default_rng(random_seed)
    records = []
    for participant_id in range(1, num_participants + 1):
        participant_id = f"P{participant_id:03d}"

        baseline_time = rng.normal(45, 8)
        baseline_error = rng.poisson(3)
        baseline_satisfaction = rng.normal(3, 0.7)

        for interface in ["A", "B"]:
            if interface == "A":
                completion_time = baseline_time + rng.normal(0, 3)
                errors = baseline_error + rng.integers(0, 2)
                satisfaction = baseline_satisfaction + rng.normal(0, 0.4)
            else:
                completion_time = baseline_time - 8 + rng.normal(0, 3)
                errors = baseline_error - rng.integers(0, 3)
                satisfaction = baseline_satisfaction + 0.8 + rng.normal(0, 0.4)

            records.append({
                "participant_id": participant_id,
                "interface": interface,
                "completion_time": round(max(5, completion_time), 2),
                "errors": int(max(0, errors)),
                "satisfaction": int(np.clip(round(satisfaction), 1, 5))
            })
    return pd.DataFrame(records)

def main():
    df = generate_experiment_data()
    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(DATA_PATH, index=False)

    print(f"Data generated and saved to {DATA_PATH}")
    print(f"Total observations: {len(df)}")
    print(f"Unique participants: {df['participant_id'].nunique()}")

    print("\nDataset preview:")
    print(df.head(10).to_string(index=False))

if __name__ == "__main__":
    main()