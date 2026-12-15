# Pole QC - Excel macro version

An Excel workbook that runs the same QC as `team_round.py --first`. You can send it to the design vendor so they can check a submittal before they send it in.

- **Inputs:**
  - the Vital Pole Data Sheet (.xlsx), in the 2026 layout or the older one;
  - the O-Calc Pro Analysis Report (PDF);
  - the O-Calc Pro Summary Report (PDF, optional).
- **Output:** `<Vital name>_QC_checked.xlsx`, saved next to the Vital. It contains these sheets:
  - QC_Summary
  - Pivot_By_Error
  - Pivot_By_Pole
  - OCalc_Fix_List
  - Midspan_PWR_COMM
  - the Vital sheet, with a QC FINDINGS column added
  - QC_Findings

  The Vital file itself is not changed.
- **Summary Report checks (not in the Python QC):**
  - Each pole is compared with the Analysis Report: pole size, maximum capacity %, and any pole that is in only one of the two reports. These findings are listed as SUMMARY vs ANALYSIS.
  - Guy or anchor systems over 100% of capacity, or marked Inadequate, are listed as GUY/ANCHOR OVER 100%.

## Files

| File | What it is |
|---|---|
| `PoleQC.bas` | The QC: reads the Vital, reads the O-Calc reports, runs the checks, writes the sheets. It also holds the `RunQC` button macro and the one-time `SetupToolSheet` macro. |
| `QCPlatform.bas` | Windows services: `Scripting.Dictionary`, `VBScript.RegExp`, and `pdftotext.exe`. |
| `test/` | Runs the macro headless in LibreOffice and compares the result with `team_round.py` (see "Testing" below). |

## Build the tool (once, about 2 minutes)

1. Open a new, blank workbook in Excel.
2. Press **Alt+F11** to open the VBA editor. Choose **File > Import File...** and import `PoleQC.bas`, then do the same for `QCPlatform.bas`.
3. Close the VBA editor. Press **Alt+F8**, select **SetupToolSheet**, and click **Run**. This creates a "QC Tool" sheet with instructions and a **Run QC** button.
4. Delete the empty Sheet1 if you like. Save the workbook as **Excel Macro-Enabled Workbook (.xlsm)**, for example `Pole_QC_Tool.xlsm`.
5. Get `pdftotext.exe`:
   - Download the Xpdf command line tools for Windows from https://www.xpdfreader.com/download.html. They are free.
   - Unzip them and copy `bin64\pdftotext.exe` into the folder that holds `Pole_QC_Tool.xlsm`.

To send the tool, zip that folder (`Pole_QC_Tool.xlsm` and `pdftotext.exe`).

## Vendor: first run

1. Unzip the folder.
2. Unblock the workbook. Windows blocks macros in files that came from email or the internet. Right-click `Pole_QC_Tool.xlsm`, choose **Properties**, tick **Unblock**, and click **OK**.
3. Open the workbook and click **Enable Content**.
4. Click **Run QC** and pick the three files when asked: the Vital, the Analysis PDF, then the Summary PDF. Click Cancel at the third prompt to skip the Summary Report.

If the run stops, the message says which step it was on (for example "O-Calc checks, sheet row 23") and what went wrong.

## Keeping it in step with the Python QC

`PoleQC.bas` is a port of `pole_qc/vital.py`, `pole_qc/ocalc.py`, `pole_qc/extract_ocalc.py` and `team_round.py`. It covers the categories the QC team reports. When a check or its wording changes in the Python code, change it in `PoleQC.bas` too, then run the test below.

Excel VBA differs from Python in ways that matter here:

- VBA does not short-circuit `And` and `Or`. Guard array indexes with nested `If`s.
- Names are not case-sensitive, so a variable must not share a name with a VBA function. For example, a variable `NOW` would hide `Now()`.

## Testing (Linux, LibreOffice)

```bash
pole-qc/vba/test/run_case.sh /tmp/qc_vba TEMPLATE_QC_checked.xlsx VITAL.xlsx ANALYSIS.pdf [SUMMARY.pdf]
```

This script:

1. runs `team_round.py --first` on the inputs;
2. runs `PoleQC.bas` in headless LibreOffice. `test/QCPlatformLO.bas` and `test/TDict.cls` stand in for the dictionary and RegExp, which LibreOffice doesn't have.
3. compares the two `QC_Findings` sheets finding by finding.

Results on 2026-12-15: App 04 matched 381 of 381, App 03 matched 64 of 64, and App 02 (old layout) matched 25 of 25. The extra SUMMARY vs ANALYSIS findings on App 02 come from a Summary Report built from a different model version.

LibreOffice can't test the parts that need Excel: the file pickers, `pdftotext.exe`, and the button.
