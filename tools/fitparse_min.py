import struct,sys,json
def parse(path):
    b=open(path,'rb').read()
    hs=b[0]; dsize=struct.unpack('<I',b[4:8])[0]
    p=hs; end=hs+dsize; defs={}; out={'record':[], 'lap':[], 'session':[], 'event':[]}
    NAMES={20:'record',19:'lap',18:'session',21:'event'}
    last_ts=0
    BT={0x00:('B',1),0x01:('b',1),0x02:('B',1),0x83:('h',2),0x84:('H',2),0x85:('i',4),0x86:('I',4),0x07:('s',1),0x88:('f',4),0x89:('d',8),0x0A:('B',1),0x8B:('H',2),0x8C:('I',4),0x0D:('B',1),0x8E:('q',8),0x8F:('Q',8),0x90:('Q',8)}
    while p<end:
        h=b[p]; p+=1
        if h&0x80:  # compressed timestamp
            lt=(h>>5)&3; toff=h&0x1f
            d=defs[lt]; ts=(last_ts&~0x1f)+toff
            if toff < (last_ts&0x1f): ts+=0x20
            last_ts=ts; vals,p=read(b,p,d,BT); vals[253]=ts
            name=NAMES.get(d['g'])
            if name: out[name].append(vals)
            continue
        lt=h&0x0f
        if h&0x40:
            arch=b[p+1]; e='<' if arch==0 else '>'
            g=struct.unpack(e+'H',b[p+2:p+4])[0]; n=b[p+4]; p+=5
            fields=[]
            for i in range(n): fields.append((b[p],b[p+1],b[p+2])); p+=3
            dev=[]
            if h&0x20:
                nd=b[p]; p+=1
                for i in range(nd): dev.append(b[p+1]); p+=3
            defs[lt]={'g':g,'e':e,'f':fields,'dev':dev}
        else:
            d=defs[lt]; vals,p=read(b,p,d,BT)
            if 253 in vals and vals[253] is not None: last_ts=vals[253]
            name=NAMES.get(d['g'])
            if name: out[name].append(vals)
    return out
def read(b,p,d,BT):
    vals={}
    for num,size,bt in d['f']:
        raw=b[p:p+size]; p+=size
        fmt,bs=BT.get(bt,('B',1))
        if fmt=='s' or size!=bs: vals[num]=None if size!=bs and fmt!='s' else raw; continue
        v=struct.unpack(d['e']+fmt,raw)[0]
        inval={'B':0xFF,'b':0x7F,'h':0x7FFF,'H':0xFFFF,'i':0x7FFFFFFF,'I':0xFFFFFFFF}.get(fmt)
        if bt in (0x0A,0x8B,0x8C): inval=0
        vals[num]=None if v==inval else v
    for s in d['dev']: p+=s
    return vals,p
if __name__=='__main__':
    o=parse(sys.argv[1]); json.dump(o,open(sys.argv[2],'w'),default=str)
    print({k:len(v) for k,v in o.items()})
