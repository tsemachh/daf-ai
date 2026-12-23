import sys,os
b=open(sys.argv[1],'rb').read(); i=b.index(b'\n\n'); p=i+2; n=0
for l in b[:i].decode().split('\n'):
    f,s=l.split(); s=int(s); open('/tmp/tz/pdf/'+f,'wb').write(b[p:p+s]); p+=s; n+=1
print(n,'files',p==len(b))
