
import pandas as pd
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn


OUTPUT_FILE = "output/mae_word_table.docx"
FONT = "Times New Roman"
FONT_SIZE = 11
DECIMALS = 2


def load_data(path):
    table = pd.read_excel(path, index_col = 0)
    return table 




def add_table(doc, table, title, number, note, stub): #the document being worked on, the table (mae for each market and corresponding forecast), and the table title
    num = doc.add_paragraph() #creates a new workspace and adds title
    num.add_run(f"Table {number}").bold = True
    p = doc.add_paragraph()
    p.add_run(title).italic = True
    
    t = doc.add_table(len(table)+ 1, len(table.columns) + 1) #adds a table that has the 1 more row and 1 more column than the actual table (for the headers and columns)
    t.rows[0].cells[0].text = stub
    t.rows[0].cells[0].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    for i, col in enumerate(table.columns, start = 1): #enumerate returns the column number and its corresponding header like (1, kansas city) 
        t.rows[0].cells[i].text = col #in row one going through the column number and writes in the corresponding header
        t.rows[0].cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER #centers each of the headers in their cell

    for j, (name, row) in enumerate(table.iterrows(), start = 1): # .iterrows finds row index and data
        t.rows[j].cells[0].text = name #first cell is the row name
        


        for i, col in enumerate(table.columns, start = 1): #enumerates the column with its corresponding row and fills the cell
            t.rows[j].cells[i].text = f"{row[col]:.{DECIMALS}f}" #for each row number and column number it fills the cell to 2 decimals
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
                para.paragraph_format.space_after = Pt(2)
#-----------------------------------------------------------------------#
    text = doc.add_paragraph()
    text.paragraph_format.space_before = Pt(6)
    text.add_run("Note. ").italic = True
    text.add_run(note)
    
    widths = [Inches(3), Inches(1), Inches(1), Inches(1)]

    for col, w in zip(t.columns, widths):
        col.width = w
    for row in t.rows:
        for cell, w in zip(row.cells, widths):
            cell.width = w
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
        "3yr Abs": "3-year absolute",
        "3yr Abs plus info": "3-year absolute plus current information",
        "3yr %": "3-year percentage",
        "3yr % plus info": "3-year percentage plus current information",
        "4yr Abs": "4-year absolute",
        "4yr Abs plus info": "4-year absolute plus current information",
        "4yr %": "4-year percentage",
        "4yr % plus info": "4-year percentage plus current information",
    })
    add_table(
            doc,
            table, 
            "Mean Absolute Error Over Eight 3- and 4-Year Forecasts at Three Kansas Locations",
            1, 
            "Values are mean absolute errors in cents per bushel, calculated with a 16-week horizon over 901 weeks of data (Week 17 of 2009 through Week 36 of 2026). Any \"plus current information\" forecast uses that forecast's optimal lambda (λ), which controls the weight the current market information has on the forecast. All percentage errors were converted to cents per bushel by multiplying by the nearby futures price.", 
            "Forecasts") #calls the add_table function along with the document and the title
    doc.save(OUTPUT_FILE)  #saves it to the output file
    print("Saved") 