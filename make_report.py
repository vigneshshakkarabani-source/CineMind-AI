"""Build editable report and export with local Word on Windows."""
from pathlib import Path
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from PIL import Image
import csv

out = Path('reports/final')
target = (out/'CineMind_AI_Project_Report.docx').resolve()
def source(name):
    return Path('docs/'+name+'.md').read_text(encoding='utf8')
def graphic(tag):
    folder = {'f':out/'figures','s':out/'screenshots','d':Path('docs/diagrams')}[tag[0]]
    return next(folder.glob(tag[1:]+'_*.png'))

def build():
    d = Document()
    s = d.sections[0]
    s.page_width,s.page_height = Inches(8.27),Inches(11.69)
    s.left_margin=s.right_margin=Inches(.88)
    s.top_margin=s.bottom_margin=Inches(.9)
    s.header.paragraphs[0].text='C I N E M I N D   A I      /      SYSTEMS RESEARCH                                       01    •    2026'
    f=s.footer.paragraphs[0]
    f.alignment=2
    f.add_run('MovieLens    /    CineMind AI                                      ')
    field=OxmlElement('w:fldSimple')
    field.set(qn('w:instr'),'PAGE')
    f._p.append(field)
    normal=d.styles['Normal']
    normal.font.name='Calibri'
    normal.font.size=Pt(12)
    normal.font.color.rgb=RGBColor.from_string('172443')
    normal.paragraph_format.line_spacing=1.19
    normal.paragraph_format.space_after=Pt(10)
    d.core_properties.author='CineMind AI'
    d.core_properties.title='Intelligent Conversational Movie Recommendation System'
    d.add_heading('CineMind AI',0)
    d.add_heading('Intelligent Conversational Movie Recommendation System',1)
    d.add_picture(str(graphic('d01')),width=Inches(6.4))
    d.add_paragraph('Technical project report    /    Release 1.0.0','Subtitle')
    for label in ['Student name','Registration number','Institution','Supervisor','Submission date']:
        d.add_paragraph(label+'     [ Enter '+label.lower()+' ]')
    d.add_page_break()
    d.add_heading('Abstract',1)
    for line in source('Project_Abstract').splitlines()[1:]:
        if line:d.add_paragraph(line)
    d.add_paragraph('Keywords    /    ranking, relevance, matrix factorization, feedback, MovieLens','Subtitle')
    blocks = [b.splitlines() for b in source('report_source').split('# ')[1:]]
    d.add_page_break()
    d.add_heading('Table of contents',1)
    d.add_paragraph('02     Abstract')
    for i,b in enumerate(blocks,4):
        p=d.add_paragraph(f'{i:02}     '+b[0].split('|')[0])
        p.paragraph_format.space_after=Pt(2)
        p.paragraph_format.line_spacing=1
    n=0
    for i,(head,*lines) in enumerate(blocks,1):
        d.add_page_break()
        title,_,tag=head.partition('|')
        d.add_heading(f'{i:02}   /   '+title,1)
        for line in lines:
            if line=='TABLE':
                t=d.add_table(rows=0,cols=5)
                t.style='Light Shading Accent 1'
                for row in [['Method','P@10','R@10','NDCG','Coverage']]+[[{'collaborative':'Factors','content':'Genre'}.get(r['model'],r['model']).title()]+[f'{float(r[k]):.5f}' for k in ['precision_at_10','recall_at_10','ndcg_at_10','catalog_coverage']] for r in csv.DictReader((out/'test_results.csv').open())]:
                    for cell,v in zip(t.add_row().cells,row):
                        cell.text=v
                        cell.paragraphs[0].runs[0].font.size=Pt(10)
                continue
            if line.startswith(('Appendix','Problem statement')):
                d.add_heading(line,2)
            elif line:
                d.add_paragraph(line,'Caption' if line.startswith('Table 1.') else 'Normal')
        if tag:
            path=graphic(tag)
            w,h=Image.open(path).size
            n+=1
            p=d.add_paragraph()
            p.alignment=1
            p.add_run().add_picture(str(path),width=Inches(min(6.42,4.34*w/h)))
            d.add_paragraph(f'Figure {n}    /    '+path.stem[3:].replace('_',' ').capitalize(),'Caption')
    d.save(target)
    print('Expected',len(blocks)+3,flush=True)

def export(path):
    import win32com.client as com
    word=com.DispatchEx('Word.Application')
    word.DisplayAlerts=0
    try:
        doc=word.Documents.Open(str(path),ReadOnly=True,AddToRecentFiles=False)
        doc.ExportAsFixedFormat(str(path.with_suffix('.pdf')),17)
        doc.Close(False)
    finally:
        word.Quit()
if __name__=='__main__':
    build()
    export(target)

