
import pandas as pd
from docx import Document
from docx.shared import Pt
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn


OUTPUT_FILE = "output/mae_word_table.docx"
TABLE_TITLE = "Table 1. MAE per Forecast"
DECIMALS = 2
FONT = "Times New Roman"
FONT_SIZE = 11
COLUMN_NAMES = ["kansas_city", "dodge_city", "garden_city"]

def load_data(path):
    table = pd.read_excel(path, index_col = 0)
    return table 




def add_table(doc, table, title, number, note): #the document being worked on, the table (mae for each market and corresponding forecast), and the table title
    num = doc.add_paragraph() #creates a new workspace and adds title
    num.add_run(number).bold = True
    p = doc.add_paragraph()
    p.add_run(title).italic = True
    
    t = doc.add_table(len(table)+ 1, len(table.columns) + 1) #adds a table that has the 1 more row and 1 more column than the actual table (for the headers and columns)

    for i, col in enumerate(table.columns, start = 1): #enumerate returns the column number and its corresponding header like (1, kansas city) 
        t.rows[0].cells[i].text = col #in row one going through the column number and writes in the corresponding header
        t.rows[0].cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER #centers each of the headers in their cell

    for j, (name, row) in enumerate(table.iterrows(), start = 1): # .iterrows finds row index and data
        t.rows[j].cells[0].text = name #first cell is the row name
        


        for i, col in enumerate(table.columns, start = 1): #enumerates the column with its corresponding row and fills the cell
            t.rows[j].cells[i].text = f"{row[col]:.2f}" #for each row number and column number it fills the cell to 2 decimals
            t.rows[j].cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER #centers each of the MAE in their cell
    


    last = len(t.rows) - 1 #last row
    for cell in t.rows[0].cells:  #for every cell in the headers
        set_cell_border(cell, #runs professor coffey's cell function
                        top={"val": "single", "sz": 12}, 
                        bottom={"val": "single", "sz": 6})
    for cell in t.rows[last].cells:
        set_cell_border(cell, bottom={"val": "single", "sz": 12}) #runs it again for the bottom cells

#---------- Professor Coffey's tighten paragraph spacing code----------#
    for row in t.rows: #for every row
        for cell in row.cells: #for every cell
            for para in cell.paragraphs: #for every place in the cell
                para.paragraph_format.space_before = Pt(2) #sets spacing
#-----------------------------------------------------------------------#
    text = doc.add_paragraph()
    text.paragraph_format.space_before = Pt(6)
    text.add_run("Note. ").italic = True
    text.add_run(note).italic = True

    text.paragraph_format.space_before = Pt(2)

    t.alignment = WD_TABLE_ALIGNMENT.CENTER

#----------- Professor Coffey's Cell Border code --------------#
# Add's a cell's top and bottom borders by writing Word's border tags into the cell's XML#
def set_cell_border(cell, **edges):
    """edges: top/bottom = {"sz": 8, "val": "single"}"""
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = tc_pr.find(qn("w:tcBorders"))
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tc_pr.append(borders)
    for edge, attrs in edges.items():
        el = OxmlElement(f"w:{edge}")
        for k, v in attrs.items():
            el.set(qn(f"w:{k}"), str(v))
        el.set(qn("w:color"), "000000")
        borders.append(el)
#-----------------------------------------------------------------#



if __name__ == "__main__":
    stamp = pd.Timestamp.today().strftime("%Y%m%d")
    doc = Document()
    doc.styles["Normal"].font.name = FONT #sets the font
    doc.styles["Normal"].font.size = Pt(FONT_SIZE) #sets the font size
    table = load_data("output/mae_table_h16_20261219.xlsx") #grabs the excel file to be worked on by the add_table function
    table = table.rename(columns = {"kansas_city": "Kansas City", "dodge_city": "Dodge City", "garden_city": "Garden City"}, index = {
        "3yr Abs": "3-year Absolute",
        "3yr Abs plus info": "3-year Absolute Plus Current Information",
        "3yr %": "3-year Percentage",
        "3yr % plus info": "3-year Percentage Plus Current Information",
        "4yr Abs": "4-year Absolute",
        "4yr Abs plus info": "4-year Absolute Plus Current Information",
        "4yr %": "4-year Percentage",
        "4yr % plus info": "4-year Percentage Plus Current Information",
    })
    word = add_table(doc, table, "MAE Over Various 3- and 4-year Forecasts Over Three Kansas Locations", "Table 1.", "balblablaba") #calls the add_table function along with the document and the title
    doc.save(OUTPUT_FILE)  #saves it to the output file
    print("Saved") 