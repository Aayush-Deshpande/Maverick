from pathlib import Path
import win32com.client as c
o=Path(__file__).resolve().parents[1]
app=c.DispatchEx('Word.Application');app.Visible=False;app.DisplayAlerts=0
try:
 d=app.Documents.Open(str(o/'ANUMAAN_Survey_Paper_v2.docx'),ReadOnly=True,AddToRecentFiles=False)
 d.Repaginate();d.ExportAsFixedFormat(str(o/'ANUMAAN_Survey_Paper_v2.pdf'),17);print(d.ComputeStatistics(2));d.Close(False)
finally:app.Quit()
