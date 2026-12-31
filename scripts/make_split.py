import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold

m = pd.read_csv("image_metadata_private.csv")
ok = m["match_quality"].isin(["MATCH", "AMBIGUOUS_CLOSE"]) & m["raw_file"].notna()
m["group_id"] = np.where(
    ok, m["species"] + "|" + m["raw_file"].astype(str),
    "single|" + m["species"] + "|" + m["class"] + "|" + m["v3_file"].astype(str))
m["strat"] = m["species"] + "|" + m["class"]

sgkf = StratifiedGroupKFold(n_splits=7, shuffle=True, random_state=42)
m["split"] = "train"
folds = list(sgkf.split(m, m["strat"], m["group_id"]))
m.loc[m.index[folds[0][1]], "split"] = "test"
m.loc[m.index[folds[1][1]], "split"] = "val"

m[["species", "class", "v3_file", "group_id", "split"]].to_csv("split_groups.csv", index=False)

print(pd.crosstab(m["species"], m["split"], margins=True))
g = m.groupby("group_id")["split"].nunique()
print("একাধিক split-এ পড়া group:", int((g > 1).sum()))
print(pd.crosstab(m["strat"], m["split"]))