p='/work/w4/dev/b77w/sheet.py'; s=open(p).read()
def R(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:70]); s=s.replace(a,b)
R("def livery(name,P,K,only=None)",'''def united(): # the letters drawn anew as shapes, 200 px per metre, measured on the background picture (there the windows run through them)
    q=200; w,h=int(14.34*q),int(1.66*q); I=Image.new('L',(w,h),0); d=ImageDraw.Draw(I); X=lambda x:(x-9.84)*q; b=lambda x0,x1,y0,y1:d.rectangle([X(x0),y0*q,X(x1),y1*q],fill=255); t=.51; g=.36
    b(9.84,11.76,0,.80); d.ellipse([X(9.84),0,X(11.76),h-1],fill=255); d.rectangle([X(9.84+t),0,X(11.76-t),.80*q],fill=0); d.ellipse([X(9.84+t),.36*q,X(11.76-t),h-1-g*q],fill=0)
    b(12.70,12.70+t-.04,0,2); b(14.58-t+.04,14.58,0,2); d.polygon([(X(12.70),0),(X(13.17),0),(X(14.58),h),(X(14.10),h)],fill=255); b(15.68,16.18,0,2); b(17.02,18.84,0,g); b(17.67,18.18,0,2)
    b(19.66,20.17,0,2); b(19.66,21.32,0,g); b(19.66,21.12,.66,.96); b(19.66,21.32,1.66-g,1.66)
    d.rounded_rectangle([X(22.22),0,X(24.18),h-1],.83*q,fill=255); b(22.22,23.0,0,2); d.rounded_rectangle([X(22.22+t),g*q,X(24.18-t),h-1-g*q],.46*q,fill=0); b(22.22+t,23.0,g,1.66-g)
    return np.asarray(I).astype('f4')[...,None]/255,9.84,.10,14.34,1.66,(28,20,160),1.76
def livery(name,P,K,only=None)''')
R("        out[m]=bil(up,u.clip(.002,.998),w.clip(.002,.998))\n",'''        out[m]=bil(up,u.clip(.002,.998),w.clip(.002,.998))
        if kd==1 and name=='UnitedAirlines' and v=='300':
            L,x0,z0,wd,ht,col,_=united(); a=np.where(l,s-x0,24.18-s); cl=(a>-.45)&(a<wd+.45)&(z>z0-.12)&(z<z0+ht+.15); c=out[m]; c[cl]=250; i=(a>0)&(a<wd)&(z>z0)&(z<z0+ht); k=bil(L,(a[i]/wd).clip(0,.9999),((z[i]-z0)/ht).clip(.0001,.9999)); c[i]=250*(1-k)+np.array(col)*k; out[m]=c
''')
R("TAIL,TS=(72.4,1) if v=='300' else (62.3,62.93/73.06)\n","TA,TAIL=(70.4,73.0) if v=='300' else J.get('tailend',(60.3,62.9))\n")
R("e=body&(S>69.6*TS)&(S<TAIL)&(K==1); h,_,_=rows_fill(im,~e); im[e]=h[e]",'''e=body&(S>TA)&(S<TAIL)
    for y in np.nonzero(e.any(1))[0]: x=np.nonzero(e[y])[0]; im[y,x]=np.median(im[y,max(0,x[0]-40):max(1,x[0]-1)],0)''')
open(p,'w').write(s)
