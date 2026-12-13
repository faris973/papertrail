from PIL import Image, ImageDraw
from pathlib import Path

img = Image.new("RGBA", (256,256))
d = ImageDraw.Draw(img)
d.rounded_rectangle((4,4,252,252), radius=57, fill="#272c29")
for x,y,color in [(40,81,"#dc6748"),(65,58,"#a4b990"),(90,35,"#faf9f6")]:
    d.rounded_rectangle((x,y,x+122,y+140),radius=13,fill=color)
for y,w in [(74,68),(100,68),(126,43)]:
    d.rounded_rectangle((117,y,117+w,y+10),radius=5,fill="#414e3a")
img.save(Path(__file__).with_name("papertrail.ico"),sizes=[(i,i) for i in (16,24,32,48,64,128,256)])
