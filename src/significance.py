import scipy as stat
import pandas as pd
from basis import build_dataset
from forecast import weekly_detail

def dataset(cash_path, futures_path):
    old = build_dataset(cash_path, futures_path)
    old_3 = weekly_detail(old, "kansas_city_basis", 3)
    old_4 = weekly_detail(old, "kansas_city_basis", 4)
    df = pd.DataFrame({
        "Kansas_City_3yr_error": old_3["error"].dropna().abs(),
        "Kansas_City_4yr_error": old_4["error"].dropna().abs()
    })
    assert df.isna().sum().sum() == 0, "There are missing values in the df"
    assert len(df) == 920, "Missing values"
    return df

def significance_test(df):
    t_stat = stat.stats.ttest_rel(df["Kansas_City_3yr_error"], df["Kansas_City_4yr_error"])
    return t_stat



if __name__ == "__main__":
    df = dataset("data/raw/Grainpr.xlsx", "data/raw/cornfutures.xlsx")
    print(df.head())
    t_stat = significance_test(df)
    t_df =pd.DataFrame({
        "t_stat": [t_stat.statistic],
        "p_value": [t_stat.pvalue],
        "n": [len(df)]
    }) 
    t_df.to_excel("output/significance_test.xlsx", index = False)




