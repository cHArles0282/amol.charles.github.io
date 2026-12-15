# usage: python3 run_lo.py doc_or_empty module1.bas [module2.bas ...] -- MacroName
import sys, os, time, subprocess, uno
from com.sun.star.beans import PropertyValue
args = sys.argv[1:]; i = args.index("--"); files, macro = args[:i], args[i+1]
doc_path = files[0]; mods = files[1:]
p = subprocess.Popen(["soffice", "--headless", "--invisible", "--norestore", "--accept=socket,host=localhost,port=2002;urp;"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
local = uno.getComponentContext()
res = local.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", local)
for _ in range(60):
    try: ctx = res.resolve("uno:socket,host=localhost,port=2002;urp;StarOffice.ComponentContext"); break
    except Exception: time.sleep(0.5)
smgr = ctx.ServiceManager
desk = smgr.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
def pv(n, v): x = PropertyValue(); x.Name = n; x.Value = v; return x
url = uno.systemPathToFileUrl(os.path.abspath(doc_path)) if doc_path != "new" else "private:factory/scalc"
doc = desk.loadComponentFromURL(url, "_blank", 0, (pv("Hidden", True), pv("MacroExecutionMode", 4)))
libs = doc.BasicLibraries
if not libs.hasByName("QC"): libs.createLibrary("QC")
libs.VBACompatibilityMode = True
lib = libs.getByName("QC")
for m in mods:
    name = os.path.splitext(os.path.basename(m))[0]
    code = open(m, encoding="latin-1").read()
    code = "\n".join(l for l in code.splitlines() if not l.startswith("Attribute VB_"))
    if "VBASupport" not in code: code = "Option VBASupport 1\n" + code
    if lib.hasByName(name): lib.removeByName(name)
    if m.endswith(".cls"):
        from com.sun.star.script import ModuleInfo
        mi = ModuleInfo(); mi.ModuleType = 1   # CLASS
        if lib.hasModuleInfo(name): lib.removeModuleInfo(name)
        lib.insertModuleInfo(name, mi)
    lib.insertByName(name, code)
sp = doc.getScriptProvider()
s = sp.getScript(f"vnd.sun.star.script:QC.{macro}?language=Basic&location=document")
try:
    r = s.invoke((), (), ())
    print("RESULT:", r[0])
except Exception as e:
    print("ERROR:", e)
# LibreOffice's VBA Workbook.Save does not write .xlsx: store the output workbook(s) here
en = desk.Components.createEnumeration()
while en.hasMoreElements():
    c = en.nextElement()
    u = getattr(c, "URL", "")
    if u.endswith("_QC_checked.xlsx"):
        c.storeToURL(u, (pv("FilterName", "Calc MS Excel 2007 XML"), pv("Overwrite", True)))
        print("stored", u)
try: doc.close(True)
except Exception: pass
try: desk.terminate()
except Exception: pass
p.wait(timeout=20)
