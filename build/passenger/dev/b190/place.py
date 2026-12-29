# place.py: where every piece of skin lies in the pictures. prep.py takes its picture places from here and paint.py paints with the same ones.
# REG[name]=(picture, x of the left edge, y of the top edge, pixels a metre, lowest a, highest a, lowest b, highest b, a runs left, b runs up). a and b are metres; at() gives pixels
M=16 # empty rim round every piece
ROWS={ # picture: [pixels a metre, [rows of (name, a from, a to, b from, b to, a runs left, b runs up)]]
 # body: a = place along the body (nose -7.27), b = way along the skin up from the widest line
 'b190.png':[240,[[('bodyL',-7.30,9.36,-1.50,1.50,0,1)],[('bodyR',-7.30,9.36,-1.50,1.50,1,1)]]],
 # fin and its long spine seen from the side; the pod on top by the way round it
 'b190f.png':[240,[[('finL',4.0,10.2,.20,2.66,0,1)],[('finR',4.0,10.2,.20,2.66,1,1)],[('podL',8.05,10.42,-.32,.32,0,1),('podR',8.05,10.42,-.32,.32,1,1)]]],
 # wing: a = way along the span, b = along the body. Seen from above and from below with the nose up
 'b190w.png':[140,[[('wingtL',0.0,9.4,-1.04,2.0,1,0)],[('wingtR',0.0,9.4,-1.04,2.0,0,0)],[('wingbL',0.0,9.4,-1.04,2.0,0,0)],[('wingbR',0.0,9.4,-1.04,2.0,1,0)]]],
 # engine housings: a = along the body, b = way round from the side line; o = outer side, i = inner side; well = the bay of the main wheels, ceiling and walls unfolded; spin and lip = what the polished spinner and the lip of the intake mirror, by the angle of the skin (a quarter metre a radian)
 'b190e.png':[200,[[('engLo',-2.45,1.50,-1.02,.72,0,1),('well',-.80,.74,-.74,.74,0,1)],[('engLi',-2.45,1.50,-1.02,.72,1,1)],[('engRo',-2.45,1.50,-1.02,.72,1,1)],[('engRi',-2.45,1.50,-1.02,.72,0,1)],[('spin',0,.74,-.41,.41,0,1),('lip',0,.14,-.41,.41,0,1)]]],
 # wheels: the hub seen from the side, the tyre by the way round its section; pipe = the exhaust (a = along, b = round it); glass of the lamps, everything small that needs many pixels
 'b190g.png':[400,[[('hub',-.17,.17,-.17,.17,0,1),('nub',-.17,.17,-.17,.17,0,1),('tyre',0,.10,-.32,.32,0,1),('pipe',0,.52,-.24,.24,0,1),('landL',-.13,.13,-.18,.18,0,1),('landR',-.13,.13,-.18,.18,1,1)],[('tipL',-.30,.34,-.18,.18,0,1),('tipR',-.30,.34,-.18,.18,1,1),('face',-.11,.11,-.11,.11,0,1)],[('frameL',-5.10,-4.42,.38,1.34,0,1),('frameR',-5.10,-4.42,.38,1.34,1,1)],[('cwinL',-4.82,-3.86,.08,.72,0,1),('cwinR',-4.82,-3.86,.08,.72,1,1)]]],
 # tailplane (a = span, b = along the body), small fins below it, the fins on the body and the plates below the tail
 'b190t.png':[150,[[('tailtL',0.0,2.90,8.45,10.42,1,0),('tailtR',0.0,2.90,8.45,10.42,0,0)],[('tailbL',0.0,2.90,8.45,10.42,0,0),('tailbR',0.0,2.90,8.45,10.42,1,0)],[('letLo',9.45,10.10,1.88,2.72,0,1),('letLi',9.45,10.10,1.88,2.72,1,1),('letRo',9.45,10.10,1.88,2.72,1,1),('letRi',9.45,10.10,1.88,2.72,0,1)],[('stabtL',0.30,1.70,6.40,7.75,1,0),('stabtR',0.30,1.70,6.40,7.75,0,0),('stabbL',0.30,1.70,6.40,7.75,0,0),('stabbR',0.30,1.70,6.40,7.75,1,0)],[('plateLo',5.95,8.80,-1.0,.20,0,1),('plateLi',5.95,8.80,-1.0,.20,1,1)],[('plateRo',5.95,8.80,-1.0,.20,1,1),('plateRi',5.95,8.80,-1.0,.20,0,1)]]]
}
REG={}; SIZE={}
for pic,(k,rows) in ROWS.items():
    y=M; W=0
    for row in rows:
        x=M; h=0
        for n,a0,a1,b0,b1,fa,fb in row: REG[n]=(pic,x,y,k,a0,a1,b0,b1,fa,fb); x+=int((a1-a0)*k)+M; h=max(h,int((b1-b0)*k))
        y+=h+M; W=max(W,x)
    SIZE[pic]=((W+7)//8*8,(y+7)//8*8)
def at(n,a,b): # place in pixels, from the top left corner
    _,x,y,k,a0,a1,b0,b1,fa,fb=REG[n]; return (x+((a1-a) if fa else (a-a0))*k, y+((b1-b) if fb else (b-b0))*k)
def uv(n,a,b): w,h=SIZE[REG[n][0]]; x,y=at(n,a,b); return (x/w,1-y/h) # picture place as the .ac file wants it
if __name__=='__main__': print(SIZE)
