#!/usr/bin/env python3
"""Build edit_version edits (old_text/new_text) that turn <old.html> into <new.html>, line-based, each old_text unique.
usage: make_edits.py old.html new.html out.json"""
import difflib,json,sys
a=open(sys.argv[1],encoding="utf8").read();b=open(sys.argv[2],encoding="utf8").read()
A=a.splitlines(keepends=True);B=b.splitlines(keepends=True)
ops=[o for o in difflib.SequenceMatcher(None,A,B,autojunk=False).get_opcodes() if o[0]!="equal"]
# group ops whose line ranges are within 2 lines
groups=[]
for o in ops:
    if groups and o[1]-groups[-1][-1][2]<=2: groups[-1].append(o)
    else: groups.append([o])
edits=[]
for g in groups:
    i1,i2=g[0][1],g[-1][2];j1,j2=g[0][3],g[-1][4];c=0
    while True:
        s=max(0,i1-c);e=min(len(A),i2+c);old="".join(A[s:e])
        if old and a.count(old)==1:break
        c+=1
    new="".join(A[s:i1])+"".join(B[j1:j2])+"".join(A[i2:e])
    edits.append({"old_text":old,"new_text":new})
# verify
t=a
for e in edits:
    assert t.count(e["old_text"])==1;t=t.replace(e["old_text"],e["new_text"])
assert t==b
json.dump(edits,open(sys.argv[3],"w",encoding="utf8"),ensure_ascii=False)
print(len(edits),sum(len(e["old_text"]) for e in edits),sum(len(e["new_text"]) for e in edits))
