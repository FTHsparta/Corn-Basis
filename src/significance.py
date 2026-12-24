import pandas as pd
import numpy as np
from basis import build_dataset
from forecast import modern_information_forecast, make_grid, optimize_lambda, MARKET
import statsmodels.api as sm

YEARS = [3, 4]

# def dataset(cash_path, futures_path):
#     old = build_dataset(cash_path, futures_path)
#     old_3 = weekly_detail(old, "kansas_city_basis", 3)
#     old_4 = weekly_detail(old, "kansas_city_basis", 4)
#     df = pd.DataFrame({
#         "Kansas_City_3yr_error": old_3["error"].dropna().abs(),
#         "Kansas_City_4yr_error": old_4["error"].dropna().abs()
#     })
#     assert df.isna().sum().sum() == 0, "There are missinv xcg values in the df"
#     assert len(df) == 920, "Missing values"
#     return df
def get_lambda(results, series, basis): #resuls is the optimized lambda function from forecast.py, series is what series the code is running on, and basis is what type of basis
    specific_lambda = results[(results["series"] == series) & (results["horizon"] == 16) & (results["basis"] == basis)] #filters for the specific lambda called with a horizon of 16
    return specific_lambda["optimal lambda"].iloc[0] #returns that number

def dataset(df, market, optimal_lambda_3, optimal_lambda_4, plus_info = True): #grabs the build_dataset table, optimal 3-year lambda table, optimal 4-year lambda table,  

    three = modern_information_forecast(df, 16, f"{market}_basis", get_lambda(optimal_lambda_3, f"{market}_basis", "absolute"), 3) #grabs the modern information forecast table with the corresponding optimal lambda 
    threepercentage = modern_information_forecast(df, 16, f"{market}_basis_pct", get_lambda(optimal_lambda_3, f"{market}_basis_pct", "pct_cents"), 3) #same thing
    four = modern_information_forecast(df, 16, f"{market}_basis", get_lambda(optimal_lambda_4, f"{market}_basis", "absolute"), 4) #same thing
    fourpercentage = modern_information_forecast(df, 16, f"{market}_basis_pct", get_lambda(optimal_lambda_4, f"{market}_basis_pct", "pct_cents"), 4) #same thing

    if plus_info == False: #if their is no table it creates a no-current information table
        table = pd.DataFrame({
            "3yr Abs": three["error"].abs(),
            "3yr %": (threepercentage["error"] * make_grid(df, "nearby").stack()).abs(),
            "4yr Abs": four["error"].abs(),
            "4yr %": (fourpercentage["error"] * make_grid(df, "nearby").stack()).abs(),
        })
        table = table.dropna()
        assert len(table) == 920 #if the table has no current information than the length is 19 weeks longer
    else:
        table = pd.DataFrame({ #left side: column header. right side: what goes in it. If there is a percentage on the right side 
                            #than it gets multiplied by the nearby basis of the make_grid table to convert it back into cents
                            #this table contains current information
                                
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
        assert len(table) == 901 #makes sure the table is the correct length
    return table

def mae_table(df, optimal_lambda_3, optimal_lambda_4): 
    table = {} #creates an empty dictionary with market as key
    for market in MARKET: 
        mae = dataset(df, market, optimal_lambda_3, optimal_lambda_4).mean() #mean finds the average of the column of errors which happens to be the MAE
        table[f"{market}"] = mae #saves the mae with the corresponding market name

    table = pd.DataFrame(table).round(2) #rounds to 2 decimal places
    return table 

def significance_test(table, lag): #grabs the dataset functions data table
    names = list(table.columns) #creates a series of the column names
    t_table = pd.DataFrame(index = names, columns = names, dtype = float) #creates the column and row names for the t_test
    p_table = pd.DataFrame(index = names, columns = names, dtype = float) #creates the column and row names for the p_test
    for row in names: #if the column name == row name than it doesn't calculate the t_test for that cell
        for col in names:
            if row == col: 
                pass
            else:
                difference = table[row] - table[col] #finds the differentt between all of the errors
                ones = np.ones(len(difference)) # creates a column of ones for the OLS regression
                results = sm.OLS(difference, ones).fit( #performs the OLS regression with Newey-West standard errors
                    cov_type="HAC", #uses Heteroskedasticity and Autocorrelation Consistent (HAC) standard errors
                    cov_kwds={"maxlags": lag, "use_correction": True}, # sets the lag number and applies the correction for small sample sizes
                    use_t=True, #uses the t-distribution for the hypothesis test
                )
                t_table.loc[row,col] = results.tvalues.iloc[0] #grabs the t_test value and puts it in the corresponding cell
                p_table.loc[row, col] = results.pvalues.iloc[0] #grabs the p_test value and puts it in the corresponding cell
                
                
    return t_table, p_table #returns both tables



if __name__ == "__main__":
    df = build_dataset("data/raw/Grainpr.xlsx", "data/raw/cornfutures.xlsx") #base df
    optimal_lambda_3 = optimize_lambda(df, 3) #optimized 3-year lambda df
    optimal_lambda_4 = optimize_lambda(df, 4) #optimized 4-year lambda df
    stamp = pd.Timestamp.today().strftime("%Y%m%d")



    with pd.ExcelWriter(f"output/Newey-West_ttest_matrix_h16_plus_info_{stamp}.xlsx") as writer: #opens the workput and sets the output
        rows = []
        # all of the different questions (12 in total)
        questions = [("Absolute vs %", "3yr Abs", "3yr %"), ("Absolute vs %", "4yr Abs", "4yr %"), ("Absolute vs %", "3yr Abs plus info", "3yr % plus info"), ("Absolute vs %", "4yr Abs plus info", "4yr % plus info"),("3 vs 4 years", "3yr Abs", "4yr Abs"), ("3 vs 4 years", "3yr %", "4yr %"), ("3 vs 4 years","3yr Abs plus info", "4yr Abs plus info"), ("3 vs 4 years","3yr % plus info", "4yr % plus info"), ("current info", "3yr Abs", "3yr Abs plus info"), ("current info", "3yr %", "3yr % plus info"), ("current info", "4yr Abs", "4yr Abs plus info"), ("current info", "4yr %", "4yr % plus info")]
        for market in MARKET: #loops over every market
            table = dataset(df, market, optimal_lambda_3, optimal_lambda_4, True) #creates df with current info true
            table.to_excel(writer, sheet_name = f"{market}_errors") #creates the errors sheet
            p_table = {} #empty dictionary for the p_values
            for lag, row in zip([4, 6, 12 ,15], [0, 10, 20, 30]): # four tested lags and four different start rows
                    t,p = significance_test(table,lag)
                    p_table[lag] = p
                    t.to_excel(writer, sheet_name = f"{market}_t", startrow = row, index_label= f"Lag {lag}") #creates the 4 different t-tables in excel
                    p.to_excel(writer, sheet_name = f"{market}_p", startrow = row, index_label = f"Lag {lag}") #creates the 4 differrent p-tables in excel


            for question, first, second in questions: #for the questions and the two different parts
                line = {"Market": market, "Question": question, "First": first, "Second": second} #creates the columns
                gap = table[first].mean() - table[second].mean() #finds the gap between the first and second (in cents)
                line["Gap"] = gap #creates the row to display the gap
                for lag in [4, 6, 12 ,15]: #for all these lags
                    line[f"Lag {lag}"] = p_table[lag].loc[first, second] #grabs the associated p-value that's in the first's column and the second's row
                rows.append(line) #adds to the rows dictionary

        matrix = pd.DataFrame(rows) #creates a df of it
        matrix.to_excel(writer, sheet_name = "summary", index= False) #sends it to excel    
    #mae_table(df, optimal_lambda_3, optimal_lambda_4).to_excel(f"output/mae_table_h16_{stamp}.xlsx")
    print("Saved")


    
    #print(get_lambda(optimal_lambda_3, "kansas_city_basis", "absolute"))
    #print(get_lambda(optimal_lambda_4,"kansas_city_basis_pct", "pct_cents"))
    #dataset(df, "kansas_city", optimal_lambda_3, optimal_lambda_4).to_excel("output/kansas_city_ttest_table.xlsx")

    #t, p = significance_test(dataset(df, "kansas_city", optimal_lambda_3, optimal_lambda_4))
    #t.to_excel("output/kansas_city_ttest_table.xlsx")
    #p.to_excel("output/kansas_city_ptest_table.xlsx")
