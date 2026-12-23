"""PowerPoint source with editable text, table and speaker notes."""
from pathlib import Path
import csv
from PIL import Image
from pptx import Presentation
from pptx.util import Inches as inch,Pt
from pptx.dml.color import RGBColor
from make_report import graphic,out
import win32com.client as com

deck=Presentation()
deck.slide_width,deck.slide_height=inch(13.333),inch(7.5)
deck.core_properties.author='CineMind AI'
target=Path('presentation/CineMind_AI_Final_Presentation.pptx').resolve()
target.parent.mkdir(exist_ok=True)
white,teal,pale='F5F6FF','61E1CE','CBD3F4'
def text(x,y,w,h,body,size,color=white,bold=False):
    t=slide.shapes.add_textbox(inch(x),inch(y),inch(w),inch(h)).text_frame
    t.word_wrap=True
    t.auto_size=None
    t.text=body
    for p in t.paragraphs:
        p.font.name='Calibri'
        p.font.size=Pt(size)
        p.font.bold=bold
        p.font.color.rgb=RGBColor.from_string(color)
        p.space_after=Pt(9)
def picture(tag,x,y,w,h):
    path=graphic(tag)
    a,b=Image.open(path).size
    scale=min(w/a,h/b)
    slide.shapes.add_picture(str(path),inch(x+(w-a*scale)/2),inch(y+(h-b*scale)/2),width=inch(a*scale))
def page(label,title,note):
    global slide
    slide=deck.slides.add_slide(deck.slide_layouts[6])
    fill=slide.background.fill
    fill.solid()
    fill.fore_color.rgb=RGBColor.from_string('101528')
    text(.56,.28,11,.4,'C I N E M I N D    A I      /      '+label.upper(),15,teal,True)
    text(11.85,.28,1.3,.4,f'0{len(deck.slides)}   /   07',14,pale)
    text(.53,.87,12.5,.9,title,35,white,True)
    slide.notes_slide.notes_text_frame.text=note
page('Discovery','CineMind AI','Ask the audience to name a film they like. Explain why a title alone cannot specify what they want tonight.')
text(.6,2,5.1,2,'What should I watch after a movie I loved?',30,teal,True)
text(.6,4.1,5,2.9,'Start with a favorite. Refine a ranked list in conversation and see why each film fits.',23,pale)
picture('s01',5.75,1.55,7.1,5.5)
page('MovieLens   /   ml-latest-small','Most viewer preferences are unknown','A missing rating may reflect exposure. Drama and comedy span many films. Genre labels alone cannot express tone.')
text(.6,2,5,4,'610 viewers\n9,742 movies\n100,836 ratings',30,white,True)
text(.6,4.65,4.3,2,'98.30% of pairs are unrated. Missing feedback stays unknown.',22,teal)
picture('f14',5.15,1.85,7.7,4.8)
page('Evaluation','Keep later ratings out of selection','Use distinct timestamp groups per viewer. Five histories have equal boundaries, explaining the 58-event discrepancy. Evaluate all unseen titles for 562 qualifying viewers.')
for i,(a,b) in enumerate([('81,493','Train'),('9,568','Validate'),('9,775','Test once')]):
    text(.65+4.15*i,2,4,1,a,36,teal,True)
    text(.65+4.15*i,2.86,4,.7,b,23)
text(.65,3.92,12,2.65,'Group equal times per viewer. Freeze settings and refit on 91,061 ratings.\nRank all unseen titles. Four stars or more count as positive.\nPrecision@10 counts hits per ten. Recall@10 measures positive recovery. NDCG@10 rewards early hits.',21,pale)
page('Methods','Four rankers and a conversational layer','The optional LLM extracts structured intent. The backend resolves titles and filters candidates. Validation chose a hybrid weight of one, so the hybrid reproduces factors.')
picture('d01',1.05,1.63,11.2,3.8)
text(.7,5.65,12.1,1.6,'Positive counts   /   Biased matrix factorization   /   Genre cosine   /   Rank blend\nLanguage rules extract preferences. The local engine selects the movies.',19,pale)
page('Held-out evidence','Popularity led the final comparison','The 95% paired interval against factors crosses zero. Genre cosine reaches more films but retrieves fewer recorded positives. Popularity was selected before test scoring.')
data=list(csv.DictReader((out/'test_results.csv').open()))
tab=slide.shapes.add_table(5,5,inch(.57),inch(2.05),inch(6.24),inch(2.85)).table
tab.columns[0].width=inch(1.55)
for i,row in enumerate([['Model','P@10','R@10','NDCG','Reach']]+[[label]+[f'{float(r[k]):.4f}' for k in ('precision_at_10','recall_at_10','ndcg_at_10')]+[f'{float(r["catalog_coverage"]):.2%}'] for label,r in zip(['Popularity','Genre','Factors','Hybrid'],data)]):
    for j,val in enumerate(row):
        c=tab.cell(i,j)
        c.fill.solid()
        c.fill.fore_color.rgb=RGBColor.from_string('243856' if i!=1 else '135551')
        c.text=val
        p=c.text_frame.paragraphs[0]
        p.font.size=Pt(14)
        p.font.bold=i<2
        p.font.color.rgb=RGBColor.from_string(white)
picture('f04',7.13,1.95,5.85,3.25)
text(.6,5.4,12.2,1.6,'Factors and hybrid scored 15.36% below popularity on NDCG@10.\nPopularity reached only 101 titles. Its 95% lead interval includes zero.',20,teal)
page('Live demo','Refine the list without starting over','Start fresh. Enter the three prompts, mark the first film seen, ask Why and remove Horror. Point to the retained year chip.')
picture('s06',.53,1.72,7.5,5.35)
text(8.32,1.95,4.6,3,'“I liked Shutter Island.”\n“Only movies from 2000 onward.”\n“Skip horror.”',23,teal,True)
text(8.32,4.75,4.6,2.3,'Mark a pick seen. Ask why. Remove Horror and keep the year in memory.',20,pale)
page('Next study','Can viewers find a film faster?','The twenty scripts evaluate instructions, not satisfaction. Propose a consented study comparing list-only and conversational discovery.')
text(.63,1.95,5.8,.75,'Limits today',27,teal,True)
text(.63,2.9,5.75,3.85,'Sparse ratings and cold starts\nCatalog ending in 2018\nLimited movie metadata\nNo real dialogue labels',22,pale)
text(6.85,1.95,5.7,.75,'Tests to run next',27,teal,True)
text(6.85,2.9,5.75,3.85,'Larger, newer datasets\nTime-aware availability\nRicher title features\nReal viewer studies',22,pale)
deck.save(target)
app=com.DispatchEx('PowerPoint.Application')
p=app.Presentations.Open(str(target),ReadOnly=True,WithWindow=False)
p.SaveAs(str(target.with_suffix('.pdf')),32)
p.Close()

