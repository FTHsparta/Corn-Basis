import scipy as stat
import pandas as pd
import numpy as np
from basis import build_dataset
from forecast import weekly_detail, modern_information_forecast, make_grid, optimize_lambda, MARKET
YEARS = [3, 4]

# def dataset(cash_path, futures_path):
#     old = build_dataset(cash_path, futures_path)
#     old_3 = weekly_detail(old, "kansas_city_basis", 3)
#     old_4 = weekly_detail(old, "kansas_city_basis", 4)
#     df = pd.DataFrame({
#         "Kansas_City_3yr_error": old_3["error"].dropna().abs(),
#         "Kansas_City_4yr_error": old_4["error"].dropna().abs()
#     })
#     assert df.isna().sum().sum() == 0, "There are missing values in the df"
#     assert len(df) == 920, "Missing values"
#     return df
def get_lambda(results, series, basis): #resuls is the optimized lambda function from forecast.py, series is what series the code is running on, and basis is what type of basis
    specific_lambda = results[(results["series"] == series) & (results["horizon"] == 16) & (results["basis"] == basis)] #filters for the specific lambda called with a horizon of 16
    return specific_lambda["optimal lambda"].iloc[0] #returns that number

def dataset(df, market, optimal_lambda_3, optimal_lambda_4): #grabs the build_dataset table, optimal 3-year lambda table, optimal 4-year lambda table,  

    three = modern_information_forecast(df, 16, f"{market}_basis", get_lambda(optimal_lambda_3, f"{market}_basis", "absolute"), 3) #grabs the modern information forecast table with the corresponding optimal lambda 
    threepercentage = modern_information_forecast(df, 16, f"{market}_basis_pct", get_lambda(optimal_lambda_3, f"{market}_basis_pct", "pct_cents"), 3) #same thing
    four = modern_information_forecast(df, 16, f"{market}_basis", get_lambda(optimal_lambda_4, f"{market}_basis", "absolute"), 4) #same thing
    fourpercentage = modern_information_forecast(df, 16, f"{market}_basis_pct", get_lambda(optimal_lambda_4, f"{market}_basis_pct", "pct_cents"), 4) #same thing

    table = pd.DataFrame({ #left side: column header. right side: what goes in it. If there is a percentage on the right side 
                           #than it gets multiplied by the nearby basis of the make_grid table to convert it back into cents
                            
        "3yr Abs": three["error"].abs(),
        "3yr Abs plus info": three["adjusted_error"].abs(),
        "3yr %": (threepercentage["error"] * make_grid(df, "nearby").stack()).abs(),
        "3yr % plus info": (threepercentage["adjusted_error"] * make_grid(df, "nearby").stack()).abs(),
        "4yr Abs": four["error"].abs(),
        "4yr Abs plus info": four["adjusted_error"].abs(),
        "4yr %": (fourpercentage["error"] * make_grid(df, "nearby").stack()).abs(),
        "4yr % plus info": (fourpercentage["adjusted_error"] * make_grid(df, "nearby").stack()).abs(),
    })
    table = table.dropna() #drops all the empty cells from the plus info columns that have 16 missing weeks of data (because of the 16 week horizon used in the modern info forecast)
    assert len(table) == 901
    return table


#def significance_test(df):
    #t_stat = stat.stats.ttest_rel(df["Kansas_City_3yr_error"], df["Kansas_City_4yr_error"])
    #return t_stat



if __name__ == "__main__":
    df = build_dataset("data/raw/Grainpr.xlsx", "data/raw/cornfutures.xlsx")
    optimal_lambda_3 = optimize_lambda(df, 3)
    optimal_lambda_4 = optimize_lambda(df, 4)
    print(get_lambda(optimal_lambda_3, "kansas_city_basis", "absolute"))
    print(get_lambda(optimal_lambda_4,"kansas_city_basis_pct", "pct_cents"))
    dataset(df, "kansas_city", optimal_lambda_3, optimal_lambda_4).to_excel("output/kansas_city_ttest_table.xlsx")
