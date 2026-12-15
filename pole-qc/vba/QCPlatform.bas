Attribute VB_Name = "QCPlatform"
' Windows / Excel services used by PoleQC: dictionary, regular expressions, PDF text.
Option Explicit

Public RxLastPos As Long          ' 0-based start of the last RxFind match
Private RxCache As Object

Public Function NewDict() As Object
    Set NewDict = CreateObject("Scripting.Dictionary")
End Function

Public Sub DSet(ByVal d As Object, ByVal key As Variant, ByVal value As Variant)
    d(key) = value
End Sub

Private Function Rx(ByVal pat As String, ByVal ic As Boolean, ByVal glob As Boolean) As Object
    Dim key As String, r As Object
    If RxCache Is Nothing Then Set RxCache = CreateObject("Scripting.Dictionary")
    key = IIf(ic, "i", "c") & IIf(glob, "g", "1") & pat
    If RxCache.Exists(key) Then
        Set Rx = RxCache(key)
    Else
        Set r = CreateObject("VBScript.RegExp")
        r.Pattern = pat
        r.IgnoreCase = ic
        r.Global = glob
        r.MultiLine = False
        RxCache.Add key, r
        Set Rx = r
    End If
End Function

Private Function MatchArr(ByVal m As Object) As Variant
    Dim out(), i As Long
    ReDim out(0 To m.SubMatches.Count)
    out(0) = m.Value
    For i = 1 To m.SubMatches.Count
        If IsEmpty(m.SubMatches(i - 1)) Then out(i) = "" Else out(i) = CStr(m.SubMatches(i - 1))
    Next
    MatchArr = out
End Function

' first match: Empty, or Array(whole match, group 1, group 2, ...) - unmatched groups are ""
Public Function RxFind(ByVal s As String, ByVal pat As String, Optional ByVal ic As Boolean = False) As Variant
    Dim mc As Object
    Set mc = Rx(pat, ic, False).Execute(s)
    If mc.Count = 0 Then
        RxFind = Empty
    Else
        RxLastPos = mc(0).FirstIndex
        RxFind = MatchArr(mc(0))
    End If
End Function

Public Function RxTest(ByVal s As String, ByVal pat As String, Optional ByVal ic As Boolean = False) As Boolean
    RxTest = Rx(pat, ic, False).Test(s)
End Function

Public Function RxAll(ByVal s As String, ByVal pat As String, Optional ByVal ic As Boolean = False) As Collection
    Dim c As New Collection, mc As Object, m As Object
    Set mc = Rx(pat, ic, True).Execute(s)
    For Each m In mc
        c.Add MatchArr(m)
    Next
    Set RxAll = c
End Function

Public Function RxReplace(ByVal s As String, ByVal pat As String, ByVal repl As String, Optional ByVal ic As Boolean = False) As String
    RxReplace = Rx(pat, ic, True).Replace(s, repl)
End Function

Public Function ReadTextFile(ByVal path As String) As String
    Dim f As Integer, ln As String, parts As New Collection, i As Long, out() As String
    f = FreeFile
    Open path For Input As #f
    Do While Not EOF(f)
        Line Input #f, ln
        parts.Add ln
    Loop
    Close #f
    If parts.Count = 0 Then Exit Function
    ReDim out(0 To parts.Count - 1)
    For i = 1 To parts.Count
        out(i - 1) = parts(i)
    Next
    ReadTextFile = Join(out, vbLf)
End Function

' pdftotext.exe (Xpdf command line tools) next to this workbook, in a bin64 / bin32 folder, or in a sub-folder of either
Public Function PdfToTextExe() As String
    Dim base As String, cand, sub0 As String, subs As New Collection, p
    base = ThisWorkbook.Path & "\"
    For Each cand In Array("pdftotext.exe", "bin64\pdftotext.exe", "bin32\pdftotext.exe")
        If Dir(base & cand) <> "" Then
            PdfToTextExe = base & cand
            Exit Function
        End If
    Next
    sub0 = Dir(base & "*", vbDirectory)
    Do While sub0 <> ""
        If sub0 <> "." And sub0 <> ".." Then
            If (GetAttr(base & sub0) And vbDirectory) = vbDirectory Then subs.Add sub0
        End If
        sub0 = Dir()
    Loop
    For Each p In subs
        For Each cand In Array("\pdftotext.exe", "\bin64\pdftotext.exe", "\bin32\pdftotext.exe")
            If Dir(base & p & cand) <> "" Then
                PdfToTextExe = base & p & cand
                Exit Function
            End If
        Next
    Next
    Err.Raise vbObjectError + 10, , "pdftotext.exe not found. Download the Xpdf command line tools for Windows (xpdfreader.com/download.html), " & _
              "unzip them, and put pdftotext.exe (from the bin64 folder) next to this workbook: " & ThisWorkbook.Path
End Function

Public Function PdfToText(ByVal pdf As String) As String
    Dim exe As String, outTxt As String, cmd As String, rc As Long, t As Double
    exe = PdfToTextExe()
    outTxt = Environ("TEMP") & "\poleqc_" & Format(Now, "yyyymmddhhnnss") & "_" & Int(Rnd() * 100000) & ".txt"
    cmd = """" & exe & """ -layout -enc Latin1 """ & pdf & """ """ & outTxt & """"
    On Error Resume Next
    rc = CreateObject("WScript.Shell").Run(cmd, 0, True)
    If Err.Number <> 0 Then
        ' Windows Script Host blocked: start it with Shell and wait for the file to stop growing
        Err.Clear
        On Error GoTo 0
        Shell cmd, vbHide
        t = Timer
        Do
            DoEvents
            If Dir(outTxt) <> "" Then
                Dim l1 As Long
                l1 = FileLen(outTxt)
                Application.Wait Now + TimeSerial(0, 0, 2)
                If FileLen(outTxt) = l1 And l1 > 0 Then Exit Do
            End If
            If Timer - t > 300 Then Exit Do
        Loop
    End If
    On Error GoTo 0
    If Dir(outTxt) = "" Then Err.Raise vbObjectError + 11, , "pdftotext could not read " & pdf & " (exit code " & rc & ")"
    PdfToText = ReadTextFile(outTxt)
    Kill outTxt
End Function
