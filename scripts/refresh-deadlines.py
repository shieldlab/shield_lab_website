import json,re,urllib.request,zipfile,io,datetime,pathlib,sys
import yaml
from pathlib import Path
groups={
'Education':'AIED|EDM|ITiCSE|Learning@Scale|SIGCSE TS|ICER|LAK|FIE|ASEE|Koli Calling|ISLS|ICALT',
'Security & privacy': 'USENIX Security|IEEE S&P|CCS|NDSS|PETS|AsiaCCS|RAID|ACSAC|ESORICS|SOUPS|SaTML|USENIX SAIS|CAMLIS|ACM AISec',
'AI & ML':'NeurIPS|ICML|ICLR|AAAI|IJCAI|AISTATS|UAI|KDD|MLSys|AIware|IASEAI',
'NLP':'ACL|EMNLP|NAACL|COLING|EACL|AACL|COLM',
'Vision & multimedia':'CVPR|ICCV|ECCV|ACM MM|WACV|ICME|ICASSP|Interspeech',
'Sensing & CPS':'UbiComp|ISWC|SenSys|IPSN|IoTDI|ICCPS|MobiSys|MobiCom|PerCom',
'Networking & communications':'ICC|GLOBECOM|INFOCOM|WCNC|VTC|ICCCN|LCN|ICNP|CoNEXT|SIGCOMM|NSDI|SECON',
'Forensics':'DFRWS USA|DFRWS EU|WIFS|IH&MMSec'}
venues={v:g for g,s in groups.items() for v in s.split('|')}
def key(x):return re.sub('[^a-z0-9]','',str(x).lower())
names={key(v):v for v in venues}
names.update(sigcse='SIGCSE TS',las='Learning@Scale',aisec="ACM AISec",ieeeicc="ICC",ieeeglobecom="GLOBECOM",ieeeinfocom="INFOCOM",usenixsecuritysymposium='USENIX Security',usenixsec='USENIX Security',security='USENIX Security',sp='IEEE S&P',ieeesp='IEEE S&P',oakland='IEEE S&P',acmccs='CCS',acmasiaccs='AsiaCCS',mm='ACM MM',imwut='UbiComp',popets='PETS')
rows=[]
def add(v,y,label,d,url,info='',zone='AoE',source='Official'):
    rows.append([v,str(y),label,str(d),url,info,zone,source])
add('USENIX SAIS',2027,'Paper submission','2027-02-04 23:59','https://www.usenix.org/conference/sais27/call-for-papers','Secure Agentic-AI Systems · Santa Clara · Jun 7–8 · Decision Mar 16 · Preliminary CFP')
add('AIware',2027,'Main track','2027-02-26','https://conf.researchr.org/home/aiware-2027','AI engineering · Shenzhen · Jul 13–14 · Decision Apr 16 · Confirm time with organizers','Check CFP')
# Official main-track schedules take precedence over aggregated dates.
education={
 'ITiCSE':('https://iticse.acm.org/2027/important-dates/','Computing education · Decision Mar 15 · Jul 12–14','Check CFP',[('Mandatory abstract','01-11'),('Full paper','01-18')]),
 'AIED':('https://www.aied-conference.org/2027/important-dates','AI in education · Adelaide · Decision Mar 31','AoE',[('Abstract','01-22'),('Main track paper','02-01')]),
 'Learning@Scale':('https://learningatscale.hosting.acm.org/las2027/call-for-papers/','Research and work in progress · Learning at scale','AoE',[('Abstract','01-30'),('Paper','02-06')]),
 'EDM':('https://educationaldatamining.org/edm2027/important-dates/','Educational data mining · Decision Apr 6 · Jul 18–23','AoE',[('Abstract','02-08'),('Full or short paper','02-15')])}
for name,(url,info,zone,dates) in education.items():
    for label,day in dates:
        add(name,2027,label,'2027-'+day+(' 23:59' if zone=='AoE' else ''),url,info,zone)
arr='https://aclrollingreview.org/dates'
for v in ['NAACL','COLING','ACL']:
    add(v,2027,'Commitment','2027-03-15' if v=='ACL' else '2026-12-23',arr,'For reviewed ARR papers','Check ARR')
add('ACL',2027,'ARR submission','2027-01-04',arr,'Final eligible cycle','Check ARR')
for label,d in [('Abstract','14'),('Full paper','22')]:
    add('ICML',2027,label,'2027-01-'+d,'https://icml.cc/Conferences/2027/Dates')
for label,d in [('Registration','19'),('Full paper','26')]:
    add('USENIX Security',2027,label,'2027-01-'+d,'https://www.usenix.org/conference/usenixsecurity27/call-for-papers','Cycle 2 · Denver · Aug 11–13')
page=Path(__file__).resolve().parents[1]/'dist'/'deadlines.html'
today=datetime.date.today()
stamp=''
base_count=len(rows)
if '--initial' not in sys.argv:
    with urllib.request.urlopen('https://codeload.github.com/ccfddl/ccf-deadlines/zip/refs/heads/main',timeout=90) as f:
        z=zipfile.ZipFile(io.BytesIO(f.read()))
    matched=set()
    for p in z.namelist():
        if '/conference/' not in p or not p.endswith(('.yml','.yaml')):continue
        try: data=yaml.safe_load(z.read(p))
        except yaml.YAMLError:continue
        for item in data if isinstance(data,list) else [data]:
            if not isinstance(item,dict):continue
            v=names.get(key(item.get('title'))) or names.get(key(Path(p).stem))
            if v=='USENIX SAIS' and 'agentic' not in str(item.get('description','')).lower():continue
            if not v:continue
            matched.add(v)
            for c in item.get('confs') or []:
                y=str(c.get('year'))
                url=str(c.get('link'))
                if not re.match('https?://',url) or (y=='2027' and v in list(education)+['USENIX SAIS','AIware','ACL','NAACL','COLING','USENIX Security','ICML']):continue
                for t in c.get('timeline') or []:
                    for field,label in [('abstract_deadline','Abstract / registration'),('deadline','Submission')]:
                        d=str(t.get(field,''))
                        try: day=datetime.date.fromisoformat(d[:10])
                        except ValueError:continue
                        if day<today-datetime.timedelta(days=90):continue
                        info=' · '.join(str(i) for i in [t.get('comment'),c.get('place'),c.get('date')] if i and i!='TBD')
                        add(v,y,label,d,url,info,str(c.get('timezone') or 'Check venue'),'CCFDDL')
    print('Matched',sorted(matched))
    if len(matched)<15 or len(rows)<=base_count:raise RuntimeError('Incomplete feed. Keeping previous page.')
    stamp=str(today)
payload=json.dumps([venues,rows,stamp],ensure_ascii=False).replace('<',r'\u003c')
html=page.read_text()
assert html.count('/*DATA*/')==2
page.write_text(re.sub(r'/\*DATA\*/.*?/\*DATA\*/',lambda m:'/*DATA*/'+payload+'/*DATA*/',html))
