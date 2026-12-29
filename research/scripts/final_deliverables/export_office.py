# -*- coding: utf-8 -*-
"""Export PPTX -> PDF/PNG and DOCX -> PDF through Microsoft Office (COM)."""
import os, sys, glob, time
import win32com.client as win32
import pythoncom


def pptx_to_pdf(paths, png_dir=None):
    pythoncom.CoInitialize()
    app = win32.DispatchEx("PowerPoint.Application")
    try:
        for p in paths:
            p = os.path.abspath(p)
            pres = app.Presentations.Open(p, ReadOnly=True, Untitled=False, WithWindow=False)
            pdf = os.path.splitext(p)[0] + ".pdf"
            pres.SaveAs(pdf, 32)  # ppSaveAsPDF
            if png_dir:
                png_dir = os.path.abspath(png_dir)
                os.makedirs(png_dir, exist_ok=True)
                base = os.path.splitext(os.path.basename(p))[0]
                for i in range(1, pres.Slides.Count + 1):
                    pres.Slides(i).Export(os.path.join(png_dir, "%s_%02d.png" % (base, i)), "PNG", 2400, 1350)
            pres.Close()
            print("pdf", pdf)
    finally:
        app.Quit()


def docx_to_pdf(paths, update_fields=True):
    pythoncom.CoInitialize()
    app = win32.DispatchEx("Word.Application")
    app.Visible = False
    app.DisplayAlerts = 0
    try:
        for p in paths:
            p = os.path.abspath(p)
            doc = app.Documents.Open(p, ReadOnly=False, AddToRecentFiles=False)
            if update_fields:
                doc.Fields.Update()
                for toc in doc.TablesOfContents:
                    toc.Update()
                for tof in doc.TablesOfFigures:
                    tof.Update()
                doc.Save()
            pdf = os.path.splitext(p)[0] + ".pdf"
            doc.SaveAs2(pdf, FileFormat=17)
            doc.Close(False)
            print("pdf", pdf)
    finally:
        app.Quit()


if __name__ == "__main__":
    kind = sys.argv[1]
    files = sys.argv[2:]
    if kind == "pptx":
        pptx_to_pdf(files)
    elif kind == "pptx_png":
        pptx_to_pdf(files[1:], png_dir=files[0])
    elif kind == "docx":
        docx_to_pdf(files)
