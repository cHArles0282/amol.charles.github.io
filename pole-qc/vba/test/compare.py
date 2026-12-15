import openpyxl, collections, sys
def load(p):
    wb=openpyxl.load_workbook(p); ws=wb["QC_Findings"]
    c=collections.Counter()
    for r in ws.iter_rows(min_row=2,values_only=True):
        if r[0] and r[3]: c[(int(r[0]),r[3],str(r[4]))]+=1
    return wb,c
wa,a=load(sys.argv[1]); wb,b=load(sys.argv[2])
print("python",sum(a.values()),"vba",sum(b.values()))
for name,d in (("ONLY PYTHON",a-b),("ONLY VBA",b-a)):
    print(name,sum(d.values()))
    for k in sorted(d): print(" ",k)
