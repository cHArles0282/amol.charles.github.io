#!/bin/bash
# Run the Excel macro (PoleQC.bas) headless in LibreOffice and compare it with team_round.py --first.
# usage: run_case.sh WORKDIR TEMPLATE_QC_checked.xlsx VITAL.xlsx ANALYSIS.pdf [SUMMARY.pdf]
# LibreOffice has no Scripting.Dictionary / VBScript.RegExp: QCPlatformLO.bas + TDict.cls stand in for QCPlatform.bas.
set -e
T=$(cd "$(dirname "$0")" && pwd); Q=$(dirname "$(dirname "$T")")
W=$1; TPL=$2; R=$W/run
rm -rf "$R" && mkdir -p "$R"
cp "$3" "$R/vital.xlsx"; cp "$4" "$R/analysis.pdf"
pdftotext -layout -enc UTF-8 "$R/analysis.pdf" "$R/analysis.pdf.txt"
SUM='""'
if [ -n "$5" ]; then cp "$5" "$R/summary.pdf"; pdftotext -layout -enc UTF-8 "$R/summary.pdf" "$R/summary.pdf.txt"; SUM="\"$R/summary.pdf\""; fi
cat > "$W/Harness.bas" <<VB
Function RunTest() As String
    On Error GoTo bad
    RunTest = RunQCCore("$R/vital.xlsx", "$R/analysis.pdf", $SUM, "$R/vital_QC_checked.xlsx")
    Exit Function
bad:
    RunTest = "ERR at " & QCStage & " " & Err.Number & ": " & Err.Description
End Function
VB
(cd "$Q" && python3 -m pole_qc.extract_ocalc "$R/analysis.pdf" "$W/ocalc.xlsx" >/dev/null \
  && python3 team_round.py "$TPL" "$R/vital.xlsx" "$W/ocalc.xlsx" "$W/python_QC_checked.xlsx" --first 2>/dev/null | tail -1)
cd "$T"
timeout 1500 python3 run_lo.py new QCPlatformLO.bas TDict.cls "$Q/vba/PoleQC.bas" "$W/Harness.bas" -- Harness.RunTest
python3 -I compare.py "$W/python_QC_checked.xlsx" "$R/vital_QC_checked.xlsx"
