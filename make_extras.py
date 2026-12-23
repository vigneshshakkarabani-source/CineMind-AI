"""Export short handouts and check recorded browser frames."""
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import simpleSplit
from pathlib import Path
import subprocess,imageio_ffmpeg
from make_report import graphic
def render(path,target,overview=False):
    c=Canvas(target,pagesize=(595,842))
    c.setAuthor('CineMind AI')
    y=0
    for line in Path(path).read_text(encoding='utf8').splitlines():
        if not line:continue
        if line.startswith('#'):
            if y:c.showPage()
            c.setFillColorRGB(.07,.12,.24)
            c.rect(0,742,595,100,fill=1,stroke=0)
            c.setFillColorRGB(.42,.9,.84)
            c.setFont('Helvetica-Bold',11)
            c.drawString(42,804,'CINEMIND AI     /     '+str(c.getPageNumber()).zfill(2))
            c.setFillColorRGB(1,1,1)
            c.setFont('Helvetica-Bold',21)
            c.drawString(42,765,line[2:])
            y=710
            continue
        bold=line.startswith('**')
        font='Helvetica-Bold' if bold else 'Helvetica'
        c.setFillColorRGB(.04,.37,.37) if bold else c.setFillColorRGB(.07,.12,.24)
        size=10.7 if 'Viva' in path else 11.7
        c.setFont(font,size)
        for row in simpleSplit(line.strip('*'),font,size,510):
            c.drawString(42,y,row)
            y-=14 if 'Viva' in path else 16
        y-=5 if bold else 11
    if overview:
        assert y>220,y
        c.drawImage(str(graphic('d01')),42,38,510,184,preserveAspectRatio=True)
    c.save()

base='presentation/Viva_Questions_and_Answers'
render(base+'.md',base+'.pdf')
render('docs/Project_Abstract.md','docs/Project_Overview.pdf',True)
render('docs/Project_Synopsis.md','docs/Project_Synopsis.pdf')
subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error','-i','presentation/CineMind_AI_Demo.mp4',
    '-vf','fps=1/10,scale=300:-1,tile=4x5','-frames:v','1','artifacts/video.jpg'],check=True)

