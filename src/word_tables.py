import sys
import pandas as pd
from docx import Document


OUTPUT_FILE = "output/mae_word_table.docx"
TABLE_TITLE = "Table 1. MAE per Forecast"
DECIMALS = 2
FONT = "Time New Roman"
COLUMN_NAMES = ["kansas_city", "dodge_city", "garden_city"]

def load_data(path):
    table = pd.read_excel(path, index_col = 0)
    return table 




def add_table(doc, table, title): #the document being worked on, the table (mae for each market and corresponding forecast), and the table title
    doc.add_paragraph(title) #creates a new workspace
    t = doc.add_table(len(table)+ 1, len(table.columns) + 1) #adds a table that has the 1 more row and 1 more column than the actual table (for the headers and columns)
    for i, col in enumerate(table.columns, start = 1): #enumerate returns the column number and its corresponding header like (1, kansas city) 
        t.rows[0].cells[i].text = col #in row one going through the column number and writes in the corresponding header

    for j, (name, row) in enumerate(table.iterrows(), start = 1): # .iterrows finds row index and data
        t.rows[j].cells[0].text = name #first cell is the row name
        for i, col in enumerate(table.columns, start = 1): #enumerates the column with its corresponding row and fills the cell
            t.rows[j].cells[i].text = f"{row[col]:.2f}" #for each row number and column number it fills the cell to 2 decimals








if __name__ == "__main__":
    stamp = pd.Timestamp.today().strftime("%Y%m%d")
    doc = Document()
    table = load_data("output/mae_table_h16_20261219.xlsx")
    word = add_table(doc, table, TABLE_TITLE)
    doc.save(f"output/mae_table_{stamp}")
    print("Saved")