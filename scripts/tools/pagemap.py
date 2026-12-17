# Build PDF page -> printed page map per book from page-number lines at the top or bottom of each page text.
import os,re,json,sys,collections
root=sys.argv[1];out={}
for b in sorted(os.listdir(root)):
    d=os.path.join(root,b)
    if not os.path.isdir(d):continue
    files=sorted(f for f in os.listdir(d) if re.match(r'p\d{4}\.txt$',f))
    obs={}
    for f in files:
        n=int(f[1:5]);L=[l.strip() for l in open(os.path.join(d,f),errors='ignore').read().splitlines() if l.strip()]
        cand=L[:3]+L[-3:]
        for l in cand:
            m=re.match(r'^(\d{1,3})(\s|$)',l) or re.search(r'(?:^|\s|•)(\d{1,3})$',l)
            if m:
                v=int(m.group(1))
                if 0<n-v<60: obs.setdefault(n,[]).append(n-v)
    # offset per page: most common offset in a window of +-6 pages
    offs={}
    for n in range(1,len(files)+1):
        c=collections.Counter(o for k in range(n-6,n+7) for o in obs.get(k,[]))
        if c:
            o,cnt=c.most_common(1)[0]
            if cnt>=3: offs[n]=o
    out[b]={'pages':len(files),'offset':offs}
    vals=collections.Counter(offs.values())
    print(f'{b:18} pages={len(files):4} confident={len(offs):4} offsets={dict(vals.most_common(4))}')
json.dump(out,open(sys.argv[2],'w'))
