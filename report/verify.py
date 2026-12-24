import pypdfium2 as pdf
from PIL import Image
from pathlib import Path
p=pdf.PdfDocument('../output/pdf/UIR3_2-5.pdf')
assert len(p)==27
for a in range(0,27,9):
    sheet=Image.new('RGB',(1080,1530),'#cccccc')
    for n in range(9):
        page=p[a+n]
        im=page.render(scale=1.4).to_pil()
        im.save(f'/private/tmp/uir3-page{1+a+n}.png')
        im.thumbnail((357,507))
        sheet.paste(im,(n%3*360,n//3*510))
        txt=page.get_textpage().get_text_range()
        assert len(txt)>150 and '\ufffd' not in txt
    sheet.save(f'/private/tmp/uir3-{a}.png')
