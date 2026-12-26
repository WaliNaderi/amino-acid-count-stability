from model import *
def judge(key,ctx,priority):
 l,_,r=ctx.partition(' TARGET ')
 l=l[-80:];r=r[:94]
 unit=re.match(r'[ -]+(?:[a-z-]+ )?amino acids?\b',r)
 after=r[unit.end():] if unit else r
 if key=='0' or re.search(r'^(?: peptide)? (?:excipient|linker|spacer|substitution|deletion|insertion|replacement|mutation|solution|mixture|changes|segment|leader|extension|b-domain|domain|of (?:the )?(?:native|endogenous))',after):return -5,'modifier'
 if re.search(r'^(?:[ -](?:heavy|light) chains?| (?:of the )?(?:ch[12]|fc )| (?:were |are )?(?:removed|deleted|replaced|substituted))',after):return -5,'chain/change'
 if re.search(r'(?:light|heavy|alpha|beta|α|β|[ab])[ -]?(?:chain|subunit)(?:[a-z -]{0,32})$|(?:subunit|chain) [ab] [a-z -]{0,32}$|NUM (?:and|or) $|(?:first|additional|addition of|loss of|position|of up to|by) $',l) and 'mature' not in l:return -5,'part'
 if 'terminal' in r[:18] and re.search(r'identical|correspond|consist|contain|represent',l):return 3,'fragment'
 if 'mature' in l[-63:] and not re.search('immature',l):return 2,'mature'
 if re.search(r'^(?: protein| recombinant| fusion| synthetic| polypeptide| peptide| glycoprotein| in length)',after) or re.search(r'consists? of $|composed of $|comprised of $|contains $|has $|length of $',l):
  if priority>0:return 1.15,'length'
 return ({0:-1.6,2:.40,3:.85,4:2.5}[priority],'prior')
def combine(h,d,margins,learn=True):
 res=[]
 for key,lr,sv in margins:
  priority=max(p for v,r,p in h if str(v)==key)
  score,role=max(judge(key,s,priority) for s in d[key].split(' BREAK '))
  evidence=(.5*math.tanh(lr)+.5*math.tanh(2*sv)) if learn else 0
  res.append([key,role,round(score+evidence,6)])
 res.sort(key=lambda x:x[2],reverse=True)
 accept=res and res[0][2]>0 and (len(res)==1 or res[0][2]-res[1][2]>.18)
 return (res[0][0] if accept else ''),res
