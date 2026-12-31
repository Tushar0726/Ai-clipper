# align.align(lines, heard): give every word of the written script its time in the recording.
# lines = [str], heard = [[start, end, word]] from the transcriber (its spelling is unreliable, so words are matched by sound-alike letters)
import re,difflib,functools
EQ=str.maketrans({'श':'स','ष':'स','ण':'न','ञ':'न','ङ':'न','ध':'द','ढ':'द','ड':'द','ठ':'ट','थ':'त','ट':'त','भ':'ब','फ':'प','घ':'ग','ख':'क','छ':'च','झ':'ज','ई':'इ','ऊ':'उ','ी':'ि','ू':'ु','ै':'े','ौ':'ो','ॉ':'ो','ऑ':'ओ'})
def nk(w): return re.sub(r'[^\u0900-\u097f\w]|[़्ंँ]','',w).lower().translate(EQ) or '-'
def align(lines,heard):
    W=[(i,w) for i,l in enumerate(lines) for w in l.split()]; A=[nk(w) for _,w in W]; B=[nk(h[2]) for h in heard]; n,m=len(A),len(B)
    sim=functools.lru_cache(None)(lambda a,b:difflib.SequenceMatcher(None,a,b,False).ratio())
    G=-.35; F=[[0]*(m+1) for _ in range(n+1)]; P=[[None]*(m+1) for _ in range(n+1)]
    for i in range(n+1):
        for j in range(m+1):
            if not i and not j: continue
            if n>500 and abs(i/n-j/m)>.06: F[i][j]=-1e9; P[i][j]=(1,1) if i and j else (1,0) if i else (0,1); continue  # a long recording: only look near the diagonal
            c=[]
            if i and j: c.append((F[i-1][j-1]+1.6*sim(A[i-1],B[j-1])-.6,(1,1)))
            if i: c.append((F[i-1][j]+G,(1,0)))
            if j: c.append((F[i][j-1]+G,(0,1)))
            if i>1 and j: c.append((F[i-2][j-1]+1.6*sim(A[i-2]+A[i-1],B[j-1])-.7,(2,1)))
            if i and j>1: c.append((F[i-1][j-2]+1.6*sim(A[i-1],B[j-2]+B[j-1])-.7,(1,2)))
            F[i][j],P[i][j]=max(c)
    T=[None]*n; i,j=n,m; good=0
    while i or j:
        a,b=P[i][j]
        if a==1 and b: T[i-1]=(heard[j-b][0],heard[j-1][1]); good+=sim(A[i-1],''.join(B[j-b:j]))>.5
        if a==2: s,e=heard[j-1][:2]; q=s+(e-s)*len(A[i-2])/(len(A[i-2])+len(A[i-1])); T[i-2]=(s,q); T[i-1]=(q,e); good+=2
        i-=a; j-=b
    k=0
    while k<n:  # words the transcriber dropped share the gap between their neighbours
        if T[k]: k+=1; continue
        e=k
        while e<n and not T[e]: e+=1
        s0=T[k-1][1] if k else 0; s1=T[e][0] if e<n else s0+.3*(e-k); d=max(.05,(s1-s0)/(e-k))
        for q in range(k,e): T[q]=(s0+d*(q-k),s0+d*(q-k+1))
        k=e
    return [[W[q][0],W[q][1],round(T[q][0],2),round(T[q][1],2)] for q in range(n)],good/n
