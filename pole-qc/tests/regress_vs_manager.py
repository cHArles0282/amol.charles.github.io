import sys, json, collections, openpyxl
sys.path.insert(0,'/home/user/amol.charles.github.io/pole-qc')
from pole_qc.vital import load_vital, run_vital_checks
U='/root/.claude/uploads/e0bec7b5-faca-57a1-99a5-7d90e67a5a3d/'
f=U+'303e0b06-Application_01_Vital_Pole_Data_Sheet_TDS_Fitchburg_WI_QC_checked_V3.xlsx'
rules=json.load(open('/home/user/amol.charles.github.io/pole-qc/rules/mge.json'))
poles=load_vital(f); print(len(poles),'poles')
mine=run_vital_checks(poles,rules)
ref=[r for r in openpyxl.load_workbook(f)['QC_Findings'].iter_rows(min_row=2,values_only=True)]
cats=set(x.category for x in mine)|{'DATA','Y FLAG','MR MATH ERROR','MR ITEM NOT IN EXISTING','MR NOTE DUPLICATED','SINGLE-SPAN RESAG (MG&E A5)','COMM-COMM < 12"'}
for c in sorted(cats):
    a={(x.item,x.text) for x in mine if x.category==c}; b={(str(r[1]),r[4]) for r in ref if r[3]==c}
    ai={x[0] for x in a}; bi={x[0] for x in b}
    print(f"\n## {c}: mine {len(a)} ref {len(b)} | poles only-mine {sorted(ai-bi)} only-ref {sorted(bi-ai)}")
    if '-v' in sys.argv:
        for x in sorted(a-b)[:6]: print('   mine+',x)
        for x in sorted(b-a)[:6]: print('   ref +',x)
