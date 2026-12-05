from basis import build_dataset
from forecast import make_grid, rolling_forecast, forecast_error, optimize_lambda, modern_information_forecast, MARKET
import pandas as pd, numpy as np, matplotlib.pyplot as plt
import numpy as np

def plot_prices(df, path):
    fig, ax = plt.subplots(figsize = (10,5))
    ax.plot(df["cash_date"], df[["kansas_city", "dodge_city", "garden_city", "nearby"]], label = ["Kansas City", "Dodge City", "Garden City", "Nearby"])
    ax.set_title("Weekly corn cash and nearby futures prices")
    ax.set_xlabel("Date")
    ax.set_ylabel("$/bu")
    ax.legend()
    ax.grid(alpha = .3)
    fig.tight_layout()
    fig.savefig(path, dpi = 300)
    plt.close(fig)

def plot_basis(df, path):
    fig, ax = plt.subplots(figsize = (10,5))
    ax.plot(df["cash_date"], df[["kansas_city_basis", "dodge_city_basis", "garden_city_basis"]], label = ["Kansas City", "Dodge City", "Garden City"])
    ax.set_title("Weekly corn basis")
    ax.set_xlabel("Date")
    ax.set_ylabel("cents/bu")
    ax.legend()
    ax.axhline(0, color = "black", linewidth = 0.8)
    ax.grid(alpha = .3)
    fig.tight_layout()
    fig.savefig(path, dpi = 300)
    plt.close(fig)
    
def plot_errors_year(df, year, path):
    fig, ax = plt.subplots(figsize = (10,5))
    grid = make_grid(df, "garden_city_basis")
    error3 = forecast_error(grid, rolling_forecast(grid, 3))   
    error4 = forecast_error(grid, rolling_forecast(grid, 4))  
    row3 = error3.loc[year]                                   
    row4 = error4.loc[year]
    ax.plot(row3.index, row3.values, marker = "o", label = "3-yr MA")   
    ax.plot(row4.index, row4.values, marker = "o", label = "4-yr MA")
    ax.axhline(0, color = "black", linewidth = 0.8)
    ax.set_title(f"Garden City basis forecast errors, {year}")
    ax.set_xlabel("ISO week")
    ax.set_ylabel("Forecast error (cents/bu)")
    ax.legend()
    ax.grid(alpha = .3)
    fig.tight_layout()
    fig.savefig(path, dpi = 300)
    plt.close(fig)

def plot_errors_scatter(df, path):
    fig, ax = plt.subplots(figsize = (10,5))
    grid = make_grid(df, "garden_city_basis")
    error3 = forecast_error(grid, rolling_forecast(grid, 3))
    years = range(2015, 2026)
    colors = plt.cm.viridis(np.linspace(0, 1, len(years)))
    for year, color in zip(years, colors):
        row = error3.loc[year]
        ax.scatter(row.index, row.values, color = color, s = 15, label = year)
    ax.axhline(0, color = "black", linewidth = 0.8)
    ax.set_xticks(range(1, 53, 4))
    ax.set_xlabel("ISO week")
    ax.set_ylabel("Error (cents/bu)")
    ax.legend(title = "Year", loc = "upper left", bbox_to_anchor = (1.01, 1))
    fig.tight_layout()
    fig.savefig(path, dpi = 200)
    plt.close(fig)

def lambdas_mae_graph(df, path, years = 3, horizon = 16):
    fig, ax = plt.subplots(figsize=(10, 5))
    lambdas = np.linspace(0, 1, 101)
    results = []
    for col in ["kansas_city_basis", "dodge_city_basis", "garden_city_basis"]:
        for weight in lambdas:
            table = modern_information_forecast(df, horizon, col, weight, years)
            mae = table["adjusted_error"].abs().mean()
            results.append((col, weight, mae))


    ax.plot([r[1] for r in results if r[0] == "kansas_city_basis"], [r[2] for r in results if r[0] == "kansas_city_basis"], label="Kansas City")
    ax.plot([r[1] for r in results if r[0] == "dodge_city_basis"], [r[2] for r in results if r[0] == "dodge_city_basis"], label="Dodge City")
    ax.plot([r[1] for r in results if r[0] == "garden_city_basis"], [r[2] for r in results if r[0] == "garden_city_basis"], label="Garden City")
    ax.set_title(f"Mean absolute error vs. lambda for {years}-year moving average with {horizon}-week forecast horizon")
    ax.set_xlabel("Lambda")
    ax.set_ylabel("Mean Absolute Error (cents/bu)")
    ax.legend()

    fig.tight_layout()
    fig.savefig(path, dpi=300)
    plt.close(fig)

def optimal_vs_horizon(df, path, years = 3):
    table = optimize_lambda(df, years)
    fig, ax = plt.subplots(figsize = (10, 5))
    for series in ["kansas_city_basis", "dodge_city_basis", "garden_city_basis"]:
        series_table = table[table["series"] == series]
        ax.plot(series_table["horizon"], series_table["optimal lambda"], marker = "o", label = series.replace("_basis", "").replace("_", " ").title())
    ax.legend()
    ax.set_xticks([16, 20, 24])
    ax.set_ylim(0,1)
    ax.set_title(f"Optimal Lambda vs. Forecast Horizon for {years}-Year Moving Average in absolute basis")
    ax.set_xlabel("Forecast Horizon (weeks)")
    ax.set_ylabel("Optimal Lambda")
    fig.tight_layout()
    ax.grid(alpha = .3)
    fig.savefig(path, dpi = 300)
    plt.close(fig)


if __name__ == "__main__":
    df = build_dataset("data/raw/Grainpr.xlsx", "data/raw/cornfutures.xlsx")
    #plot_prices(df, "output/prices.png")
    #plot_basis(df, "output/basis.png")
    #print(df.loc[df["cash_date"] == "2026-09-03", ["kansas_city_basis", "nearby", "kansas_city_basis_pct"]])
    #plot_errors_year(df, 2025, f"output/gc_errors_2025.png")
    #plot_errors_scatter(df, f"output/gc_errors_scatter.png")
    #lambdas_mae_graph(df, f"output/optimal_lambda_mae_3yrs_16.png", years=3, horizon=16)
    #lambdas_mae_graph(df, f"output/optimal_lambda_mae_3yrs_20.png", years=3, horizon=20)
    #lambdas_mae_graph(df, f"output/optimal_lambda_mae_3yrs_24.png", years = 3, horizon = 24)
    optimal_vs_horizon(df, f"output/optimal_lambda_vs_horizon_3yrs.png", years = 3)
    lambdas_mae_graph(df, f"output/optimal_lambda_mae_3yrs_16.png", years=3, horizon=16)
    lambdas_mae_graph(df, f"output/optimal_lambda_mae_3yrs_20.png", years=3, horizon=20)
    lambdas_mae_graph(df, f"output/optimal_lambda_mae_3yrs_24.png", years = 3, horizon = 24)
