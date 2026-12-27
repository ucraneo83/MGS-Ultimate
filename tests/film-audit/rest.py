# the films the switch has to start: stage as in the script, story value as near as the script's conditions say
import json,re; exec(open((__import__('os').environ['MGS_TOOLS']+'/plan2.py')).read().split("if __name__")[0])
S={'1.7':17,'1.8':17,'1.9':18,'1.10':18,'1.12':21,'1.27':47,'1.28':49,'1.32':66,'1.39':84,'1.43':96,'1.49':111,'1.50':111,'1.51':111,'1.52':111,'1.65':157,'1.70':173,'1.72':177,'1.77':198}
F1=json.load(open(B+'films.json'))
for k in rest:
    st=[a for a,i,_ in ST[k] if i==0xa242] or [a for a,_,_ in ST[k]]; d,i=k.split('.'); print(k,st[:3],C[k][0],S.get(k,''))
S.update({'2.10':84,'2.22':254,'2.23':254,'2.24':254,'2.25':254,'2.26':254,'2.27':254,'2.29':254,'2.30':254,'2.31':254,'2.3':207,'2.28':'-'})
with open((__import__('os').environ['MGS_TOOLS']+'/rest.txt'),'w',newline='\n') as f:
    for k in sorted(rest,key=lambda k:-C[k][0]):
        if k in('2.0','2.37','2.36'): continue # the same films as 1.0, 2.35 and 2.34
        st=[a for a,i,_ in ST[k] if i==0xa242] or [a for a,_,_ in ST[k]]; f.write(f"{k} {st[0]} {S.get(k) or '-'} {min(C[k][0]*2+700,17000)}\n")
