import sys; from PIL import Image
B='/work/w4/dev/b77w/'; N=sys.argv[1:]; W=Image.new('RGB',(2000,610*len(N)))
for i,n in enumerate(N):
    I=Image.open(B+'paint%s.png'%n); W.paste(I.crop((300,100,1500,460)).resize((1000,300)),(0,i*610)); W.paste(I.crop((1500,100,2700,460)).resize((1000,300)),(1000,i*610)); W.paste(I.crop((300,655,1500,1015)).resize((1000,300)),(0,i*610+300)); W.paste(I.crop((1500,655,2700,1015)).resize((1000,300)),(1000,i*610+300))
W.save(B+'z.png')
