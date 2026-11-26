from pathlib import Path
import re
from html import unescape
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from PIL import Image as PILImage

ROOT = Path(__file__).resolve().parents[2]
TMP = ROOT / 'tmp/pdfs'
OUT = ROOT / 'output/word/Reporte_sistema_papeleria.docx'
OUT.parent.mkdir(parents=True, exist_ok=True)
doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Pt(595.28), Pt(841.89)
sec.top_margin, sec.bottom_margin = Pt(52), Pt(44)
sec.left_margin = sec.right_margin = Pt(52)
sec.footer_distance = Pt(20)
for name in ['Normal', 'Title', 'Subtitle', 'Heading 1', 'Heading 2', 'Caption']:
    s = doc.styles[name]
    s.font.name = 'Arial'
    s.font.color.rgb = RGBColor(0, 0, 0)
normal = doc.styles['Normal']
normal.font.size = Pt(10)
normal.paragraph_format.line_spacing = Pt(14)
normal.paragraph_format.space_after = Pt(8)
for name, size in [('Title',32),('Heading 1',21),('Heading 2',12)]:
    s=doc.styles[name]; s.font.size=Pt(size); s.font.bold=True
    s.paragraph_format.space_before=Pt(0 if name!='Heading 2' else 8)
    s.paragraph_format.space_after=Pt(12 if name!='Heading 2' else 6)
doc.styles['Caption'].font.size=Pt(8.5)
doc.styles['Caption'].paragraph_format.line_spacing=Pt(11)
doc.styles['Caption'].paragraph_format.space_after=Pt(9)

def rich(paragraph, text):
    for part in re.split(r'(<b>|</b>|<br\s*/?>)',text):
        if part=='<b>':
            rich.bold=True
        elif part=='</b>':
            rich.bold=False
        elif part.startswith('<br'):
            paragraph.add_run().add_break()
        elif part:
            paragraph.add_run(unescape(part)).bold=getattr(rich,'bold',False)
    rich.bold=False

def p(text, style='Body'):
    names={'Body':'Normal','TitleReport':'Title','Sub':'Heading 2','CaptionReport':'Caption'}
    para=doc.add_paragraph(style=names.get(style,'Normal'))
    rich(para,text)
    return para

def title(text): doc.add_paragraph(text,style='Heading 1')
def sub(text): doc.add_paragraph(text,style='Heading 2')
def code(text):
    para=doc.add_paragraph()
    para.paragraph_format.line_spacing=Pt(11)
    para.paragraph_format.space_after=Pt(9)
    run=para.add_run(text);run.font.name='Courier New';run.font.size=Pt(8)
def table(headers, rows, widths=None):
    t=doc.add_table(rows=1, cols=len(headers))
    t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.autofit=False
    widths=widths or [491/len(headers)]*len(headers)
    for col,w in zip(t.columns,widths): col.width=Pt(w)
    borders=OxmlElement('w:tblBorders')
    for edge in ['top','left','bottom','right','insideH','insideV']:
        b=OxmlElement('w:'+edge);b.set(qn('w:val'),'single');b.set(qn('w:sz'),'4');b.set(qn('w:color'),'D9D9D9');borders.append(b)
    t._tbl.tblPr.append(borders)
    for i,values in enumerate([headers]+list(rows)):
        cells=t.rows[0].cells if i==0 else t.add_row().cells
        trPr=t.rows[i]._tr.get_or_add_trPr()
        cant=OxmlElement('w:cantSplit');trPr.append(cant)
        if i==0:
            rep=OxmlElement('w:tblHeader');trPr.append(rep)
        for j,(cell,value) in enumerate(zip(cells,values)):
            cell.width=Pt(widths[j]); cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            pr=cell._tc.get_or_add_tcPr()
            shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'E1EBF1' if i==0 else ('F5F7F8' if i%2==0 else 'FFFFFF'));pr.append(shade)
            margins=OxmlElement('w:tcMar')
            for side,num in [('top',65),('bottom',65),('left',90),('right',90)]:
                e=OxmlElement('w:'+side);e.set(qn('w:w'),str(num));e.set(qn('w:type'),'dxa');margins.append(e)
            pr.append(margins)
            para=cell.paragraphs[0];para.paragraph_format.space_after=Pt(0);para.paragraph_format.line_spacing=Pt(11)
            if j==0 and len(str(value))<5: para.alignment=WD_ALIGN_PARAGRAPH.CENTER
            run=para.add_run(str(value));run.font.size=Pt(8.5);run.bold=(i==0)
    after=doc.add_paragraph();after.paragraph_format.space_after=Pt(3);after.paragraph_format.line_spacing=Pt(3);after.paragraph_format.space_before=Pt(0);after.add_run().font.size=Pt(3)
def page(): doc.add_page_break()
def shot(name,caption,height=306):
    f=TMP/(name+'.png');w,h=PILImage.open(f).size
    scale=min(491/w,height/h)
    para=doc.add_paragraph();para.alignment=WD_ALIGN_PARAGRAPH.CENTER
    para.paragraph_format.space_after=Pt(5);para.paragraph_format.keep_with_next=True
    para.add_run().add_picture(str(f),width=Pt(w*scale),height=Pt(h*scale))
    p(caption,'CaptionReport')
def note(text): p(text)
class Spacer:
    def __init__(self,w,h): self.h=h
class FlowDiagram:
    def __init__(self,labels):self.labels=labels
class Story:
    def append(self,item):
        if isinstance(item,Spacer):
            if item.h>=20:
                para=doc.add_paragraph();para.paragraph_format.space_after=Pt(item.h-12)
        elif isinstance(item,FlowDiagram):
            for i,text in enumerate(item.labels):
                para=doc.add_paragraph()
                para.alignment=WD_ALIGN_PARAGRAPH.CENTER
                para.paragraph_format.line_spacing=Pt(14)
                para.paragraph_format.space_after=Pt(5)
                para.add_run(text).bold=True
                if i<len(item.labels)-1:
                    a=doc.add_paragraph('↓');a.alignment=WD_ALIGN_PARAGRAPH.CENTER
                    a.paragraph_format.space_after=Pt(5);a.paragraph_format.line_spacing=Pt(10)
story=Story()
source=(TMP/'build_report.py').read_text(encoding='utf-8')
body=source[source.index('# 1\n'):source.index('\ndef footer(')]
exec(compile(body,'report_content','exec'))
footer=sec.footer.paragraphs[0]
footer.alignment=WD_ALIGN_PARAGRAPH.RIGHT
run=footer.add_run();run.font.size=Pt(8)
fld=OxmlElement('w:fldSimple');fld.set(qn('w:instr'),'PAGE');run._r.addnext(fld)
doc.core_properties.title='Reporte del sistema de papelería'
doc.core_properties.subject='Documentación técnica y funcional editable'
doc.core_properties.author=''
doc.core_properties.comments=''
doc.save(OUT)
print(OUT)
