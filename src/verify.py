from simulate import work
import pandas as pd

x = pd.read_csv("raw.csv", float_precision="round_trip")
for seed in [1, 373, 1307, 2500, 5000]:
    for d in x.dist.unique():
        sample = x[(x.seed == seed) & (x.dist == d)].reset_index(drop=True)
        new = pd.DataFrame(work((seed, d)))
        new["pen"] = pd.to_numeric(new.pen)
        pd.testing.assert_frame_equal(
            sample, new, check_dtype=False, atol=1e-12, rtol=1e-12
        )
print("Replay checks passed")
