Attribute VB_Name = "PoleQC"
' =====================================================================================
'  MG&E pole attachment QC - TDS Fitchburg (Vital Pole Data Sheet + O-Calc Pro reports)
'
'  Inputs : Vital Pole Data Sheet (.xlsx), O-Calc Analysis Report (.pdf),
'           O-Calc Summary Report (.pdf, optional)
'  Output : <Vital name>_QC_checked.xlsx next to the Vital, with the sheets
'           QC_Summary, Pivot_By_Error, Pivot_By_Pole, OCalc_Fix_List, Midspan_PWR_COMM,
'           the Vital sheet with a QC FINDINGS column, and QC_Findings.
'
'  PDFs are read with pdftotext.exe (Xpdf tools, free) placed next to this workbook.
'  Port of pole-qc/team_round.py (first-round mode). Keep the two in step.
' =====================================================================================
Option Explicit

' ---- MG&E limits (inches unless noted) ----
Private Const PWR_COMM_AT_POLE As Double = 40
Private Const COMM_COMM As Double = 12
Private Const MIDSPAN_PWR_COMM As Double = 30
Private Const COMM_MIDSPAN_MIN As Double = 114      ' 9' 6"
Private Const POLE_OVERLOAD_PCT As Double = 100
Private Const HOA_TOL As Double = 1
Private Const OWNER_NAME As String = "MG&E"
Private Const TAG_RX As String = "^\d{2}[A-Z]\d{1,2}-[A-Z]\d{1,2}$"

' ---- Vital column keys ----
Private Const K_ITEM = 1, K_POLE = 2, K_APP = 3, K_HEIGHT = 4, K_CLS = 5, K_LATLON = 6, K_ADDRESS = 7
Private Const K_ATYPE = 8, K_TDSH = 9, K_GRADE = 10, K_OVERLASH = 11, K_POWER = 12, K_ATT = 13, K_OTHER = 14
Private Const K_REPEAT = 15, K_OWNER = 16, K_MRFLAG = 17, K_PREFLAG = 18, K_OTHERFLAG = 19, K_NOTES = 20
Private Const K_REMARKS = 21, K_GIS = 22, NK = 22

Private ColL(1 To NK) As String          ' column letters in use
Private NewLayout As Boolean

' ---- Vital poles ----
Private NP As Long
Private PRow() As Long                   ' sheet row
Private PV() As Variant                  ' PV(i, key)
Private PKind() As String                ' attach | no_tds | decommissioned | incomplete
Private PTds() As Double                 ' -1 = none
Private PPla() As Variant                ' Empty or Array(existing, proposed, "PASS"/"FAIL")
Private PHasMr2() As Boolean
Private PAt0() As Long, PAt1() As Long   ' attachment index range (inclusive); At1 < At0 = none
Private PMr0() As Long, PMr1() As Long   ' make-ready range

' ---- Vital attachments ----
Private NA As Long
Private AtLabel() As String, AtKind() As String, AtInch() As Double, AtRaw() As String, AtPwr() As Boolean

' ---- make-ready (from notes) ----
Private NM As Long
Private MrLabel() As String, MrVerb() As String, MrN() As Double, MrTo() As Double, MrRaw() As String   ' MrN = -1: no amount
Private MrBoltH() As Double   ' height of the bolt a comm make-ready line moves when its label has several bolts (-1: not paired)

' ---- O-Calc (Analysis Report) ----
Private NO As Long
Private OPid() As String, OH() As Double, OCls() As String, OLat() As Double, OLon() As Double, OLoad() As Double
Private OGuyPct() As Double, OAncPct() As Double
Private OHasLL() As Boolean, OHasLoad() As Boolean, OHasH() As Boolean
Private NOA As Long
Private OAPole() As Long, OAOwner() As String, OACat() As String, OAType() As String, OASub() As String
Private OADesc() As String, OAH() As Double, OANew() As Boolean, OASize() As String, OALead() As Double, OAHasLead() As Boolean
Private NOWR As Long
Private OWPole() As Long, OWOwner() As String, OWRole() As String, OWCond() As String, OWH() As Double, OWT() As Double, OWHasT() As Boolean

' ---- O-Calc (Summary Report) ----
Private NS As Long
Private SPid() As String, SLat() As Double, SLon() As Double, SHasLL() As Boolean, SH() As Double, SCls() As String, SLoad() As Double, SHasLoad() As Boolean, SGuyMax() As Double, SInadequate() As Boolean

' ---- findings ----
Public QCStage As String               ' where the run is (shown if it stops)
Private NF As Long
Private FPole() As Long, FCat() As String, FText() As String
Private AppExtra As Collection
Private MidRows As Collection            ' each: Array(row, item, pole, pwr, comm, owner, gap, short, spantype, note, colour)

' ---- matching ----
Private OcPid() As Long                  ' O-Calc pole used by the checks for Vital pole i (0 = none)
Private LocPid() As Long                 ' O-Calc pole matched by tag / location (team_round "match")
Private NearPid() As Long, NearDist() As Double

' =====================================================================================
'  Small helpers
' =====================================================================================
Private Function S(ByVal v As Variant) As String
    ' str(x or "") - numbers as Python would print an int / float read by openpyxl
    If IsEmpty(v) Or IsNull(v) Then
        S = ""
    ElseIf IsError(v) Then
        S = ""
    ElseIf VarType(v) = vbDouble Or VarType(v) = vbSingle Or VarType(v) = vbCurrency Or VarType(v) = vbLong Or VarType(v) = vbInteger Then
        S = NumStr(CDbl(v))
    Else
        S = CStr(v)
    End If
End Function

Private Function PyS(ByVal v As Variant) As String
    ' like f"{v}" - None prints as "None"
    If IsEmpty(v) Or IsNull(v) Then PyS = "None" Else PyS = S(v)
End Function

Private Function IsBlank(ByVal v As Variant) As Boolean
    IsBlank = IsEmpty(v) Or IsNull(v)
    If Not IsBlank Then
        If VarType(v) = vbString Then IsBlank = (Len(v) = 0)
    End If
End Function

Private Function NumStr(ByVal x As Double) As String
    ' locale-independent number -> text ("45", "54.2")
    Dim t As String
    If x = Int(x) And Abs(x) < 1E+15 Then
        NumStr = CStr(CLng(x))
        If Abs(x) > 2000000000# Then NumStr = Format(x, "0")
    Else
        t = CStr(x)
        NumStr = Replace(t, ",", ".")
    End If
End Function

Private Function PyFloat(ByVal x As Double) As String
    ' str(float): 90.0 / 85.3
    If x = Int(x) Then PyFloat = NumStr(x) & ".0" Else PyFloat = NumStr(x)
End Function

Private Function F1(ByVal x As Double) As String
    ' f"{x:.1f}"
    F1 = Replace(Format(x, "0.0"), ",", ".")
End Function

Private Function F0(ByVal x As Double) As String
    F0 = CStr(CLng(x))
End Function

Private Function Thou(ByVal x As Double) As String
    ' f"{x:,.0f}"
    Dim t As String, out As String, i As Long, neg As Boolean
    neg = x < 0
    t = CStr(CLng(Abs(x)))
    For i = Len(t) To 1 Step -1
        out = Mid(t, i, 1) & out
        If (Len(t) - i + 1) Mod 3 = 0 And i > 1 Then out = "," & out
    Next
    If neg Then out = "-" & out
    Thou = out
End Function

Private Function PyStrip(ByVal t As String) As String
    Dim a As Long, b As Long, c As Long
    a = 1
    b = Len(t)
    Do While a <= b
        c = AscW(Mid(t, a, 1))
        If c = 32 Or c = 9 Or c = 10 Or c = 11 Or c = 12 Or c = 13 Or c = 160 Then a = a + 1 Else Exit Do
    Loop
    Do While b >= a
        c = AscW(Mid(t, b, 1))
        If c = 32 Or c = 9 Or c = 10 Or c = 11 Or c = 12 Or c = 13 Or c = 160 Then b = b - 1 Else Exit Do
    Loop
    If b < a Then PyStrip = "" Else PyStrip = Mid(t, a, b - a + 1)
End Function

Private Function LStripZero(ByVal t As String) As String
    ' str(x).strip().lstrip("0")
    t = PyStrip(t)
    Do While Left(t, 1) = "0"
        t = Mid(t, 2)
    Loop
    LStripZero = t
End Function

Private Function KItem(ByVal i As Long) As String
    KItem = LStripZero(S(PV(i, K_ITEM)))
End Function

Private Function PItem(ByVal i As Long) As String
    PItem = S(PV(i, K_ITEM))
End Function

Private Function PPole(ByVal i As Long) As String
    PPole = S(PV(i, K_POLE))
End Function

Private Function UNotes(ByVal i As Long) As String
    UNotes = UCase(S(PV(i, K_NOTES)))
End Function

Private Function Flag(ByVal i As Long, ByVal k As Long) As String
    Flag = UCase(PyStrip(S(PV(i, k))))
End Function

Private Function FirstWord(ByVal t As String) As String
    Dim p As Long
    p = InStr(t, " ")
    If p > 0 Then FirstWord = Left(t, p - 1) Else FirstWord = t
End Function

Private Function TitleCase(ByVal t As String) As String
    TitleCase = UCase(Left(t, 1)) & LCase(Mid(t, 2))
End Function

Private Function ParseFtIn(ByVal v As Variant) As Double
    ' "18' 4"" / "16'-0"" / "17'" -> inches; -1 when there is no feet mark
    Dim m
    m = RxFind(S(v), "(\d+)\s*'\s*-?\s*(\d+(?:\.\d+)?)?\s*""?")
    If IsEmpty(m) Then
        ParseFtIn = -1
    Else
        ParseFtIn = Val(m(1)) * 12
        If Len(m(2)) > 0 Then ParseFtIn = ParseFtIn + Val(m(2))
    End If
End Function

Private Function Fmt(ByVal inches As Double) As String
    Dim i As Long
    If inches < 0 And inches = -1 Then
        Fmt = "?"
        Exit Function
    End If
    i = CLng(inches)
    Fmt = (i \ 12) & "' " & (i Mod 12) & """"
End Function

Private Function ToNum(ByVal t As String, ByRef ok As Boolean) As Double
    ' float(t.replace(",", "")) - strict
    Dim u As String
    u = Replace(PyStrip(t), ",", "")
    ok = RxTest(u, "^[-+]?(\d+\.?\d*|\.\d+)([eE][-+]?\d+)?$")
    If ok Then ToNum = Val(u) Else ToNum = 0
End Function

Private Function SplitCols(ByVal ln As String) As Variant
    ' re.split(r"\s{2,}", line.strip())
    Dim t As String, out As New Collection, cur As String, i As Long, ch As String, sp As Long
    Dim arr() As String
    t = PyStrip(ln)
    For i = 1 To Len(t)
        ch = Mid(t, i, 1)
        If ch = " " Or ch = vbTab Then
            sp = sp + 1
        Else
            If sp >= 2 Then
                out.Add cur
                cur = ""
            ElseIf sp = 1 Then
                cur = cur & " "
            End If
            sp = 0
            cur = cur & ch
        End If
    Next
    out.Add cur
    ReDim arr(0 To out.Count - 1)
    For i = 1 To out.Count
        arr(i - 1) = out(i)
    Next
    SplitCols = arr
End Function

Private Function Dist(ByVal la1 As Double, ByVal lo1 As Double, ByVal la2 As Double, ByVal lo2 As Double) As Double
    Dim dx As Double, dy As Double
    dy = (la1 - la2) * 111000#
    dx = (lo1 - lo2) * 111000# * Cos(la1 * 3.14159265358979 / 180#)
    Dist = Sqr(dx * dx + dy * dy)
End Function

Private Function LatLon(ByVal v As Variant, ByRef la As Double, ByRef lo As Double) As Boolean
    Dim c As Collection
    Set c = RxAll(S(v), "-?\d+\.\d+")
    If c.Count >= 2 Then
        la = Val(c(1)(0))
        lo = Val(c(2)(0))
        LatLon = True
    End If
End Function

Private Sub AddF(ByVal i As Long, ByVal cat As String, ByVal txt As String)
    NF = NF + 1
    If NF > UBound(FCat) Then
        ReDim Preserve FPole(1 To NF * 2)
        ReDim Preserve FCat(1 To NF * 2)
        ReDim Preserve FText(1 To NF * 2)
    End If
    FPole(NF) = i
    FCat(NF) = cat
    FText(NF) = txt
End Sub

Private Function JoinFmt(ByRef a() As Double, ByVal n As Long) As String
    Dim i As Long, t As String
    For i = 1 To n
        If i > 1 Then t = t & ", "
        t = t & Fmt(a(i))
    Next
    JoinFmt = t
End Function

Private Sub SortD(ByRef a() As Double, ByVal n As Long)
    Dim i As Long, j As Long, x As Double
    For i = 2 To n
        x = a(i)
        j = i - 1
        Do While j >= 1
            If a(j) <= x Then Exit Do
            a(j + 1) = a(j)
            j = j - 1
        Loop
        a(j + 1) = x
    Next
End Sub

Private Sub SortS(ByRef a() As String, ByVal n As Long)
    Dim i As Long, j As Long, x As String
    For i = 2 To n
        x = a(i)
        j = i - 1
        Do While j >= 1
            If StrComp(a(j), x, vbBinaryCompare) <= 0 Then Exit Do
            a(j + 1) = a(j)
            j = j - 1
        Loop
        a(j + 1) = x
    Next
End Sub

' =====================================================================================
'  Vital sheet
' =====================================================================================
Private Sub SetLayout(ByVal isNew As Boolean)
    Dim a
    NewLayout = isNew
    If isNew Then
        a = Array("A", "B", "D", "E", "F", "G", "H", "I", "J", "L", "M", "O", "P", "Q", "W", "X", "Y", "Z", "AA", "AB", "AC", "AF")
    Else
        a = Array("A", "B", "C", "D", "E", "F", "G", "H", "I", "K", "L", "N", "O", "P", "V", "W", "X", "Y", "Z", "AA", "AB", "AE")
    End If
    Dim k As Long
    For k = 1 To NK
        ColL(k) = a(k - 1)
    Next
End Sub

Private Function ColNum(ByVal letters As String) As Long
    Dim i As Long, n As Long
    For i = 1 To Len(letters)
        n = n * 26 + (Asc(Mid(letters, i, 1)) - 64)
    Next
    ColNum = n
End Function

Private Function ColLetter(ByVal n As Long) As String
    Dim t As String
    Do While n > 0
        t = Chr(65 + ((n - 1) Mod 26)) & t
        n = (n - 1) \ 26
    Loop
    ColLetter = t
End Function

Private Function AttKind(ByVal label As String) As String
    If Right(label, 7) = "MIDSPAN" Then
        AttKind = "midspan"
    ElseIf Right(label, 8) = "DOWN GUY" Then
        AttKind = "guy"
    Else
        AttKind = "pole"
    End If
End Function

Private Sub AddAtt(ByVal label As String, ByVal inches As Double, ByVal raw As String, ByVal pwr As Boolean)
    NA = NA + 1
    If NA > UBound(AtLabel) Then
        ReDim Preserve AtLabel(1 To NA * 2)
        ReDim Preserve AtKind(1 To NA * 2)
        ReDim Preserve AtInch(1 To NA * 2)
        ReDim Preserve AtRaw(1 To NA * 2)
        ReDim Preserve AtPwr(1 To NA * 2)
    End If
    AtLabel(NA) = label
    AtKind(NA) = AttKind(label)
    AtInch(NA) = inches
    AtRaw(NA) = raw
    AtPwr(NA) = pwr
End Sub

Private Sub ParseLines(ByVal cell As Variant, ByVal pwr As Boolean)
    Dim lines, ln As String, m, label As String, h As Double, j As Long
    lines = Split(S(cell), vbLf)
    For j = LBound(lines) To UBound(lines)
        ln = RxReplace(lines(j), "MID\s+SPAN", "MIDSPAN", True)
        ln = PyStrip(ln)
        ' one bolt per height: "AT&T TELCO = 22' 4"", 19' 4""" / "SPECTRUM CATV = 19'4"" & 19'4"""
        m = RxFind(ln, "^\s*(?:LOWEST\s+)?([A-Z0-9&/ \.\-]+?)\s*=\s*(\d+\s*'[\s\-]*\d*\s*""?(?:\s*[,&]\s*\d+\s*'[\s\-]*\d*\s*""?)*)\s*[,&]?\s*$")
        If IsEmpty(m) Then
            If pwr Then
                m = RxFind(ln, "^\s*(?:LOWEST\s+)?PWR\s+(\d+\s*'[\s\-]*\d*\s*""?)\s*=\s*([A-Za-z /]+?)\s*$")
                If Not IsEmpty(m) Then
                    h = ParseFtIn(m(1))
                    If h > 0 Then AddAtt "PWR " & UCase(PyStrip(m(2))), h, ln, True
                End If
            End If
        Else
            label = RxReplace(PyStrip(m(1)), "\s+", " ")
            label = Replace(label, "ST LT", "STREET LIGHT")
            If pwr And Left(label, 3) <> "PWR" Then label = "PWR " & label
            Dim hh
            For Each hh In RxAll(m(2), "\d+\s*'[\s\-]*\d*\s*""?")
                AddAtt label, ParseFtIn(hh(0)), ln, pwr
            Next
        End If
    Next
End Sub

Private Sub AddMr(ByVal label As String, ByVal verb As String, ByVal n As Double, ByVal toH As Double, ByVal raw As String)
    NM = NM + 1
    If NM > UBound(MrLabel) Then
        ReDim Preserve MrLabel(1 To NM * 2)
        ReDim Preserve MrVerb(1 To NM * 2)
        ReDim Preserve MrN(1 To NM * 2)
        ReDim Preserve MrTo(1 To NM * 2)
        ReDim Preserve MrRaw(1 To NM * 2)
        ReDim Preserve MrBoltH(1 To NM * 2)
    End If
    MrBoltH(NM) = -1
    MrLabel(NM) = label
    MrVerb(NM) = verb
    MrN(NM) = n
    MrTo(NM) = toH
    MrRaw(NM) = raw
End Sub

Private Function WhoKeys(ByVal baseW As String) As Variant
    Select Case baseW
        Case "CATV": WhoKeys = Array("CATV", "SPECTRUM", "SPECTURM")
        Case "TELCO": WhoKeys = Array("TELCO", "AT&T", "ATT")
        Case "FIBER": WhoKeys = Array("FIBER")
        Case "EXTENET": WhoKeys = Array("EXTENT", "EXTENET")
        Case Else: WhoKeys = Array(baseW)
    End Select
End Function

Private Function LoadVital(ByVal ws As Object) As Long
    ' returns the header row
    Dim data, nr As Long, nc As Long, first As Long, r As Long, k As Long, i As Long
    Dim up As String, notes As String, m, c As Collection, j As Long, lines, body As String, inMr As Boolean
    data = ws.UsedRange.Value
    nr = UBound(data, 1)
    nc = UBound(data, 2)
    ' UsedRange may not start at A1
    Dim r0 As Long, c0 As Long
    r0 = ws.UsedRange.Row
    c0 = ws.UsedRange.Column
    For r = 1 To 11
        If LCase(Left(PyStrip(S(CellV(data, r, 2, r0, c0))), 6)) = "pole #" Then
            first = r
            Exit For
        End If
    Next
    If first = 0 Then Err.Raise vbObjectError + 1, , "Could not find the 'Pole #' header in column B (rows 1-11) of sheet " & ws.Name
    SetLayout LCase(Left(PyStrip(S(CellV(data, first, 4, r0, c0))), 8)) = "pole map"

    Dim last As Long
    last = r0 + nr - 1
    ReDim PRow(1 To last): ReDim PV(1 To last, 1 To NK): ReDim PKind(1 To last): ReDim PTds(1 To last)
    ReDim PPla(1 To last): ReDim PHasMr2(1 To last)
    ReDim PAt0(1 To last): ReDim PAt1(1 To last): ReDim PMr0(1 To last): ReDim PMr1(1 To last)
    ReDim AtLabel(1 To 64): ReDim AtKind(1 To 64): ReDim AtInch(1 To 64): ReDim AtRaw(1 To 64): ReDim AtPwr(1 To 64)
    ReDim MrLabel(1 To 64): ReDim MrVerb(1 To 64): ReDim MrN(1 To 64): ReDim MrTo(1 To 64): ReDim MrRaw(1 To 64): ReDim MrBoltH(1 To 64)
    NP = 0
    NA = 0
    NM = 0
    For r = first + 1 To last
        If Not (IsBlank(CellV(data, r, ColNum(ColL(K_ITEM)), r0, c0)) And IsBlank(CellV(data, r, ColNum(ColL(K_POLE)), r0, c0))) Then
            NP = NP + 1
            i = NP
            PRow(i) = r
            QCStage = "reading the Vital, sheet row " & r
            For k = 1 To NK
                PV(i, k) = CellV(data, r, ColNum(ColL(k)), r0, c0)
                If VarType(PV(i, k)) = vbString Then PV(i, k) = Replace(PV(i, k), vbCr, "")
            Next
            ' attachments
            PAt0(i) = NA + 1
            ParseLines PV(i, K_POWER), True
            ParseLines PV(i, K_ATT), False
            ParseLines PV(i, K_OTHER), False
            PAt1(i) = NA
            PTds(i) = ParseFtIn(PV(i, K_TDSH))
            If IsNumeric(PV(i, K_TDSH)) And VarType(PV(i, K_TDSH)) <> vbString Then PTds(i) = -1
            notes = S(PV(i, K_NOTES))
            up = UCase(notes)
            ' PLA
            m = RxFind(up, "PLA:\s*EXISTING\s*([\d.]+)%\s*/\s*PROPOSED\s*([\d.]+)%\s*-\s*(PASS|FAIL)")
            If Not IsEmpty(m) Then PPla(i) = Array(Val(m(1)), Val(m(2)), m(3))
            If InStr(up, "DECOMMISSIONED") > 0 Then
                PKind(i) = "decommissioned"
            ElseIf InStr(up, "NO TDS ATTACHMENT") > 0 Then
                PKind(i) = "no_tds"
            ElseIf IsBlank(PV(i, K_OWNER)) And IsBlank(PV(i, K_NOTES)) Then
                PKind(i) = "incomplete"
            Else
                PKind(i) = "attach"
            End If
            ' make-ready lines "MAKE READY: SPECTRUM CATV LOWER 16"" TO 19' 4"""
            PMr0(i) = NM + 1
            ' the list starts at its header ("MAKE READY:" / "MAKE READY :") and runs on over the
            ' next lines (one attacher per line) until another section starts
            lines = Split(notes, vbLf)
            inMr = False
            For j = LBound(lines) To UBound(lines)
                body = UCase(PyStrip(lines(j)))
                If RxTest(body, "^MAKE\s*READY\s*:") Then
                    inMr = True
                ElseIf Left(body, 3) = "TDS" Or Left(body, 3) = "PLA" Or RxTest(body, "^[A-Z][A-Z &/]*:") Then
                    inMr = False
                End If
                If inMr Then
                    Set c = RxAll(RxReplace(body, "^MAKE\s*READY\s*:", ""), "([A-Z0-9&/ \-]+?)\s+(LOWER|RAISE|EXTEND)\s+(\d+)""\s+TO\s+(\d+\s*'[\s\-]*\d*\s*""?)")
                    Dim mm
                    For Each mm In c
                        AddMr PyStrip(mm(1)), mm(2), Val(mm(3)), ParseFtIn(mm(4)), PyStrip(mm(0))
                    Next
                End If
            Next
            ' "LOWER CATV TO 21' 8"" (no amount) when there is no MAKE READY: list
            If Not RxTest(up, "MAKE\s*READY\s*:") Then
                Set c = RxAll(up, "(LOWER|RAISE)\s+([A-Z&]+(?:\s\d)?)\s+TO\s+(\d+\s*'[\s\-]*\d*\s*""?)")
                If c.Count > 0 Then PHasMr2(i) = True
                ResolveMr2 i, c
            End If
            PMr1(i) = NM
            ResolveMrOwner i
        End If
    Next
    LoadVital = first
End Function

Private Function CellV(data, ByVal r As Long, ByVal c As Long, ByVal r0 As Long, ByVal c0 As Long) As Variant
    Dim rr As Long, cc As Long
    rr = r - r0 + 1
    cc = c - c0 + 1
    If rr < 1 Or cc < 1 Or rr > UBound(data, 1) Or cc > UBound(data, 2) Then
        CellV = Empty
    Else
        CellV = data(rr, cc)
    End If
End Function

Private Sub ResolveMr2(ByVal i As Long, ByVal c As Collection)
    ' map "LOWER CATV TO 21' 8""" onto the existing attachment it moves
    Dim used As Object, mm, who As String, baseW As String, idx As String, keys, toH As Double, verb As String
    Dim cand() As Long, nc As Long, a As Long, q As Long, kk As Long, hit As Boolean, pick As Long, t As Long
    Set used = NewDict()
    For Each mm In c
        verb = mm(1)
        who = PyStrip(mm(2))
        toH = ParseFtIn(mm(3))
        If InStr(who, " ") > 0 Then
            baseW = Left(who, InStr(who, " ") - 1)
            idx = Mid(who, InStr(who, " ") + 1)
        Else
            baseW = who
            idx = ""
        End If
        keys = WhoKeys(baseW)
        nc = 0
        ReDim cand(1 To PAt1(i) - PAt0(i) + 2)
        For a = PAt0(i) To PAt1(i)
            If Not AtPwr(a) And AtKind(a) = "pole" And Not used.Exists(CStr(a)) Then
                hit = False
                For kk = LBound(keys) To UBound(keys)
                    If InStr(AtLabel(a), keys(kk)) > 0 Then hit = True
                Next
                If hit Then
                    ' insert sorted by height, highest first (stable)
                    nc = nc + 1
                    q = nc
                    Do While q > 1
                        If AtInch(cand(q - 1)) >= AtInch(a) Then Exit Do
                        cand(q) = cand(q - 1)
                        q = q - 1
                    Loop
                    cand(q) = a
                End If
            End If
        Next
        If RxTest(idx, "^\d+$") Then
            If nc >= CLng(idx) And CLng(idx) >= 1 Then
                cand(1) = cand(CLng(idx))
                nc = 1
            End If
        End If
        pick = 0
        For t = 1 To nc
            If (verb = "LOWER" And AtInch(cand(t)) > toH) Or (verb <> "LOWER" And AtInch(cand(t)) < toH) Then
                pick = cand(t)
                Exit For
            End If
        Next
        If pick = 0 And nc > 0 Then pick = cand(1)
        If pick = 0 Then
            AddMr who, verb, -1, toH, PyStrip(mm(0))
        Else
            used.Add CStr(pick), 1
            AddMr AtLabel(pick), verb, -1, toH, PyStrip(mm(0))
        End If
    Next
End Sub

Private Function CommOwner(ByVal label As String) As String
    ' attacher company of a comm label ("ATT TELCO" -> AT&T, "FIBER COMPANY FIBER OPTIC" -> FIBER)
    Dim w As String, t As String
    t = PyStrip(UCase(label))
    If t = "" Then
        CommOwner = ""
        Exit Function
    End If
    w = Split(RxReplace(t, "\s+", " "), " ")(0)
    If Left(RxReplace(t, "\s+", " ") & " ", 13) = "CATV COMPANY " Then
        CommOwner = "CATV"
    ElseIf Left(w, 9) = "TELEPHONE" Or Left(w, 8) = "TELEPONE" Then
        CommOwner = "TELEPHONE"
    ElseIf Left(w, 4) = "AT&T" Or Left(w, 3) = "ATT" Or Left(w, 5) = "TELCO" Then
        CommOwner = "AT&T"
    ElseIf Left(w, 8) = "SPECTRUM" Or Left(w, 8) = "SPECTURM" Or Left(w, 4) = "CATV" Then
        CommOwner = "SPECTRUM"
    ElseIf Left(w, 6) = "EXTENT" Or Left(w, 7) = "EXTENET" Then
        CommOwner = "EXTENET"
    ElseIf Left(w, 5) = "FIBER" Then
        CommOwner = "FIBER"
    Else
        CommOwner = w
    End If
End Function

Private Function LabelKnown(ByVal i As Long, ByVal label As String) As Boolean
    Dim a As Long
    For a = PAt0(i) To PAt1(i)
        If AtLabel(a) = label Then
            LabelKnown = True
            Exit Function
        End If
    Next
End Function

Private Sub ResolveMrOwner(ByVal i As Long)
    ' AB make-ready lines that name a comm attacher differently from P/Q ("ATT TELCO" vs "AT&T TELCO")
    ' are mapped onto that attacher's existing attachment, so AB gives its final height
    Dim m As Long, a As Long, taken As Object, pick As Long, d As Double, bestD As Double, nn As Double
    Set taken = NewDict()
    For m = PMr0(i) To PMr1(i)
        If LabelKnown(i, MrLabel(m)) Then DSet taken, MrLabel(m), 1
    Next
    For m = PMr0(i) To PMr1(i)
        If Not LabelKnown(i, MrLabel(m)) And Left(MrLabel(m), 3) <> "PWR" Then
            nn = MrN(m)
            If nn < 0 Then nn = 0
            pick = 0
            ' a second line for the same attacher ("AT&T TELECO" twice for two AT&T bolts) may reuse its label
            Dim nOwn As Long, lab1 As String, oneLab As Boolean, anyFree As Boolean
            nOwn = 0
            lab1 = ""
            oneLab = True
            anyFree = False
            For a = PAt0(i) To PAt1(i)
                If Not AtPwr(a) And AtKind(a) = "pole" Then
                    If CommOwner(AtLabel(a)) = CommOwner(MrLabel(m)) Then
                        nOwn = nOwn + 1
                        If lab1 = "" Then lab1 = AtLabel(a)
                        If AtLabel(a) <> lab1 Then oneLab = False
                        If Not taken.Exists(AtLabel(a)) Then anyFree = True
                    End If
                End If
            Next
            Dim reuse As Boolean
            reuse = (Not anyFree) And oneLab And nOwn >= 2
            For a = PAt0(i) To PAt1(i)
                If Not AtPwr(a) And AtKind(a) = "pole" Then
                    If CommOwner(AtLabel(a)) = CommOwner(MrLabel(m)) And (reuse Or Not taken.Exists(AtLabel(a))) Then
                        If MrVerb(m) = "LOWER" Then d = Abs(AtInch(a) - nn - MrTo(m)) Else d = Abs(AtInch(a) + nn - MrTo(m))
                        If pick = 0 Then
                            pick = a
                            bestD = d
                        ElseIf d < bestD Then
                            pick = a
                            bestD = d
                        End If
                    End If
                End If
            Next
            If pick > 0 Then
                DSet taken, AtLabel(pick), 1
                MrLabel(m) = AtLabel(pick)
            End If
        End If
    Next
    AssignMr i
End Sub

Private Function MrDist(ByVal a As Long, ByVal m As Long) As Double
    Dim nn As Double
    nn = MrN(m)
    If nn < 0 Then nn = 0
    If MrVerb(m) = "LOWER" Then MrDist = Abs(AtInch(a) - nn - MrTo(m)) Else MrDist = Abs(AtInch(a) + nn - MrTo(m))
End Function

Private Sub AssignMr(ByVal i As Long)
    ' pair each comm make-ready line with the bolt it moves when one label has several bolts:
    ' closest bolt by existing height -/+ the amount; equal heights on one label are one bolt (two cables)
    Dim m As Long, m2 As Long, a As Long, nAt As Long, pick As Long, d As Double, bestD As Double
    Dim usedA As Object, order() As Long, no As Long, q As Long, done As Object
    Set done = NewDict()
    For m = PMr0(i) To PMr1(i)
        If Left(MrLabel(m), 3) <> "PWR" And Not done.Exists(MrLabel(m)) Then
            DSet done, MrLabel(m), 1
            nAt = 0
            For a = PAt0(i) To PAt1(i)
                If Not AtPwr(a) And AtKind(a) = "pole" And AtLabel(a) = MrLabel(m) Then nAt = nAt + 1
            Next
            If nAt >= 2 Then
                ' this label's lines, highest target first (stable)
                ReDim order(1 To PMr1(i) - PMr0(i) + 1)
                no = 0
                For m2 = PMr0(i) To PMr1(i)
                    If MrLabel(m2) = MrLabel(m) Then
                        no = no + 1
                        q = no
                        Do While q > 1
                            If MrTo(order(q - 1)) >= MrTo(m2) Then Exit Do
                            order(q) = order(q - 1)
                            q = q - 1
                        Loop
                        order(q) = m2
                    End If
                Next
                Set usedA = NewDict()
                For q = 1 To no
                    pick = 0
                    For a = PAt0(i) To PAt1(i)
                        If Not AtPwr(a) And AtKind(a) = "pole" And AtLabel(a) = MrLabel(m) Then
                            If Not usedA.Exists(CStr(a)) Then
                                d = MrDist(a, order(q))
                                If pick = 0 Then
                                    pick = a
                                    bestD = d
                                ElseIf d < bestD Then
                                    pick = a
                                    bestD = d
                                End If
                            End If
                        End If
                    Next
                    If pick = 0 Then Exit For
                    MrBoltH(order(q)) = AtInch(pick)
                    For a = PAt0(i) To PAt1(i)
                        If Not AtPwr(a) And AtKind(a) = "pole" And AtLabel(a) = MrLabel(m) Then
                            If AtInch(a) = AtInch(pick) Then DSet usedA, CStr(a), 1
                        End If
                    Next
                Next
            End If
        End If
    Next
End Sub

Private Function FinalH(ByVal i As Long, ByVal a As Long) As Double
    ' height after make-ready: lowest target for power, first target for comm
    Dim m As Long, found As Boolean, h As Double, paired As Boolean
    ' a comm line paired with one bolt of a multi-bolt label moves only that bolt
    For m = PMr0(i) To PMr1(i)
        If MrBoltH(m) >= 0 And MrLabel(m) = AtLabel(a) Then
            paired = True
            If MrBoltH(m) = AtInch(a) Then
                FinalH = MrTo(m)
                Exit Function
            End If
        End If
    Next
    If paired Then
        FinalH = AtInch(a)
        Exit Function
    End If
    For m = PMr0(i) To PMr1(i)
        If MrLabel(m) = AtLabel(a) Then
            If Not found Then
                h = MrTo(m)
                found = True
            ElseIf AtPwr(a) And MrTo(m) < h Then
                h = MrTo(m)
            End If
        End If
    Next
    If found Then FinalH = h Else FinalH = AtInch(a)
End Function

Private Function HasMr(ByVal i As Long) As Boolean
    HasMr = PMr1(i) >= PMr0(i)
End Function

Private Function TopComm(ByVal i As Long, ByVal kind As String) As Long
    ' max(comm(kind), key=inches) - first of equal maxima
    Dim a As Long, best As Long
    For a = PAt0(i) To PAt1(i)
        If Not AtPwr(a) And AtKind(a) = kind Then
            If best = 0 Then
                best = a
            ElseIf AtInch(a) > AtInch(best) Then
                best = a
            End If
        End If
    Next
    TopComm = best
End Function

Private Function FirstPwrMid(ByVal i As Long) As Long
    Dim a As Long
    For a = PAt0(i) To PAt1(i)
        If AtPwr(a) And AtKind(a) = "midspan" Then
            FirstPwrMid = a
            Exit Function
        End If
    Next
End Function

Private Function PreExisting(ByVal i As Long) As Collection
    ' violations of the EXISTING plant, each item Array(name, value, isInt)
    Dim out As New Collection, top As Long, a As Long, gap As Double, srt() As Long, n As Long, q As Long, b As Long
    top = TopComm(i, "pole")
    If top > 0 Then
        For a = PAt0(i) To PAt1(i)
            If AtPwr(a) And AtKind(a) <> "midspan" Then
                gap = AtInch(a) - AtInch(top)
                If gap < PWR_COMM_AT_POLE Then out.Add Array(AtLabel(a) & "-COMM", CLng(gap), True)
            End If
        Next
    End If
    ReDim srt(1 To PAt1(i) - PAt0(i) + 2)
    For a = PAt0(i) To PAt1(i)
        If Not AtPwr(a) And AtKind(a) = "pole" Then
            n = n + 1
            q = n
            Do While q > 1
                If AtInch(srt(q - 1)) >= AtInch(a) Then Exit Do
                srt(q) = srt(q - 1)
                q = q - 1
            Loop
            srt(q) = a
        End If
    Next
    For q = 1 To n - 1
        a = srt(q)
        b = srt(q + 1)
        If FirstWord(AtLabel(a)) <> FirstWord(AtLabel(b)) Then
            If AtInch(a) - AtInch(b) < COMM_COMM Then out.Add Array(FirstWord(AtLabel(a)) & "/" & FirstWord(AtLabel(b)), CLng(AtInch(a) - AtInch(b)), True)
        End If
    Next
    Dim mp As Long, mt As Long
    mp = FirstPwrMid(i)
    mt = TopComm(i, "midspan")
    If mp > 0 And mt > 0 Then
        gap = AtInch(mp) - AtInch(mt)
        If gap < MIDSPAN_PWR_COMM Then
            If gap >= 0 Then
                out.Add Array("PWR-COMM MIDSPAN", CLng(gap), True)
            Else
                out.Add Array("PWR-COMM MIDSPAN", "comm " & Fmt(AtInch(mt)) & " above power " & Fmt(AtInch(mp)), False)
            End If
        End If
    End If
    For a = PAt0(i) To PAt1(i)
        If Not AtPwr(a) And AtKind(a) = "midspan" Then
            If AtInch(a) < COMM_MIDSPAN_MIN Then out.Add Array(Replace(AtLabel(a), " MIDSPAN", "") & " MIDSPAN", Fmt(AtInch(a)), False)
        End If
    Next
    If Not IsEmpty(PPla(i)) Then
        If PPla(i)(0) > POLE_OVERLOAD_PCT Then out.Add Array("EXISTING PLA", PyFloat(PPla(i)(0)) & "%", False)
    End If
    Set PreExisting = out
End Function

' =====================================================================================
'  Vital-only checks (pole_qc/vital.py, in the QC team's scope)
' =====================================================================================
Private Function InList(ByVal x As Double, ByVal lst As Variant) As Boolean
    Dim j As Long
    For j = LBound(lst) To UBound(lst)
        If x = lst(j) Then
            InList = True
            Exit Function
        End If
    Next
End Function

Private Sub VitalChecks(ByVal numericHeights As Boolean)
    Dim i As Long, tag As String, up As String, gis As String, ph As Double, noTds As Boolean, m, a As Long
    Dim k, cls As String, label As String, verb As String, ex As Long, nEx As Long, nSame As Long, q As Long
    Dim calc As Double, fh As Double, d As Double, gap As Double, rel As String, c As Collection, desc As String, seen As Object
    Dim heights, classes
    heights = Array(25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90)
    classes = Array(1, 2, 3, 4, 5, 6, 7, 10)
    For i = 1 To NP
        QCStage = "Vital checks, sheet row " & PRow(i)
        If PKind(i) = "incomplete" Then
            AddF i, "DATA", "Row incomplete - only columns A-G filled (no owner, existing attachments, flags or notes); complete the row or remove it from the application"
            GoTo nextPole
        End If
        noTds = (PKind(i) = "decommissioned" Or PKind(i) = "no_tds")
        If PKind(i) = "no_tds" Then AddF i, "NO TDS ATTACHMENT", "Row says no TDS attachment on this pole - confirm why it is in the application (span/midspan pole only?) and that no make-ready is needed"
        ' ---- DATA ----
        tag = PyStrip(PPole(i))
        If Right(UCase(tag), 4) = "-OLD" And PKind(i) <> "decommissioned" Then
            AddF i, "DATA", "Pole # '" & tag & "' is marked OLD but the row is an active TDS attachment - use the new pole's tag"
        ElseIf UCase(tag) = "NA" Or UCase(tag) = "NT" Or tag = "" Or UCase(tag) = "NONE" Then
            AddF i, "DATA", "Pole # '" & PPole(i) & "' - no MG&E tag; confirm pole owner and tag (field photo)"
        ElseIf Not RxTest(Replace(tag, "-OLD", ""), TAG_RX) Then
            AddF i, "DATA", "Pole # '" & tag & "' format looks wrong (check tag)"
        End If
        If PyStrip(S(PV(i, K_OWNER))) <> OWNER_NAME Then AddF i, "DATA", "Pole owner '" & PyS(PV(i, K_OWNER)) & "' should read " & OWNER_NAME
        If Not IsBlank(PV(i, K_REPEAT)) Then
            If PyStrip(S(PV(i, K_REPEAT))) <> PyStrip(PItem(i)) Then AddF i, "DATA", "Repeat item # '" & S(PV(i, K_REPEAT)) & "' does not match item # '" & PItem(i) & "'"
        End If
        ' duplicate item # / pole # (SCIDs repeat in this project) and application # per row are not reported
        If Not IsBlank(PV(i, K_GIS)) Then gis = " (col " & ColL(K_GIS) & ": " & S(PV(i, K_GIS)) & ")" Else gis = ""
        ph = ParseFtIn(PV(i, K_HEIGHT))
        If Not IsBlank(PV(i, K_HEIGHT)) And VarType(PV(i, K_HEIGHT)) <> vbString Then
            ph = CDbl(PV(i, K_HEIGHT)) * 12
            If Not numericHeights Then AddF i, "DATA", "Pole height typed as a number (" & S(PV(i, K_HEIGHT)) & ") - write it as " & S(PV(i, K_HEIGHT)) & "' like the other rows"
        End If
        If IsBlank(PV(i, K_HEIGHT)) Then
            AddF i, "DATA", "Pole height blank" & gis & " - field-measure"
        ElseIf ph < 0 Then
            AddF i, "DATA", "Pole height '" & S(PV(i, K_HEIGHT)) & "' is not a standard height (value belongs in column " & ColL(K_HEIGHT) & ")"
        ElseIf Not InList(ph / 12, heights) Then
            AddF i, "DATA", "Pole height '" & S(PV(i, K_HEIGHT)) & "' is not a standard height (value belongs in column " & ColL(K_HEIGHT) & ")"
        End If
        If IsBlank(PV(i, K_CLS)) Then
            AddF i, "DATA", "Pole class blank" & gis & " - get class from field/MG&E before O-Calc can be checked"
        Else
            cls = PyStrip(S(PV(i, K_CLS)))
            If Not RxTest(cls, "^[+-]?\d+$") Then
                AddF i, "DATA", "Pole class '" & S(PV(i, K_CLS)) & "' is not a valid class"
            ElseIf Not InList(Val(cls), classes) Then
                AddF i, "DATA", "Pole class '" & S(PV(i, K_CLS)) & "' is not a valid class"
            End If
        End If
        If PTds(i) < 0 And Not noTds Then AddF i, "DATA", "TDS proposed attachment height (col " & ColL(K_TDSH) & ") '" & PyS(PV(i, K_TDSH)) & "' missing or unreadable"
        If Not RxTest(PyStrip(S(PV(i, K_LATLON))), "^-?\d+\.\d+[,\s]+-?\d+\.\d+$") Then AddF i, "DATA", "Lat/Long '" & PyS(PV(i, K_LATLON)) & "' unreadable"
        If Not noTds Then
            For Each k In Array(K_ATYPE, K_OVERLASH)   ' Max Grade (L) may be blank - team, App 07
                If IsBlank(PV(i, k)) Then AddF i, "DATA", "Required field " & ColL(k) & " is blank"
            Next
        End If
        up = UNotes(i)
        If Not IsEmpty(PPla(i)) Then
            If PPla(i)(1) > POLE_OVERLOAD_PCT Then
                AddF i, "POLE OVERLOADED (>100%)", "PLA existing " & PyFloat(PPla(i)(0)) & "% / proposed " & PyFloat(PPla(i)(1)) & "% - FAIL"
                If Flag(i, K_MRFLAG) = "N" Then AddF i, "FLAG X/Z vs MAKE READY", "Pole fails at " & PyFloat(PPla(i)(1)) & "% but column X (MG&E make-ready) = N"
            End If
        End If
        If PKind(i) = "decommissioned" Then
            If Flag(i, K_MRFLAG) <> "Y" Or Flag(i, K_OTHERFLAG) <> "Y" Then AddF i, "FLAG X/Z vs MAKE READY", "Decommissioned pole / transfer: columns X and Z should both be Y"
            GoTo nextPole
        End If
        ' ---- TDS height in the notes vs the TDS column ----
        m = RxFind(up, "ATTACH AT (\d+\s*'[\s\-]*\d*\s*""?)")
        If Not IsEmpty(m) And PTds(i) >= 0 Then
            If Abs(ParseFtIn(m(1)) - PTds(i)) > 0.5 Then AddF i, "TDS HEIGHT NOTE vs COLUMN I", "Note says TDS attaches at " & Fmt(ParseFtIn(m(1))) & " but column " & ColL(K_TDSH) & " is " & Fmt(PTds(i))
        End If
        ' ---- make-ready arithmetic / membership ----
        For q = PMr0(i) To PMr1(i)
            label = MrLabel(q)
            verb = MrVerb(q)
            nEx = 0
            For a = PAt0(i) To PAt1(i)
                If AtLabel(a) = label Then
                    nEx = nEx + 1
                    ex = a
                End If
            Next
            If nEx = 0 Then
                If Left(label, 3) <> "PWR" Then AddF i, "MR ITEM NOT IN EXISTING", MrRaw(q) & " - " & FirstWord(label) & " not shown in existing attachments (cols " & ColL(K_ATT) & "/" & ColL(K_OTHER) & ")"
            Else
                nSame = 0
                For a = PMr0(i) To PMr1(i)
                    If MrLabel(a) = label Then nSame = nSame + 1
                Next
                If MrN(q) < 0 Then
                    If nEx = 1 And ((verb = "LOWER" And MrTo(q) >= AtInch(ex)) Or (verb = "RAISE" And MrTo(q) <= AtInch(ex))) Then
                        AddF i, "MR MATH ERROR", MrRaw(q) & ": existing " & label & " is " & Fmt(AtInch(ex)) & " - target is not a " & LCase(verb)
                    End If
                ElseIf nEx = 1 And nSame = 1 And (verb = "LOWER" Or verb = "RAISE") Then
                    If verb = "LOWER" Then calc = AtInch(ex) - MrN(q) Else calc = AtInch(ex) + MrN(q)
                    If Abs(calc - MrTo(q)) > 0.5 Then
                        AddF i, "MR MATH ERROR", MrRaw(q) & ": existing " & Fmt(AtInch(ex)) & " " & IIf(verb = "LOWER", "-", "+") & " " & NumStr(MrN(q)) & """ = " & Fmt(calc) & ", not " & Fmt(MrTo(q))
                    End If
                End If
            End If
        Next
        If RxTest(up, "RESAG|RE-SAG|RETENSION|PULL SLACK|SAG ") Then AddF i, "SINGLE-SPAN RESAG (MG&E A5)", "Make-ready resags/retensions a single span - MG&E Analysis 5: changing tension or pulling slack in one span is not allowable"
        ' ---- clearances at the pole: TDS vs final heights ----
        If PTds(i) >= 0 Then
            For a = PAt0(i) To PAt1(i)
                If Not AtPwr(a) And AtKind(a) = "pole" Then
                    fh = FinalH(i, a)
                    d = Abs(PTds(i) - fh)
                    If d < COMM_COMM Then
                        label = FirstWord(AtLabel(a))
                        If label = "FIBER" Then label = "FIBER COMPANY"
                        AddF i, "COMM-COMM < 12""", "TDS " & Fmt(PTds(i)) & " only " & CLng(d) & """ from " & label & " " & Fmt(fh) & " (min 12"" comm-to-comm)"
                    End If
                End If
            Next
            For a = PAt0(i) To PAt1(i)
                If AtPwr(a) And AtKind(a) <> "midspan" Then
                    fh = FinalH(i, a)
                    gap = fh - PTds(i)
                    If gap <= 0 And Replace(AtLabel(a), "PWR ", "") <> "RISER" Then
                        AddF i, "PWR-COMM < 40"" (MG&E 4c)", "TDS " & Fmt(PTds(i)) & " is ABOVE/level with " & AtLabel(a) & " " & Fmt(fh) & " - comm must be below power with 40"" (MG&E 4c)"
                    ElseIf gap < PWR_COMM_AT_POLE And gap > -PWR_COMM_AT_POLE Then
                        If gap > 0 Then rel = "below" Else rel = "above top of"
                        AddF i, "PWR-COMM < 40"" (MG&E 4c)", "TDS " & Fmt(PTds(i)) & " only " & Abs(CLng(gap)) & """ " & rel & " " & AtLabel(a) & " " & Fmt(fh) & " (MG&E min 40"")"
                    End If
                End If
            Next
        End If
        ' ---- existing comm midspans ----
        For a = PAt0(i) To PAt1(i)
            If Not AtPwr(a) And AtKind(a) = "midspan" Then
                If AtInch(a) < COMM_MIDSPAN_MIN Then AddF i, "COMM MIDSPAN < 9'6"" (NESC 232 / MG&E 4a)", "Existing " & Replace(AtLabel(a), " MIDSPAN", "") & " midspan " & Fmt(AtInch(a)) & " < 9' 6"" (NESC 232 minimum even over pedestrian-only areas, pre-existing)"
            End If
        Next
        ' ---- Y / X / Z flags ----
        Set c = PreExisting(i)
        If c.Count > 0 And Flag(i, K_PREFLAG) = "N" Then
            Set seen = NewDict()
            desc = ""
            Dim v, one As String
            For Each v In c
                If v(2) Then one = v(0) & " " & v(1) & """" Else one = v(0) & " " & v(1)
                If Not seen.Exists(one) Then
                    seen.Add one, 1
                    If desc <> "" Then desc = desc & "; "
                    desc = desc & one
                End If
            Next
            AddF i, "Y FLAG", "Pre-existing violation(s) (" & desc & ") but Y = N"
        End If
        Dim pwrMr As Boolean, othMr As Boolean
        pwrMr = False
        othMr = False
        For q = PMr0(i) To PMr1(i)
            If Left(MrLabel(q), 3) = "PWR" Then pwrMr = True Else othMr = True
        Next
        If pwrMr And Flag(i, K_MRFLAG) = "N" Then AddF i, "FLAG X/Z vs MAKE READY", "MG&E make-ready listed in notes but column X = N"
        If othMr And Flag(i, K_OTHERFLAG) = "N" Then AddF i, "FLAG X/Z vs MAKE READY", "Other-attacher make-ready listed in notes but column Z = N"
nextPole:
    Next
End Sub

' =====================================================================================
'  O-Calc Analysis Report (text from pdftotext -layout)
' =====================================================================================
Private Function FindO(ByVal pid As String) As Long
    Dim j As Long
    For j = 1 To NO
        If OPid(j) = pid Then
            FindO = j
            Exit Function
        End If
    Next
End Function

Private Sub AddOA(ByVal o As Long, ByVal owner As String, ByVal typ As String, ByVal h As Double, ByVal desc As String)
    NOA = NOA + 1
    If NOA > UBound(OAPole) Then
        ReDim Preserve OAPole(1 To NOA * 2): ReDim Preserve OAOwner(1 To NOA * 2): ReDim Preserve OACat(1 To NOA * 2)
        ReDim Preserve OAType(1 To NOA * 2): ReDim Preserve OASub(1 To NOA * 2): ReDim Preserve OADesc(1 To NOA * 2)
        ReDim Preserve OAH(1 To NOA * 2): ReDim Preserve OANew(1 To NOA * 2): ReDim Preserve OASize(1 To NOA * 2)
        ReDim Preserve OALead(1 To NOA * 2): ReDim Preserve OAHasLead(1 To NOA * 2)
    End If
    OAPole(NOA) = o
    OAOwner(NOA) = owner
    If UCase(owner) = "TDS" Then
        OACat(NOA) = "tds"
    ElseIf UCase(owner) = "MG&E" Then
        OACat(NOA) = "power"
    Else
        OACat(NOA) = "comm"
    End If
    OAType(NOA) = typ
    OAH(NOA) = Round(h * 12, 1)
    OADesc(NOA) = desc
    OANew(NOA) = (OACat(NOA) = "tds")
    OASub(NOA) = ""
    OASize(NOA) = ""
    OAHasLead(NOA) = False
End Sub

Private Sub AddOW(ByVal o As Long, ByVal owner As String, ByVal role As String, ByVal cond As String, ByVal h As Double, ByVal hasT As Boolean, ByVal t As Double)
    NOWR = NOWR + 1
    If NOWR > UBound(OWPole) Then
        ReDim Preserve OWPole(1 To NOWR * 2): ReDim Preserve OWOwner(1 To NOWR * 2): ReDim Preserve OWRole(1 To NOWR * 2)
        ReDim Preserve OWCond(1 To NOWR * 2): ReDim Preserve OWH(1 To NOWR * 2): ReDim Preserve OWT(1 To NOWR * 2): ReDim Preserve OWHasT(1 To NOWR * 2)
    End If
    OWPole(NOWR) = o
    OWOwner(NOWR) = owner
    OWRole(NOWR) = role
    OWCond(NOWR) = cond
    OWH(NOWR) = Round(h * 12, 1)
    OWHasT(NOWR) = hasT
    OWT(NOWR) = t
End Sub

Private Sub ParseAnalysis(ByVal txt As String)
    Dim lines, j As Long, ln As String, st As String, f, nf As Long, m, o As Long, sec As String, capNext As Boolean
    Dim ok As Boolean, h As Double, t As Double, hasT As Boolean, role As String, ok2 As Boolean, lead As Double
    Dim gotLat() As Boolean, inGscs As Boolean, gdesc As String, gmx As Double, gok As Boolean
    ReDim OGuyPct(1 To 512): ReDim OAncPct(1 To 512)
    ReDim OPid(1 To 512): ReDim OH(1 To 512): ReDim OCls(1 To 512): ReDim OLat(1 To 512): ReDim OLon(1 To 512)
    ReDim OLoad(1 To 512): ReDim OHasLL(1 To 512): ReDim OHasLoad(1 To 512): ReDim OHasH(1 To 512): ReDim gotLat(1 To 512)
    ReDim OAPole(1 To 256): ReDim OAOwner(1 To 256): ReDim OACat(1 To 256): ReDim OAType(1 To 256): ReDim OASub(1 To 256)
    ReDim OADesc(1 To 256): ReDim OAH(1 To 256): ReDim OANew(1 To 256): ReDim OASize(1 To 256): ReDim OALead(1 To 256): ReDim OAHasLead(1 To 256)
    ReDim OWPole(1 To 256): ReDim OWOwner(1 To 256): ReDim OWRole(1 To 256): ReDim OWCond(1 To 256): ReDim OWH(1 To 256): ReDim OWT(1 To 256): ReDim OWHasT(1 To 256)
    NO = 0
    NOA = 0
    NOWR = 0
    lines = Split(Replace(txt, vbCr, ""), vbLf)
    For j = LBound(lines) To UBound(lines)
        ln = lines(j)
        m = RxFind(ln, "^\s*Pole ID:\s*(\S+?)\.pplx")
        If Not IsEmpty(m) Then
            Dim prevO As Long
            prevO = o
            o = FindO(m(1))
            If o = 0 Then
                NO = NO + 1
                If NO > UBound(OPid) Then
                    ReDim Preserve OPid(1 To NO * 2): ReDim Preserve OH(1 To NO * 2): ReDim Preserve OCls(1 To NO * 2)
                    ReDim Preserve OLat(1 To NO * 2): ReDim Preserve OLon(1 To NO * 2): ReDim Preserve OLoad(1 To NO * 2)
                    ReDim Preserve OHasLL(1 To NO * 2): ReDim Preserve OHasLoad(1 To NO * 2): ReDim Preserve OHasH(1 To NO * 2): ReDim Preserve gotLat(1 To NO * 2)
                    ReDim Preserve OGuyPct(1 To NO * 2): ReDim Preserve OAncPct(1 To NO * 2)
                End If
                o = NO
                OPid(o) = m(1)
            End If
            If o <> prevO Then          ' a pole's tables continue across its pages: reset only on a new pole
                sec = ""
                capNext = False
                inGscs = False
            End If
        End If
        If o = 0 Then GoTo nextLine
        st = PyStrip(ln)
        If Len(st) = 0 Then GoTo nextLine
        f = SplitCols(ln)
        nf = UBound(f) + 1
        m = RxFind(ln, "Pole Length / Class:\s+(\d+)\s*/\s*(\S+)")
        If Not IsEmpty(m) Then
            OH(o) = Val(m(1))
            OHasH(o) = True
            OCls(o) = m(2)
        End If
        If Not gotLat(o) Then
            m = RxFind(ln, "Latitude:\s+(-?[\d.]+)")
            If Not IsEmpty(m) Then
                OLat(o) = Val(m(1))
                gotLat(o) = True
            End If
        End If
        m = RxFind(ln, "Longitude:\s+(-?[\d.]+)")
        If Not IsEmpty(m) And Not OHasLL(o) Then
            OLon(o) = Val(m(1))
            OHasLL(o) = gotLat(o)
        End If
        If Left(st, 25) = "Pole Capacity Utilization" Then capNext = True
        If capNext And f(0) = "Maximum" And nf >= 2 Then
            OLoad(o) = ToNum(f(1), ok)
            OHasLoad(o) = ok
            capNext = False
        End If
        If Left(st, 23) = "Groundline Load Summary" Or Left(st, 21) = "Load Summary by Owner" Or Left(st, 13) = "Pole Buckling" _
           Or Left(st, 28) = "Guy System Component Summary" Or Left(st, 26) = "Detailed Load Components" Then
            sec = ""
            inGscs = (Left(st, 28) = "Guy System Component Summary")
            GoTo nextLine
        End If
        If inGscs And Left(st, 1) = "?" Then
            ' guy system component capacity (%): anchors vs guys (struts are not counted)
            gdesc = Split(PyStrip(Mid(st, 2)) & "  ", "  ")(0)
            gmx = 0
            If nf >= 3 Then gmx = ToNum(f(nf - 2), gok)
            If Not gok Then gmx = 0
            If Left(gdesc, 6) = "Single" Or InStr(gdesc, "Anchor") > 0 Or InStr(gdesc, "Helix") > 0 Then
                If gmx > OAncPct(o) Then OAncPct(o) = gmx
            ElseIf InStr(gdesc, "Strut") = 0 Then
                If gmx > OGuyPct(o) Then OGuyPct(o) = gmx
            End If
            GoTo nextLine
        End If
        If nf > 2 Then
            If f(1) = "Owner" Then
                sec = f(0)
                GoTo nextLine
            End If
            If f(0) = "Guy Wire and Brace" Then
                sec = "guy2"
                GoTo nextLine
            End If
        End If
        If sec = "" Or Left(f(0), 6) = "Totals" Or nf < 5 Then GoTo nextLine
        Select Case sec
            Case "Power", "Comm"
                h = ToNum(f(3), ok)
                If ok Then
                    hasT = False
                    If nf > 14 Then t = ToNum(f(11), hasT)
                    role = LCase(f(0))
                    If sec = "Comm" Then
                        If UCase(f(2)) = "TDS" Then role = "tds" Else role = "comm"
                    End If
                    If hasT Or sec = "Power" Then AddOW o, f(2), role, f(1), h, hasT, t
                End If
            Case "Insulator"
                If f(0) = "Bolt" Then
                    h = ToNum(f(3), ok)
                    If ok Then AddOA o, f(2), "cable", h, "bolt"
                End If
            Case "Riser", "PowerEquipment", "Streetlight", "GenericEquipment", "Crossarm"
                h = ToNum(f(3), ok)
                If ok Then AddOA o, f(2), LCase(sec), h, PyStrip(f(0) & " " & f(1))
            Case "Guy Wire and Brace"
                If nf >= 9 Then
                    h = ToNum(f(3), ok)
                    If ok Then
                        AddOA o, f(2), "guy", h, f(0) & " " & f(1)
                        OASub(NOA) = Replace(LCase(f(1)), "span/head", "span")
                        OASize(NOA) = Replace(f(0), " ", "")
                        OALead(NOA) = ToNum(f(5), ok2)
                        OAHasLead(NOA) = ok2
                    End If
                End If
        End Select
nextLine:
    Next
End Sub

' =====================================================================================
'  O-Calc Summary Report (optional) - pole size / loading / guy capacity per pole
' =====================================================================================
Private Sub ParseSummary(ByVal txt As String)
    Dim lines, j As Long, ln As String, st As String, f, nf As Long, m, o As Long, k As Long, capNext As Boolean, ok As Boolean, x As Double
    ReDim SPid(1 To 512): ReDim SH(1 To 512): ReDim SCls(1 To 512): ReDim SLoad(1 To 512): ReDim SHasLoad(1 To 512)
    ReDim SGuyMax(1 To 512): ReDim SInadequate(1 To 512): ReDim SLat(1 To 512): ReDim SLon(1 To 512): ReDim SHasLL(1 To 512)
    Dim gotLa As Boolean
    NS = 0
    lines = Split(Replace(txt, vbCr, ""), vbLf)
    For j = LBound(lines) To UBound(lines)
        ln = lines(j)
        m = RxFind(ln, "^\s*Pole ID:\s*(\S+?)\.pplx")
        If Not IsEmpty(m) Then
            o = 0
            For k = 1 To NS
                If SPid(k) = m(1) Then o = k
            Next
            If o = 0 Then
                NS = NS + 1
                If NS > UBound(SPid) Then
                    ReDim Preserve SPid(1 To NS * 2): ReDim Preserve SH(1 To NS * 2): ReDim Preserve SCls(1 To NS * 2): ReDim Preserve SLoad(1 To NS * 2)
                    ReDim Preserve SHasLoad(1 To NS * 2): ReDim Preserve SGuyMax(1 To NS * 2): ReDim Preserve SInadequate(1 To NS * 2)
                    ReDim Preserve SLat(1 To NS * 2): ReDim Preserve SLon(1 To NS * 2): ReDim Preserve SHasLL(1 To NS * 2)
                End If
                o = NS
                SPid(o) = m(1)
            End If
            capNext = False
        End If
        If o = 0 Then GoTo nextLine
        st = PyStrip(ln)
        If Len(st) = 0 Then GoTo nextLine
        f = SplitCols(ln)
        nf = UBound(f) + 1
        If Not SHasLL(o) Then
            m = RxFind(ln, "Latitude:\s+(-?[\d.]+)\s+Longitude:\s+(-?[\d.]+)")
            If Not IsEmpty(m) Then
                SLat(o) = Val(m(1))
                SLon(o) = Val(m(2))
                SHasLL(o) = True
            End If
        End If
        m = RxFind(ln, "Pole Length / Class:\s+(\d+)\s*/\s*(\S+)")
        If Not IsEmpty(m) Then
            SH(o) = Val(m(1))
            SCls(o) = m(2)
        End If
        If Left(st, 25) = "Pole Capacity Utilization" Then capNext = True
        If capNext And f(0) = "Maximum" And nf >= 2 Then
            SLoad(o) = ToNum(f(1), ok)
            SHasLoad(o) = ok
            capNext = False
        End If
        ' guy / anchor component lines start with "?" (bullet); the second last column is Max* Load Capacity (%)
        If Left(st, 1) = "?" And nf >= 3 Then
            x = ToNum(f(nf - 2), ok)
            If ok And x > SGuyMax(o) Then SGuyMax(o) = x
        End If
        If InStr(st, "System Capacity Summary:") > 0 And InStr(UCase(st), "INADEQUATE") > 0 Then SInadequate(o) = True
nextLine:
    Next
End Sub

' =====================================================================================
'  Vital vs O-Calc
' =====================================================================================
Private Function OwnKey(ByVal s0 As String) As String
    ' upper, keep A-Z 0-9 &
    Dim t As String, i As Long, ch As String
    s0 = UCase(s0)
    For i = 1 To Len(s0)
        ch = Mid(s0, i, 1)
        If (ch >= "A" And ch <= "Z") Or (ch >= "0" And ch <= "9") Or ch = "&" Then t = t & ch
    Next
    OwnKey = t
End Function

Private Function OwnAlias(ByVal o As String) As String
    Select Case o
        Case "ATT": OwnAlias = "AT&T"
        Case "SPECTURM": OwnAlias = "SPECTRUM"
        Case "FIBERCOMPANY": OwnAlias = "FIBER"
        Case "EXTENET": OwnAlias = "EXTENT"
        Case "TELEPHONECOMPANY", "TELEPONE": OwnAlias = "TELEPHONE"
        Case "CATVCOMPANY": OwnAlias = "CATV"
        Case Else: OwnAlias = o
    End Select
End Function

Private Function VitalOwner(ByVal label As String) As String
    VitalOwner = OwnAlias(OwnKey(RxReplace(PyStrip(label), "\s+(CATV|TELCO|FIBER OPTIC)$", "")))
End Function

Private Function PowerType(ByVal label As String) As String
    Dim l As String
    l = Replace(label, "PWR ", "")
    If InStr(l, "SECONDARY") > 0 Or InStr(l, "NEUTRAL") > 0 Or InStr(l, "PRIMARY") > 0 Or InStr(l, "SERVICE") > 0 Or InStr(l, "POWER DROP") > 0 Then
        PowerType = "wire"
    ElseIf InStr(l, "RISER") > 0 Then
        PowerType = "riser"
    ElseIf InStr(l, "STREET LIGHT") > 0 Then
        PowerType = "streetlight"
    ElseIf InStr(l, "GUY") > 0 Then
        PowerType = "guy"
    Else
        PowerType = ""
    End If
End Function

Private Sub MatchPoles()
    ' (1) the pole the O-Calc checks use (by tag; nearest of tag / tag-OLD when a tag repeats; else "01_016"-style item)
    ' (2) team_round "match": unique tag, else nearest model within 10 m
    Dim i As Long, j As Long, tag As String, cnt As Object, la As Double, lo As Double, has As Boolean, best As Double, d As Double
    Dim byTag As Object, byItem As Object, key As String
    ReDim OcPid(1 To NP): ReDim LocPid(1 To NP): ReDim NearPid(1 To NP): ReDim NearDist(1 To NP)
    Set cnt = NewDict()
    Set byTag = NewDict()
    Set byItem = NewDict()
    For j = 1 To NO
        key = UCase(PyStrip(OPid(j)))
        If byTag.Exists(key) Then byTag.Remove key
        byTag.Add key, j
        key = OPid(j)
        If InStr(key, "_") > 0 Then key = Mid(key, InStrRev(key, "_") + 1)
        key = LStripZero(key)
        If key = "" Then key = "0"
        If byItem.Exists(key) Then byItem.Remove key
        byItem.Add key, j
    Next
    For i = 1 To NP
        tag = UCase(PyStrip(PPole(i)))
        If cnt.Exists(tag) Then
            DSet cnt, tag, cnt.Item(tag) + 1
        Else
            cnt.Add tag, 1
        End If
    Next
    For i = 1 To NP
        tag = UCase(PyStrip(PPole(i)))
        has = LatLon(PV(i, K_LATLON), la, lo)
        ' nearest model (for location checks)
        best = -1
        For j = 1 To NO
            If has And OHasLL(j) Then
                d = Dist(la, lo, OLat(j), OLon(j))
                If best < 0 Or d < best Then
                    best = d
                    NearPid(i) = j
                ElseIf d = best Then
                    If StrComp(OPid(j), OPid(NearPid(i)), vbBinaryCompare) < 0 Then NearPid(i) = j
                End If
            End If
        Next
        NearDist(i) = best
        If byTag.Exists(tag) And cnt.Item(tag) = 1 Then
            LocPid(i) = byTag.Item(tag)
        ElseIf NearPid(i) > 0 And best < 10 And best >= 0 Then
            LocPid(i) = NearPid(i)
        End If
        ' O-Calc checks pole
        If tag <> "" And tag <> "NT" And tag <> "NA" And tag <> "NONE" Then
            If cnt.Item(tag) > 1 Then
                Dim bd As Double, bj As Long, dd As Double
                bd = -1
                bj = 0
                For j = 1 To NO
                    key = UCase(PyStrip(OPid(j)))
                    If key = tag Or Left(key, Len(tag) + 1) = tag & "-" Then
                        If has And OHasLL(j) Then
                            dd = (la - OLat(j)) ^ 2 + (lo - OLon(j)) ^ 2
                            If bd < 0 Or dd < bd Then
                                bd = dd
                                bj = j
                            ElseIf dd = bd Then
                                If StrComp(OPid(j), OPid(bj), vbBinaryCompare) < 0 Then bj = j
                            End If
                        End If
                    End If
                Next
                If bj = 0 And byTag.Exists(tag) Then bj = byTag.Item(tag)
                OcPid(i) = bj
            ElseIf byTag.Exists(tag) Then
                OcPid(i) = byTag.Item(tag)
            End If
            If OcPid(i) > 0 Then
                If UCase(PyStrip(OPid(OcPid(i)))) <> tag Then AddF i, "DATA", "Pole # " & PPole(i) & " is used on more than one Vital row; by lat/long this row is O-Calc " & OPid(OcPid(i)) & " - correct the Vital pole #"
            End If
        End If
        If OcPid(i) = 0 Then
            key = LStripZero(PItem(i))
            If key = "" Then key = "0"
            If byItem.Exists(key) Then OcPid(i) = byItem.Item(key)
        End If
    Next
End Sub

Private Function GuyList(ByRef idx() As Long, ByVal n As Long) As String
    Dim q As Long, t As String
    For q = 1 To n
        If q > 1 Then t = t & ", "
        t = t & OASize(idx(q)) & " " & TitleCase(OASub(idx(q))) & " @ " & Fmt(OAH(idx(q)))
    Next
    GuyList = t
End Function

Private Sub OCalcChecks()
    Dim i As Long, o As Long, a As Long, w As Long, q As Long, r As Long
    Dim tdsC() As Long, nT As Long, vh As Long, vc As String, hv, txt As String, allFar As Boolean
    Dim commonT As Double, hasCommon As Boolean, tc As Object, kk, best As Long
    ' application-wide TDS strand tension: the most common value
    Set tc = NewDict()
    For w = 1 To NOWR
        If OWRole(w) = "tds" And OWHasT(w) And OWT(w) <> 0 Then
            If tc.Exists(CStr(OWT(w))) Then
                DSet tc, CStr(OWT(w)), tc.Item(CStr(OWT(w))) + 1
            Else
                tc.Add CStr(OWT(w)), 1
            End If
        End If
    Next
    For Each kk In tc.Keys
        If tc.Item(kk) > best Then
            best = tc.Item(kk)
            commonT = Val(kk)
            hasCommon = True
        End If
    Next

    For i = 1 To NP
        QCStage = "O-Calc checks, sheet row " & PRow(i)
        o = OcPid(i)
        If o = 0 Then GoTo nextPole
        ' TDS cables, highest first
        nT = 0
        ReDim tdsC(1 To NOA + 1)
        For a = 1 To NOA
            If OAPole(a) = o And OACat(a) = "tds" And OAType(a) = "cable" Then
                nT = nT + 1
                q = nT
                Do While q > 1
                    If OAH(tdsC(q - 1)) >= OAH(a) Then Exit Do
                    tdsC(q) = tdsC(q - 1)
                    q = q - 1
                Loop
                tdsC(q) = a
            End If
        Next
        ' ---- pole size ----
        If Not IsBlank(PV(i, K_HEIGHT)) And Not IsBlank(PV(i, K_CLS)) Then
            hv = PV(i, K_HEIGHT)
            If VarType(hv) <> vbString Then
                vh = Int(CDbl(hv))
            Else
                vh = CLng(IIf(ParseFtIn(hv) < 0, 0, ParseFtIn(hv)) / 12)
            End If
            vc = PyStrip(S(PV(i, K_CLS)))
            If OHasH(o) Then
                If vh <> CLng(OH(o)) Or vc <> PyStrip(OCls(o)) Then AddF i, "POLE SIZE MISMATCH", "Pole size Vital " & vh & "'/" & vc & " vs O-Calc " & CLng(OH(o)) & "/" & PyStrip(OCls(o))
            End If
        Else
            AddF i, "POLE SIZE MISMATCH", "Vital height/class blank; O-Calc modeled " & NumStr(OH(o)) & "/" & OCls(o) & " - confirm against field/MG&E GIS"
        End If
        If PKind(i) <> "attach" Then
            If nT > 0 Then
                If PKind(i) = "incomplete" Then txt = "is incomplete (no TDS height, existing attachments or notes)" Else txt = "says no TDS attachment"
                AddF i, "TDS NOT IN LOADING", "O-Calc " & OPid(o) & " models TDS at " & Fmt(OAH(tdsC(1))) & " but the Vital row " & txt
            End If
            GoTo nextPole
        End If
        ' ---- TDS height ----
        If nT = 0 Then
            AddF i, "TDS NOT IN LOADING", "TDS cable not modeled in O-Calc " & OPid(o)
        ElseIf PTds(i) >= 0 Then
            allFar = True
            For q = 1 To nT
                If Abs(OAH(tdsC(q)) - PTds(i)) <= HOA_TOL Then allFar = False
            Next
            If allFar Then
                txt = ""
                For q = 1 To nT
                    If q > 1 Then txt = txt & ", "
                    txt = txt & Fmt(OAH(tdsC(q)))
                Next
                AddF i, "TDS HOA MISMATCH WITH LOADING", "TDS height Vital " & Fmt(PTds(i)) & " vs O-Calc " & txt
            End If
        End If
        CommHoa i, o
        PwrHoa i, o
        Guys i, o
        ' ---- TDS strand tension ----
        Dim tv() As Double, ntv As Long, dup As Boolean
        ntv = 0
        ReDim tv(1 To NOWR + 1)
        For w = 1 To NOWR
            If OWPole(w) = o And OWRole(w) = "tds" And OWHasT(w) And OWT(w) <> 0 Then
                dup = False
                For q = 1 To ntv
                    If tv(q) = OWT(w) Then dup = True
                Next
                If Not dup Then
                    ntv = ntv + 1
                    tv(ntv) = OWT(w)
                End If
            End If
        Next
        SortD tv, ntv
        If ntv > 0 Then
            If ntv > 1 Or tv(1) <> commonT Then
                txt = ""
                For q = 1 To ntv
                    If q > 1 Then txt = txt & ", "
                    txt = txt & Thou(tv(q))
                Next
                AddF i, "TDS TENSION (MG&E A5)", "TDS strand tension " & txt & " lb at this pole vs " & Thou(commonT) & " lb on the rest of the cable - tension must be the same along the cable"
            End If
        End If
        ' ---- pole loading ----
        If OHasLoad(o) Then
            If OLoad(o) > POLE_OVERLOAD_PCT Then AddF i, "POLE OVERLOADED (>100%)", "O-Calc max capacity utilization " & F1(OLoad(o)) & "% (>100%)"
        End If
        ' ---- clearances in the loaded model (top TDS bolt) ----
        If nT > 0 Then ModelClearance i, o, OAH(tdsC(1))
nextPole:
    Next
End Sub

Private Sub CommHoa(ByVal i As Long, ByVal o As Long)
    ' per attacher: Vital final heights vs O-Calc bolt heights
    Dim vO() As String, vH() As Double, nv As Long, oO() As String, oH2() As Double, nO2 As Long
    Dim a As Long, q As Long, r As Long, owners() As String, nOwn As Long, own As String, found As Boolean
    Dim vs() As Double, os() As Double, nvs As Long, nos As Long, umV As Boolean, umO As Boolean, txt As String, mre As Boolean
    ReDim vO(1 To PAt1(i) - PAt0(i) + PMr1(i) - PMr0(i) + 3): ReDim vH(1 To PAt1(i) - PAt0(i) + PMr1(i) - PMr0(i) + 3)
    For a = PAt0(i) To PAt1(i)
        If Not AtPwr(a) And AtKind(a) = "pole" And InStr(AtLabel(a), "RISER") = 0 Then
            nv = nv + 1
            vO(nv) = VitalOwner(AtLabel(a))
            vH(nv) = FinalH(i, a)
        End If
    Next
    ' AB make-ready for an attacher not listed in P/Q: AB gives its final height
    For q = PMr0(i) To PMr1(i)
        If Left(MrLabel(q), 3) <> "PWR" And Not LabelKnown(i, MrLabel(q)) Then
            nv = nv + 1
            vO(nv) = OwnAlias(CommOwner(MrLabel(q)))
            vH(nv) = MrTo(q)
        End If
    Next
    ReDim oO(1 To NOA + 1): ReDim oH2(1 To NOA + 1)
    For a = 1 To NOA
        If OAPole(a) = o And OACat(a) = "comm" And OAType(a) = "cable" Then
            nO2 = nO2 + 1
            oO(nO2) = OwnAlias(OwnKey(OAOwner(a)))
            oH2(nO2) = OAH(a)
        End If
    Next
    ' same height under a different company name: a naming difference, not a height problem (pairs are dropped)
    Dim vOwners As Object, oOwners As Object, hitQ As Long
    Set vOwners = NewDict()
    Set oOwners = NewDict()
    For q = 1 To nv
        If Not vOwners.Exists(vO(q)) Then vOwners.Add vO(q), 1
    Next
    For q = 1 To nO2
        If Not oOwners.Exists(oO(q)) Then oOwners.Add oO(q), 1
    Next
    Dim vk
    For Each vk In vOwners.Keys
        If Not oOwners.Exists(vk) Then
            For q = 1 To nv
                If vO(q) = vk Then
                    hitQ = 0
                    Dim ok2
                    For Each ok2 In oOwners.Keys
                        If Not vOwners.Exists(ok2) Then
                            For r = 1 To nO2
                                If oO(r) = ok2 And Abs(oH2(r) - vH(q)) <= HOA_TOL Then
                                    hitQ = r
                                    Exit For
                                End If
                            Next
                        End If
                        If hitQ > 0 Then Exit For
                    Next
                    If hitQ > 0 Then
                        vO(q) = Chr(1)        ' removed
                        oO(hitQ) = Chr(1)
                    End If
                End If
            Next
        End If
    Next
    ' owners, sorted
    ReDim owners(1 To nv + nO2 + 1)
    For q = 1 To nv
        If vO(q) <> Chr(1) Then AddUnique owners, nOwn, vO(q)
    Next
    For q = 1 To nO2
        If oO(q) <> Chr(1) Then AddUnique owners, nOwn, oO(q)
    Next
    ' owners whose heights were all removed still exist in Python's dicts but are skipped as empty
    SortS owners, nOwn
    For r = 1 To nOwn
        own = owners(r)
        nvs = 0
        nos = 0
        ReDim vs(1 To nv + 1): ReDim os(1 To nO2 + 1)
        For q = 1 To nv
            If vO(q) = own Then
                nvs = nvs + 1
                vs(nvs) = vH(q)
            End If
        Next
        For q = 1 To nO2
            If oO(q) = own Then
                nos = nos + 1
                os(nos) = oH2(q)
            End If
        Next
        SortD vs, nvs
        SortD os, nos
        umV = False
        umO = False
        For q = 1 To nvs
            found = False
            For a = 1 To nos
                If Abs(vs(q) - os(a)) <= HOA_TOL Then found = True
            Next
            If Not found Then umV = True
        Next
        For a = 1 To nos
            found = False
            For q = 1 To nvs
                If Abs(vs(q) - os(a)) <= HOA_TOL Then found = True
            Next
            If Not found Then umO = True
        Next
        If nvs = 0 And nos > 0 Then
            AddF i, "COMM HOA MISMATCH WITH LOADING", own & " in O-Calc at " & JoinFmt(os, nos) & " but not in Vital"
        ElseIf nvs > 0 And nos = 0 Then
            AddF i, "COMM HOA MISMATCH WITH LOADING", own & " in Vital at " & JoinFmt(vs, nvs) & " (final) but not in O-Calc"
        ElseIf umV Or umO Then
            txt = own & " final " & JoinFmt(vs, nvs)
            ' final = AB make-ready height when AB has an MRE for this attacher, else P/Q as listed
            mre = False
            For q = PMr0(i) To PMr1(i)
                If Left(MrLabel(q), 3) <> "PWR" And CommOwner(MrLabel(q)) = CommOwner(own) Then mre = True
            Next
            If NewLayout Then
                If mre Then txt = txt & " (final per AB MRE)" Else txt = txt & " (final per " & ColL(K_ATT) & "/" & ColL(K_OTHER) & " - no MRE in AB)"
            End If
            AddF i, "COMM HOA MISMATCH WITH LOADING", txt & " vs O-Calc " & JoinFmt(os, nos)
        End If
    Next
End Sub

Private Sub AddUnique(ByRef arr() As String, ByRef n As Long, ByVal v As String)
    Dim q As Long
    For q = 1 To n
        If arr(q) = v Then Exit Sub
    Next
    n = n + 1
    arr(n) = v
End Sub

Private Sub PwrHoa(ByVal i As Long, ByVal o As Long)
    Dim a As Long, b As Long, t As String, vh As Double, c() As Double, nc As Long, q As Long, near As Boolean, mn As Double
    For a = PAt0(i) To PAt1(i)
        If AtPwr(a) And AtKind(a) <> "midspan" Then
            t = PowerType(AtLabel(a))
            If t <> "" Then
                vh = FinalH(i, a)
                nc = 0
                ReDim c(1 To NOA + NOWR + 1)
                If t = "wire" Then
                    For b = 1 To NOWR
                        If OWPole(b) = o And OwnKey(OWOwner(b)) = "MG&E" And OWH(b) <> 0 Then
                            nc = nc + 1
                            c(nc) = OWH(b)
                        End If
                    Next
                Else
                    For b = 1 To NOA
                        If OAPole(b) = o And OAType(b) = t And (t = "streetlight" Or OwnKey(OAOwner(b)) = "MG&E") Then
                            nc = nc + 1
                            c(nc) = OAH(b)
                        End If
                    Next
                End If
                If nc = 0 Then
                    AddF i, "PWR HOA MISMATCH WITH LOADING", "Vital " & AtLabel(a) & " " & Fmt(vh) & " - no MG&E " & t & " modeled in O-Calc"
                ElseIf t = "wire" Then
                    mn = c(1)
                    For q = 2 To nc
                        If c(q) < mn Then mn = c(q)
                    Next
                    If Abs(mn - vh) > HOA_TOL Then AddF i, "PWR HOA MISMATCH WITH LOADING", "Lowest PWR conductor Vital " & Fmt(vh) & " (" & AtLabel(a) & ") vs O-Calc " & Fmt(mn)
                Else
                    near = False
                    For q = 1 To nc
                        If Abs(c(q) - vh) <= HOA_TOL Then near = True
                    Next
                    If Not near Then
                        SortD c, nc
                        AddF i, "PWR HOA MISMATCH WITH LOADING", "Vital " & AtLabel(a) & " " & Fmt(vh) & " vs O-Calc " & t & " " & JoinFmt(c, nc)
                    End If
                End If
            End If
        End If
    Next
End Sub

Private Sub Guys(ByVal i As Long, ByVal o As Long)
    ' new TDS guys in O-Calc vs the guys listed in the Vital notes; MG&E guy types
    Dim notes As String, ng() As Long, nn As Long, a As Long, c As Collection, mm, q As Long, gh As Double, gsub As String
    Dim gsize As String, glead As Double, hasLead As Boolean, left0() As Boolean, hit As Long, txt As String, rest() As Long, nr As Long
    notes = UNotes(i)
    ReDim ng(1 To NOA + 1)
    For a = 1 To NOA
        If OAPole(a) = o And OACat(a) = "tds" And OAType(a) = "guy" And OANew(a) Then
            nn = nn + 1
            ng(nn) = a
        End If
    Next
    Set c = RxAll(notes, "(?:INSTALL|PLACE|ADD|NEW)\w*\s+(?:TDS\s+)?(E?HS)\s*([\d/]+)\s+(DOWN|SPAN|SIDEWALK|HEAD)(?:/HEAD)?\s*(?:GUY)?\s*@\s*([0-9'"" -]+?)(?:\s+WITH\s+([0-9'"" -]+?)\s*LEAD)?(?:\n|$|\.|,|\s*\()")
    If c.Count > 0 Then
        ReDim left0(1 To nn + 1)
        For q = 1 To nn
            left0(q) = True
        Next
        For Each mm In c
            gsize = mm(1) & mm(2)
            gsub = mm(3)
            gh = ParseFtIn(PyStrip(mm(4)))
            hasLead = Len(mm(5)) > 0
            If hasLead Then
                glead = ParseFtIn(PyStrip(mm(5)))
                If glead < 0 Then glead = 0
                glead = glead / 12
            End If
            hit = 0
            For q = 1 To nn
                If left0(q) And gh >= 0 Then
                    If Abs(OAH(ng(q)) - gh) <= HOA_TOL And Left(UCase(OASub(ng(q))), Len(Left(gsub, 4))) = Left(gsub, 4) Then
                        hit = q
                        Exit For
                    End If
                End If
            Next
            If hit = 0 Then
                txt = "Vital lists '" & PyStrip(mm(0)) & "' but O-Calc has no new TDS " & TitleCase(gsub) & " guy at " & Fmt(gh)
                If nn > 0 Then txt = txt & " (O-Calc new TDS guys: " & GuyList(ng, nn) & ")"
                AddF i, "NEW GUY/ANCHOR NOT IN MR", txt
            Else
                left0(hit) = False
                If UCase(Replace(OASize(ng(hit)), " ", "")) <> UCase(gsize) Then AddF i, "NEW GUY/ANCHOR NOT IN MR", "TDS guy @ " & Fmt(gh) & ": Vital " & gsize & " vs O-Calc " & OASize(ng(hit))
                If hasLead And OAHasLead(ng(hit)) Then
                    If Abs(OALead(ng(hit)) - glead) > 0.6 Then AddF i, "NEW GUY/ANCHOR NOT IN MR", "TDS guy @ " & Fmt(gh) & ": Vital lead " & F1(glead) & "' vs O-Calc lead " & F1(OALead(ng(hit))) & "'"
                End If
            End If
        Next
        nr = 0
        ReDim rest(1 To nn + 1)
        For q = 1 To nn
            If left0(q) Then
                nr = nr + 1
                rest(nr) = ng(q)
            End If
        Next
        If nr > 0 Then AddF i, "NEW GUY/ANCHOR NOT IN MR", "O-Calc has new TDS " & GuyList(rest, nr) & " - not listed in Vital notes (MG&E A9)"
    ElseIf nn > 0 And Not RxTest(notes, "(NEW|INSTALL|PLACE|ADD)\w*\s+(TDS\s+)?(DOWN\s+|SPAN\s+|SIDEWALK\s+)?(GUY|ANCHOR)") Then
        AddF i, "NEW GUY/ANCHOR NOT IN MR", "O-Calc has new TDS " & GuyList(ng, nn) & " - not listed in Vital notes (MG&E A9)"
    End If
    ' MG&E guys must be MG&E standard guys
    Dim size As String, role As String, rk As String, okStd As Boolean
    For a = 1 To NOA
        If OAPole(a) = o And OAType(a) = "guy" Then
            size = UCase(Replace(OASize(a), " ", ""))
            role = LCase(OASub(a))
            If role = "down" Or role = "sidewalk" Then rk = "down" Else rk = "span"
            Select Case size
                Case "HS1/4": okStd = (rk = "span")
                Case "EHS3/8": okStd = True
                Case "EHS1/2": okStd = (rk = "down")
                Case Else: okStd = False
            End Select
            If size <> "" And Not okStd And OwnKey(OAOwner(a)) = "MG&E" Then AddF i, "MG&E GUY TYPE", "MG&E guy " & size & " " & TitleCase(role) & " is not an MG&E standard guy"
        End If
    Next
    If OGuyPct(o) > 100 Then AddF i, "GUY/ANCHOR OVER THRESHOLD", "O-Calc guy at " & F1(OGuyPct(o)) & "% of capacity (>100%) - redesign guying (MG&E Analysis 7: flag structures and guying over threshold)"
    If OAncPct(o) > 100 Then AddF i, "GUY/ANCHOR OVER THRESHOLD", "O-Calc anchor at " & F1(OAncPct(o)) & "% of capacity (>100%) - redesign guying (MG&E Analysis 7: flag structures and guying over threshold)"
End Sub

Private Sub ModelClearance(ByVal i As Long, ByVal o As Long, ByVal th As Double)
    Dim nm() As String, hh() As Double, ty() As String, n As Long, a As Long, q As Long, gap As Double, seen As Object, key As String
    Dim tn As String, tdh As Double, tty As String, r As Long
    ReDim nm(1 To NOA + NOWR + 1): ReDim hh(1 To NOA + NOWR + 1): ReDim ty(1 To NOA + NOWR + 1)
    For a = 1 To NOA
        If OAPole(a) = o And OACat(a) = "power" And OAH(a) <> 0 And OAType(a) <> "cable" Then
            n = n + 1
            nm(n) = PyStrip("MG&E " & OAType(a) & " " & OADesc(a))
            hh(n) = OAH(a)
            ty(n) = OAType(a)
        End If
    Next
    For a = 1 To NOWR
        If OWPole(a) = o And OwnKey(OWOwner(a)) = "MG&E" And OWH(a) <> 0 Then
            n = n + 1
            nm(n) = OWRole(a) & " " & OWCond(a)
            hh(n) = OWH(a)
            ty(n) = "wire"
        End If
    Next
    ' stable sort by height
    For q = 2 To n
        tn = nm(q)
        tdh = hh(q)
        tty = ty(q)
        r = q - 1
        Do While r >= 1
            If hh(r) <= tdh Then Exit Do
            nm(r + 1) = nm(r)
            hh(r + 1) = hh(r)
            ty(r + 1) = ty(r)
            r = r - 1
        Loop
        nm(r + 1) = tn
        hh(r + 1) = tdh
        ty(r + 1) = tty
    Next
    Set seen = NewDict()
    For q = 1 To n
        If ty(q) = "riser" Then gap = Abs(hh(q) - th) Else gap = hh(q) - th
        key = nm(q) & "|" & CStr(hh(q))
        If gap >= 0 And gap < PWR_COMM_AT_POLE - 0.5 And Not seen.Exists(key) Then
            seen.Add key, 1
            AddF i, "CLEARANCE IN LOADING (MG&E 4b/4c)", "O-Calc: TDS " & Fmt(th) & " is " & CLng(gap) & """ from " & nm(q) & " " & Fmt(hh(q)) & " (MG&E min 40"")"
        End If
    Next
    For a = 1 To NOA
        If OAPole(a) = o And OACat(a) = "comm" And OAType(a) = "cable" Then
            gap = Abs(OAH(a) - th)
            If gap < COMM_COMM - 0.5 Then AddF i, "CLEARANCE IN LOADING (MG&E 4b/4c)", "O-Calc: TDS " & Fmt(th) & " is " & CLng(gap) & """ from " & OAOwner(a) & " " & Fmt(OAH(a)) & " (min 12"" comm-to-comm)"
        End If
    Next
End Sub

' =====================================================================================
'  QC team layer (team_round.py): scope, wording, extra checks, application-level items
' =====================================================================================
Private Function TeamOwner(ByVal label As String) As String
    Dim L As String, x
    L = UCase(label)
    For Each x In Array("TELEPHONE", "TELEPONE")
        If Left(L, Len(x)) = x Or InStr(L, " " & x) > 0 Then
            TeamOwner = "TELEPHONE"
            Exit Function
        End If
    Next
    If Left(L, 12) = "CATV COMPANY" Or InStr(L, " CATV COMPANY") > 0 Then
        TeamOwner = "CATV"
        Exit Function
    End If
    For Each x In Array("AT&T", "ATT", "TELCO")
        If Left(L, Len(x)) = x Or InStr(L, " " & x) > 0 Then
            TeamOwner = "AT&T"
            Exit Function
        End If
    Next
    For Each x In Array("SPECTRUM", "SPECTURM", "CATV")
        If Left(L, Len(x)) = x Or InStr(L, " " & x) > 0 Then
            TeamOwner = "SPECTRUM"
            Exit Function
        End If
    Next
    For Each x In Array("FIBER", "EXTENT", "EXTENET")
        If Left(L, Len(x)) = x Or InStr(L, " " & x) > 0 Then
            TeamOwner = "FIBER"
            Exit Function
        End If
    Next
    TeamOwner = FirstWord(PyStrip(L))
End Function

Private Function Kept(ByVal cat As String) As Boolean
    Select Case cat
        Case "POLE SIZE MISMATCH", "TDS HOA MISMATCH WITH LOADING", "COMM HOA MISMATCH WITH LOADING", "PWR HOA MISMATCH WITH LOADING", _
             "CLEARANCE IN LOADING (MG&E 4b/4c)", "PWR-COMM < 40"" (MG&E 4c)", "COMM-COMM < 12""", "COMM MIDSPAN < 9'6"" (NESC 232 / MG&E 4a)", _
             "MR ITEM NOT IN EXISTING", "MR MATH ERROR", "SINGLE-SPAN RESAG (MG&E A5)", "MG&E GUY TYPE", "Y FLAG", "DATA", _
             "NEW GUY/ANCHOR NOT IN MR", "POLE OVERLOADED (>100%)", "TDS HEIGHT NOTE vs COLUMN I", "TDS NOT IN LOADING", _
             "FLAG X/Z vs MAKE READY", "NO TDS ATTACHMENT", "TDS TENSION (MG&E A5)", "GUY/ANCHOR OVER 100%", "SUMMARY vs ANALYSIS", "GUY/ANCHOR OVER THRESHOLD"
            Kept = True
    End Select
End Function

Private Sub TeamMap()
    ' map the raw findings to the team's categories / wording (in place)
    Dim f As Long, cat As String, t As String, m
    For f = 1 To NF
        cat = FCat(f)
        t = FText(f)
        If Not Kept(cat) Then
            FCat(f) = ""
        ElseIf cat = "DATA" And (InStr(t, "Owner name differs") > 0 Or InStr(t, "TDS bolts") > 0) Then
            FCat(f) = ""
        Else
            Select Case cat
                Case "FLAG X/Z vs MAKE READY"
                    If InStr(t, "column Z") > 0 Then
                        cat = "Z FLAG"
                        t = "Other-attacher make-ready listed but Z = N"
                    Else
                        cat = "X FLAG"
                    End If
                Case "TDS HEIGHT NOTE vs COLUMN I"
                    cat = "DATA"
                    t = Replace(t, "Note says TDS attaches at", "Notes (col " & ColL(K_NOTES) & ") say TDS FIBER TO ATTACH AT")
                    t = Replace(t, " but column", " but TDS height in column")
                Case "TDS NOT IN LOADING"
                    cat = "TDS HOA MISMATCH WITH LOADING"
                Case "GUY/ANCHOR OVER THRESHOLD"
                    cat = "POLE FAILS LOADING"
                    t = Replace(t, " - redesign guying (MG&E Analysis 7: flag structures and guying over threshold)", " - guy system fails (redesign guying)")
                Case "POLE OVERLOADED (>100%)"
                    m = RxFind(t, "([\d.]+)%")
                    cat = "POLE FAILS LOADING"
                    t = "O-Calc max utilization " & m(1) & "% > 100% (pole fails)"
                Case "NEW GUY/ANCHOR NOT IN MR"
                    If NewLayout Then
                        t = Replace(t, " - not listed in Vital notes (MG&E A9)", " - not listed in Vital notes")
                        If Left(t, 18) <> "O-Calc has new TDS" Then cat = "TDS GUY VITAL vs O-CALC"
                    Else
                        t = Replace(t, " - not listed in Vital notes (MG&E A9)", " not listed in Vital notes")
                        cat = "TDS GUY VITAL vs O-CALC"
                    End If
            End Select
            FCat(f) = cat
            FText(f) = t
        End If
    Next
End Sub

Private Sub TeamChecks()
    Dim i As Long, notes As String, pw As String, attach As Boolean, m, ci As Double, nt As Double, c As Collection, mm, k
    Dim atPole As Object, atMid As Object, a As Long, lst() As String, n As Long, q As Long, t As String
    Dim la As Double, lo As Double, has As Boolean, d As Double
    Set MidRows = New Collection
    For i = 1 To NP
        QCStage = "team checks, sheet row " & PRow(i)
        notes = UNotes(i)
        pw = UCase(S(PV(i, K_POWER)))
        attach = (PKind(i) = "attach")
        If RxTest(pw, "LOWEST PWR\s*0'\s*-?\s*0""") Then AddF i, "DATA", "Power column (" & ColL(K_POWER) & ") line 'LOWEST PWR 0'-0"" = PRIMARY' - use 'LOWEST PWR <TYPE> = <height>' with a real height"
        If RxTest(pw, "MIDSPAN\s*=\s*NO ACCESS") Then AddF i, "DATA", "PWR MIDSPAN = NO ACCESS - midspan not measured; power-comm midspan clearance cannot be checked"
        Dim hk As Variant, hl As Variant
        For Each hk In Array(K_POWER, K_ATT, K_OTHER)
            For Each hl In Split(Replace(S(PV(i, hk)), vbCr, ""), vbLf)
                If InStr(hl, "=") > 0 And InStr(UCase(hl), "NO ACCESS") = 0 Then
                    If Not RxTest(Mid(hl, InStr(hl, "=") + 1), "\d+\s*'") Then AddF i, "DATA", "Column " & ColL(hk) & " line '" & PyStrip(CStr(hl)) & "' - height not readable (use ft' in"" e.g. 17' 3"")"
                End If
            Next
        Next
        If VarType(PV(i, K_POLE)) = vbString Then
            If PV(i, K_POLE) <> PyStrip(PV(i, K_POLE)) Then AddF i, "DATA", "Pole # '" & PyStrip(PV(i, K_POLE)) & "' has a line break / extra space in column " & ColL(K_POLE) & " - remove it"
        End If
        If attach Then
            Set atPole = NewDict()
            Set atMid = NewDict()
            For a = PAt0(i) To PAt1(i)
                If Not AtPwr(a) Then
                    t = TeamOwner(AtLabel(a))
                    If AtKind(a) = "pole" And InStr(AtLabel(a), "RISER") = 0 And Not atPole.Exists(t) Then atPole.Add t, 1
                    If AtKind(a) = "midspan" And Not atMid.Exists(t) Then atMid.Add t, 1
                End If
            Next
            n = 0
            ReDim lst(1 To atPole.Count + 1)
            For Each k In atPole.Keys
                If Not atMid.Exists(k) Then
                    n = n + 1
                    lst(n) = k
                End If
            Next
            SortS lst, n
            For q = 1 To n
                AddF i, "DATA", lst(q) & " midspan height not shown"
            Next
            m = RxFind(notes, "TDS (?:FIBER )?TO ATTACH AT\s*([0-9'"" -]+)")
            ci = ParseFtIn(PyStrip(S(PV(i, K_TDSH))))
            If Not IsEmpty(m) Then nt = ParseFtIn(PyStrip(m(1))) Else nt = -1
            If ci > 0 And nt > 0 Then
                ' J vs notes: already reported by the TDS-height-note check
            End If
            If NewLayout Then
                If ci <= 0 And nt <= 0 Then
                    AddF i, "DATA", "No TDS attach height: column " & ColL(K_TDSH) & " is blank and the notes have no 'TDS FIBER TO ATTACH AT ...' line"
                ElseIf ci > 0 And IsEmpty(m) Then
                    AddF i, "DATA", "Notes (col " & ColL(K_NOTES) & ") missing 'TDS FIBER TO ATTACH AT " & Fmt(ci) & "'"
                End If
                If Not RxTest(pw, "LOWEST\s+PWR[^=\n]*=\s*\d") Then AddF i, "DATA", "Power column (" & ColL(K_POWER) & ") has no 'LOWEST PWR <TYPE> = <height>' line - power-to-comm clearance at the pole cannot be checked"
                For Each k In Array(K_POWER, K_ATT, K_OTHER)
                    Set c = RxAll(S(PV(i, k)), "(\d+)\s*'\s*-?\s*(\d+)\s*""")
                    For Each mm In c
                        If Val(mm(2)) > 11 Then AddF i, "DATA", "Invalid height " & mm(1) & "' " & mm(2) & """ in col " & ColL(k) & " (inches must be 0-11)"
                    Next
                Next
            End If
            If PyStrip(S(PV(i, K_MRFLAG))) = "" Or PyStrip(S(PV(i, K_PREFLAG))) = "" Or PyStrip(S(PV(i, K_OTHERFLAG))) = "" Then AddF i, "DATA", "X/Y/Z flag column(s) blank - enter Y or N"
        End If
        ' Vital pole # vs the O-Calc model at the same location
        t = PyStrip(PPole(i))
        If NearPid(i) > 0 And NearDist(i) >= 0 And NearDist(i) < 10 Then
            If UCase(OPid(NearPid(i))) <> UCase(t) And Left(OPid(NearPid(i)), 3) <> "02_" Then
                If UCase(OPid(NearPid(i))) = UCase(t & "-OLD") Then
                    AddF i, "DATA", "Pole # " & t & " matches O-Calc " & OPid(NearPid(i)) & " by location - Vital pole # should read " & OPid(NearPid(i))
                Else
                    AddF i, "DATA", "Pole # " & t & " but the O-Calc model at this location is " & OPid(NearPid(i)) & " - make the Vital pole # and the O-Calc pole name agree"
                End If
            End If
        End If
        has = LatLon(PV(i, K_LATLON), la, lo)
        If LocPid(i) > 0 And has Then
            If OHasLL(LocPid(i)) Then
                d = Dist(la, lo, OLat(LocPid(i)), OLon(LocPid(i)))
                If d > 25 Then AddF i, "LOADING LOCATION", "O-Calc " & OPid(LocPid(i)) & " lat/long is " & F0(d) & " m from Vital lat/long"
            End If
        End If
        ' flags
        If Flag(i, K_PREFLAG) = "Y" Then
            If PreExisting(i).Count = 0 Then AddF i, "Y FLAG", "Y (pre-existing violation) = Y but no existing violation found in data"
        End If
        If NewLayout And Flag(i, K_OTHERFLAG) = "Y" Then
            If Not (HasMr(i) Or PHasMr2(i) Or RxTest(notes, "LOWER|RAISE|TRANSFER|MAKE READY")) Then AddF i, "Z FLAG", "Z (other attacher work) = Y but no other-attacher make-ready in notes"
        End If
        If Flag(i, K_MRFLAG) = "Y" And Not RxTest(notes, "PWR|POWER|SECONDARY|PRIMARY|NEUTRAL|DRIP|RISER|STREET|ST LT|MG&E|REPLACE|TRANSFER|RAISE") Then AddF i, "X FLAG", "X (MG&E MR required) = Y but no power make-ready in notes"
        MidspanCheck i, notes
    Next
End Sub

Private Sub MidspanCheck(ByVal i As Long, ByVal notes As String)
    Dim a As Long, pwm As Double, hasP As Boolean, top As Long, gap As Long, ow As String, dw As Boolean, pre As Boolean
    Const MCAT As String = "MIDSPAN PWR-COMM < 30"" (MG&E 4d / NESC 235C)"
    For a = PAt0(i) To PAt1(i)
        If AtPwr(a) And AtKind(a) = "midspan" Then
            If Not hasP Or AtInch(a) < pwm Then pwm = AtInch(a)
            hasP = True
        End If
    Next
    top = TopComm(i, "midspan")
    If Not hasP Or top = 0 Then Exit Sub
    gap = CLng(pwm - AtInch(top))
    ow = TeamOwner(AtLabel(top))
    dw = InStr(UCase(S(PV(i, K_POWER))), "D/W") > 0 Or InStr(UCase(AtRaw(top)), "D/W") > 0
    pre = RxTest(notes, "PRE-?EXISTING[^\n]*MID\s*SPAN")
    If gap < 0 Then
        AddF i, MCAT, "PWR midspan " & Fmt(pwm) & " is " & (-gap) & """ BELOW comm midspan " & Fmt(AtInch(top)) & " - check the midspan heights entered (likely data error)"
        MidRows.Add Array(PRow(i), PItem(i), PPole(i), Fmt(pwm), Fmt(AtInch(top)), ow, gap, 30 - gap, "Not labeled", _
                          "PWR midspan entered below comm midspan - re-measure / correct column " & ColL(K_POWER) & " or " & ColL(K_ATT) & "/" & ColL(K_OTHER), "grey")
    ElseIf gap < MIDSPAN_PWR_COMM Then
        If Not pre Then AddF i, MCAT, "PWR midspan " & Fmt(pwm) & " only " & gap & """ above " & ow & " midspan " & Fmt(AtInch(top)) & " (MG&E min 30"" anywhere in span)" & IIf(dw, "", " - span type not labeled; confirm if D/W")
        Dim note As String
        If pre Then
            note = "Pre-existing remark in notes - Y flag must be Y"
        ElseIf dw Then
            note = "D/W span - add D/W midspan note"
        Else
            note = "Confirm whether this span is a D/W. If D/W, add D/W midspan note; otherwise make-ready needed to obtain 30"" (" & (30 - gap) & """ short)"
        End If
        MidRows.Add Array(PRow(i), PItem(i), PPole(i), Fmt(pwm), Fmt(AtInch(top)), ow, gap, 30 - gap, IIf(dw, "D/W", "Not labeled - confirm"), note, IIf(dw, "orange", "yellow"))
    End If
End Sub

Private Sub SummaryChecks()
    ' Summary Report vs Analysis Report (same O-Calc models, same results)
    Dim i As Long, o As Long, s0 As Long, k As Long, miss As String, nmiss As Long
    If NS = 0 Then Exit Sub
    ' pair Summary poles with Analysis poles: same Pole ID, else the same location (within 3 m)
    Dim sOf() As Long, byId As Long, byLoc As Long, d As Double, bd As Double
    ReDim sOf(1 To NO)
    For o = 1 To NO
        For k = 1 To NS
            If UCase(SPid(k)) = UCase(OPid(o)) Then sOf(o) = k
        Next
        If sOf(o) > 0 Then
            byId = byId + 1
        ElseIf OHasLL(o) Then
            bd = 3
            For k = 1 To NS
                If SHasLL(k) Then
                    d = Dist(OLat(o), OLon(o), SLat(k), SLon(k))
                    If d < bd Then
                        bd = d
                        sOf(o) = k
                    End If
                End If
            Next
            If sOf(o) > 0 Then byLoc = byLoc + 1
        End If
    Next
    If byLoc > 0 Then AppExtra.Add "O-Calc: " & byLoc & " poles have a different Pole ID in the Summary Report than in the Analysis Report (matched by location, e.g. " & SPid(FirstLocPair(sOf)) & ") - submit both reports from the same O-Calc models."
    For i = 1 To NP
        o = OcPid(i)
        If o > 0 Then
            s0 = sOf(o)
            If s0 = 0 Then
                AddF i, "SUMMARY vs ANALYSIS", "O-Calc " & OPid(o) & " is in the Analysis Report but not in the Summary Report"
            Else
                If SH(s0) <> OH(o) Or PyStrip(SCls(s0)) <> PyStrip(OCls(o)) Then AddF i, "SUMMARY vs ANALYSIS", "Pole size Summary " & NumStr(SH(s0)) & "/" & SCls(s0) & " vs Analysis " & NumStr(OH(o)) & "/" & OCls(o) & " - reports are from different models"
                If SHasLoad(s0) And OHasLoad(o) Then
                    If Abs(SLoad(s0) - OLoad(o)) > 0.1 Then AddF i, "SUMMARY vs ANALYSIS", "Max capacity Summary " & F1(SLoad(s0)) & "% vs Analysis " & F1(OLoad(o)) & "% - reports are from different model versions"
                End If
                If SGuyMax(s0) > 100 Or SInadequate(s0) Then AddF i, "GUY/ANCHOR OVER 100%", "O-Calc Summary: guy/anchor system " & IIf(SInadequate(s0), "INADEQUATE", "over capacity") & " (highest component " & F1(SGuyMax(s0)) & "% of capacity) - redesign guying (MG&E Analysis 7)"
            End If
        End If
    Next
    For k = 1 To NS
        Dim paired As Boolean
        paired = False
        For o = 1 To NO
            If sOf(o) = k Then paired = True
        Next
        If Not paired Then
            nmiss = nmiss + 1
            If miss <> "" Then miss = miss & ", "
            miss = miss & SPid(k)
        End If
    Next
    If nmiss > 0 Then AppExtra.Add "O-Calc: " & nmiss & " poles are in the Summary Report but not in the Analysis Report - " & miss & "."
End Sub

Private Function FirstLocPair(ByRef sOf() As Long) As Long
    Dim o As Long
    For o = 1 To NO
        If sOf(o) > 0 Then
            If UCase(SPid(sOf(o))) <> UCase(OPid(o)) Then
                FirstLocPair = sOf(o)
                Exit Function
            End If
        End If
    Next
End Function

Private Sub AppLevel(ByVal ws As Object, ByVal hdrRow As Long)
    Dim hdrApp As String, i As Long, a As String, groups As Object, k, lst As String, q As Long, n As Long, keysArr() As String, nk As Long
    Dim nomod As String, nn As Long, unm As String, nu As Long, j As Long, used As Boolean
    If Not NewLayout Then GoTo common
    hdrApp = PyStrip(S(ws.Range("I2").Value))
    Set groups = NewDict()
    For i = 1 To NP
        a = PyStrip(Split(S(PV(i, K_APP)) & vbLf, vbLf)(0))
        If hdrApp <> "" And a <> "" And UCase(a) <> UCase(hdrApp) Then
            If groups.Exists(a) Then
                DSet groups, a, groups.Item(a) & "|" & IIf(KItem(i) = "", PPole(i), KItem(i))
            Else
                groups.Add a, IIf(KItem(i) = "", PPole(i), KItem(i))
            End If
        End If
    Next
    nk = 0
    ReDim keysArr(1 To groups.Count + 1)
    For Each k In groups.Keys
        nk = nk + 1
        keysArr(nk) = k
    Next
    SortS keysArr, nk
    For q = 1 To nk
        Dim its
        its = Split(groups.Item(keysArr(q)), "|")
        lst = ""
        For j = 0 To UBound(its)
            If j < 12 Then
                If lst <> "" Then lst = lst & ", "
                lst = lst & its(j)
            End If
        Next
        If UBound(its) + 1 > 12 Then lst = lst & " ..."
        AppExtra.Add "Vital: column " & ColL(K_APP) & " (Pole Map #) reads " & keysArr(q) & " on " & (UBound(its) + 1) & " rows (items " & lst & ") but this sheet is " & hdrApp & " - update column " & ColL(K_APP) & " to " & hdrApp & "."
    Next
common:
    For i = 1 To NP
        If LocPid(i) = 0 Then
            nn = nn + 1
            If nomod <> "" Then nomod = nomod & ", "
            nomod = nomod & IIf(PyStrip(PItem(i)) = "", "?", PyStrip(PItem(i))) & " (" & PyStrip(PPole(i)) & ")"
        End If
    Next
    If nn > 0 Then AppExtra.Add "O-Calc: no analysis found for " & nn & " Vital poles - " & nomod & " - add the O-Calc model or confirm the pole name / location."
    Dim un() As String
    ReDim un(1 To NO + 1)
    For j = 1 To NO
        used = False
        For i = 1 To NP
            If LocPid(i) = j Then used = True
        Next
        If Not used Then
            nu = nu + 1
            un(nu) = OPid(j)
        End If
    Next
    SortS un, nu
    For j = 1 To nu
        If unm <> "" Then unm = unm & ", "
        unm = unm & un(j)
    Next
    If nu > 0 Then AppExtra.Add "O-Calc: " & nu & " models do not match any Vital pole by name or location - " & unm & " - remove from this application or add the pole to the Vital."
    If Not NewLayout Then Exit Sub
    ' MG&E-only columns AD-AG
    Dim col, cnt As Long, samp() As String, ns As Long, v As String, r As Long, first As Long, last As Long, msg As String, part As String, hdr As String
    first = PRow(1)
    last = ws.UsedRange.Row + ws.UsedRange.Rows.Count - 1
    For Each col In Array("AD", "AE", "AF", "AG")
        cnt = 0
        ns = 0
        ReDim samp(1 To last - first + 2)
        For r = first To last
            v = PyStrip(S(ws.Range(col & r).Value))
            If v <> "" Then
                cnt = cnt + 1
                AddUnique samp, ns, Left(v, 25)
            End If
        Next
        If cnt > 0 Then
            SortS samp, ns
            lst = ""
            For j = 1 To IIf(ns < 4, ns, 4)
                If lst <> "" Then lst = lst & ", "
                lst = lst & samp(j)
            Next
            hdr = PyStrip(Replace(Replace(S(ws.Range(col & hdrRow).Value), vbCr, ""), vbLf, " "))
            part = Replace(col & " " & hdr & ": " & cnt & " rows (" & lst & ")", "  ", " ")
            If msg <> "" Then msg = msg & "; "
            msg = msg & part
        End If
    Next
    If msg <> "" Then AppExtra.Add "Vital: MG&E-only columns (to be completed by MG&E) contain applicant entries - " & msg & " - clear before submittal."
    ' inaccessible poles
    lst = ""
    n = 0
    For i = 1 To NP
        v = ""
        For Each col In Array("AB", "AC", "AD", "AE", "AF")
            v = v & " " & S(ws.Range(col & PRow(i)).Value)
        Next
        If InStr(UCase(v), "INACCESS") > 0 Then
            n = n + 1
            If lst <> "" Then lst = lst & ", "
            lst = lst & IIf(KItem(i) = "", PPole(i), KItem(i))
        End If
    Next
    If n > 0 Then AppExtra.Add "Vital: " & n & " poles marked INACCESSIBLE (items " & lst & ") - heights on these rows are not field-measured; state the source (MG&E GIS / photos) in the notes."
End Sub

' =====================================================================================
'  Output
' =====================================================================================
Private Function CatOrder() As Variant
    CatOrder = Array("TDS TENSION (MG&E A5)", "POLE SIZE MISMATCH", "LOADING LOCATION", "TDS HOA MISMATCH WITH LOADING", _
        "COMM HOA MISMATCH WITH LOADING", "PWR HOA MISMATCH WITH LOADING", "POLE FAILS LOADING", "GUY/ANCHOR OVER 100%", "SUMMARY vs ANALYSIS", _
        "NEW GUY/ANCHOR NOT IN MR", "TDS GUY VITAL vs O-CALC", "MG&E GUY TYPE", "PWR-COMM < 40"" (MG&E 4c)", "CLEARANCE IN LOADING (MG&E 4b/4c)", _
        "MIDSPAN PWR-COMM < 30"" (MG&E 4d / NESC 235C)", "COMM-COMM < 12""", "COMM MIDSPAN < 9'6"" (NESC 232 / MG&E 4a)", "SINGLE-SPAN RESAG (MG&E A5)", _
        "MR MATH ERROR", "MR ITEM NOT IN EXISTING", "NO TDS ATTACHMENT", "X FLAG", "Y FLAG", "Z FLAG", "DATA")
End Function

Private Function CatIdx(ByVal cat As String) As Long
    Dim o, j As Long
    o = CatOrder()
    For j = 0 To UBound(o)
        If o(j) = cat Then
            CatIdx = j
            Exit Function
        End If
    Next
    CatIdx = 99
End Function

Private Function FixIn(ByVal cat As String) As String
    Select Case cat
        Case "TDS TENSION (MG&E A5)", "MG&E GUY TYPE", "SUMMARY vs ANALYSIS": FixIn = "O-Calc"
        Case "POLE SIZE MISMATCH", "TDS HOA MISMATCH WITH LOADING", "COMM HOA MISMATCH WITH LOADING", "PWR HOA MISMATCH WITH LOADING", _
             "TDS GUY VITAL vs O-CALC", "LOADING LOCATION": FixIn = "O-Calc / Vital"
        Case "CLEARANCE IN LOADING (MG&E 4b/4c)": FixIn = "Design (MR) / O-Calc"
        Case "PWR-COMM < 40"" (MG&E 4c)", "MIDSPAN PWR-COMM < 30"" (MG&E 4d / NESC 235C)", "COMM-COMM < 12""", "SINGLE-SPAN RESAG (MG&E A5)": FixIn = "Design (MR)"
        Case "POLE FAILS LOADING", "GUY/ANCHOR OVER 100%": FixIn = "Design"
        Case "COMM MIDSPAN < 9'6"" (NESC 232 / MG&E 4a)": FixIn = "Vital (pre-existing)"
        Case Else: FixIn = "Vital"
    End Select
End Function

Private Function IsOCalcCat(ByVal cat As String) As Boolean
    Select Case cat
        Case "POLE SIZE MISMATCH", "LOADING LOCATION", "TDS HOA MISMATCH WITH LOADING", "COMM HOA MISMATCH WITH LOADING", "PWR HOA MISMATCH WITH LOADING", _
             "TDS GUY VITAL vs O-CALC", "MG&E GUY TYPE", "CLEARANCE IN LOADING (MG&E 4b/4c)", "POLE FAILS LOADING", "GUY/ANCHOR OVER 100%", "SUMMARY vs ANALYSIS"
            IsOCalcCat = True
    End Select
End Function

Private Function ItemVal(ByVal i As Long) As Variant
    If RxTest(PItem(i), "^\d+$") Then ItemVal = CLng(PItem(i)) Else ItemVal = PItem(i)
End Function

Private Function OName(ByVal o As Long) As String
    If o > 0 Then OName = OPid(o) Else OName = ""
End Function

' final list: per pole (sheet order), findings de-duplicated and sorted by category order
Private Sub BuildFinal(ByRef idx() As Long, ByRef n As Long)
    Dim i As Long, f As Long, q As Long, r As Long, seen As Object, key As String, tmp As Long, st As Long
    ReDim idx(1 To NF + 1)
    n = 0
    For i = 1 To NP
        Set seen = NewDict()
        st = n + 1
        For f = 1 To NF
            If FPole(f) = i And FCat(f) <> "" Then
                key = FCat(f) & Chr(9) & FText(f)
                If Not seen.Exists(key) Then
                    seen.Add key, 1
                    n = n + 1
                    idx(n) = f
                    ' stable insertion by category order within the pole
                    q = n
                    Do While q > st
                        If CatIdx(FCat(idx(q - 1))) <= CatIdx(FCat(f)) Then Exit Do
                        tmp = idx(q - 1)
                        idx(q - 1) = idx(q)
                        idx(q) = tmp
                        q = q - 1
                    Loop
                End If
            End If
        Next
    Next
End Sub

Private Sub StyleHeader(ByVal rng As Object)
    rng.Font.Bold = True
    rng.Font.Color = RGB(255, 255, 255)
    rng.Interior.Color = RGB(48, 84, 150)
    rng.WrapText = True
    rng.VerticalAlignment = -4160          ' xlTop
End Sub

Private Function HasPoleHeader(ByVal ws As Object) As Boolean
    Dim r As Long
    For r = 1 To 11
        If LCase(Left(PyStrip(S(ws.Cells(r, 2).Value)), 6)) = "pole #" Then
            HasPoleHeader = True
            Exit Function
        End If
    Next
End Function

Private Function NewSheet(ByVal wb As Object, ByVal name As String, ByVal after As Object) As Object
    Dim ws As Object
    On Error Resume Next
    Set ws = wb.Worksheets(name)
    On Error GoTo 0
    If Not ws Is Nothing Then
        Application.DisplayAlerts = False
        ws.Delete
        Application.DisplayAlerts = True
    End If
    If after Is Nothing Then
        Set ws = wb.Worksheets.Add(wb.Worksheets(1))
    Else
        Set ws = wb.Worksheets.Add(, after)
    End If
    ws.Name = name
    Set NewSheet = ws
End Function

Private Sub SetWidths(ByVal ws As Object, ByVal widths As Variant)
    Dim j As Long
    For j = 0 To UBound(widths)
        ws.Columns(j + 1).ColumnWidth = widths(j)
    Next
End Sub

Private Sub PutRow(ByVal ws As Object, ByVal r As Long, ByVal vals As Variant)
    Dim j As Long
    For j = 0 To UBound(vals)
        If Not IsEmpty(vals(j)) Then ws.Cells(r, j + 1).Value = vals(j)
    Next
End Sub

Private Function WriteOutput(ByVal wb As Object, ByVal vws As Object, ByVal hdrRow As Long, ByVal inputsTxt As String) As Long
    Dim fin() As Long, nfin As Long, i As Long, f As Long, j As Long, r As Long, cats As Variant, c As Long, q As Long
    Dim ws As Object, sm As Object, txt As String, cnt() As Long, nf2() As Long, items() As String, withF As Object, cat As String
    BuildFinal fin, nfin
    cats = CatOrder()
    ReDim cnt(0 To UBound(cats) + 1): ReDim nf2(0 To UBound(cats) + 1): ReDim items(0 To UBound(cats) + 1)
    Dim poleSeen As Object
    Set poleSeen = NewDict()
    Set withF = NewDict()
    For j = 1 To nfin
        f = fin(j)
        c = CatIdx(FCat(f))
        If c > UBound(cats) Then c = UBound(cats)
        nf2(c) = nf2(c) + 1
        If Not poleSeen.Exists(c & "|" & FPole(f)) Then
            poleSeen.Add c & "|" & FPole(f), 1
            cnt(c) = cnt(c) + 1
        End If
        If Not withF.Exists(CStr(FPole(f))) Then withF.Add CStr(FPole(f)), 1
    Next

    ' item lists per category, sorted like the team's pivot (by length of item #, then item #)
    Dim ilist() As String, ni As Long, x As String, qq As Long
    For c = 0 To UBound(cats)
        If nf2(c) > 0 Then
            ni = 0
            ReDim ilist(1 To nfin + 1)
            For j = 1 To nfin
                If CatIdx(FCat(fin(j))) = c Or (c = UBound(cats) And CatIdx(FCat(fin(j))) > UBound(cats)) Then AddUnique ilist, ni, KItem(FPole(fin(j)))
            Next
            For qq = 2 To ni
                x = ilist(qq)
                q = qq - 1
                Do While q >= 1
                    If Len(Split(ilist(q) & ".", ".")(0)) < Len(Split(x & ".", ".")(0)) Then Exit Do
                    If Len(Split(ilist(q) & ".", ".")(0)) = Len(Split(x & ".", ".")(0)) And StrComp(ilist(q), x, vbBinaryCompare) <= 0 Then Exit Do
                    ilist(q + 1) = ilist(q)
                    q = q - 1
                Loop
                ilist(q + 1) = x
            Next
            items(c) = ""
            For qq = 1 To ni
                If qq > 1 Then items(c) = items(c) & ", "
                items(c) = items(c) & ilist(qq)
            Next
        End If
    Next

    ' ---- QC FINDINGS column on the Vital sheet ----
    Dim qcol As Long, data, lastC As Long, rr As Long, cc As Long
    For cc = 1 To vws.UsedRange.Column + vws.UsedRange.Columns.Count - 1
        If PyStrip(S(vws.Cells(hdrRow, cc).Value)) = "QC FINDINGS" Then qcol = cc
    Next
    If qcol = 0 Then
        data = vws.UsedRange.Value
        For rr = 1 To UBound(data, 1)
            For cc = UBound(data, 2) To 1 Step -1
                If cc <= lastC Then Exit For
                If PyStrip(S(data(rr, cc))) <> "" Then
                    lastC = cc
                    Exit For
                End If
            Next
        Next
        qcol = vws.UsedRange.Column + lastC
    End If
    vws.Cells(hdrRow, qcol).Value = "QC FINDINGS"
    StyleHeader vws.Cells(hdrRow, qcol)
    vws.Columns(qcol).ColumnWidth = 80
    For i = 1 To NP
        txt = ""
        For j = 1 To nfin
            If FPole(fin(j)) = i Then
                If txt <> "" Then txt = txt & vbLf
                txt = txt & FCat(fin(j)) & ": " & FText(fin(j))
            End If
        Next
        If txt = "" Then txt = "QC OK - NO VIOLATIONS FOUND"
        vws.Cells(PRow(i), qcol).Value = txt
        vws.Cells(PRow(i), qcol).WrapText = True
        vws.Cells(PRow(i), qcol).VerticalAlignment = -4160
    Next

    ' ---- QC_Summary ----
    Set sm = NewSheet(wb, "QC_Summary", Nothing)
    sm.Cells(1, 1).Value = "MG&E pole attachment QC - TDS (pre-submittal check)"
    sm.Cells(1, 1).Font.Bold = True
    sm.Cells(1, 1).Font.Size = 14
    sm.Cells(2, 1).Value = "Poles checked: " & NP & "   Poles with findings: " & withF.Count
    sm.Cells(3, 1).Value = inputsTxt
    sm.Cells(4, 1).Value = "Category"
    sm.Cells(4, 2).Value = "Poles"
    sm.Cells(4, 3).Value = "Fix in"
    StyleHeader sm.Range("A4:C4")
    r = 5
    For c = 0 To UBound(cats)
        If nf2(c) > 0 Then
            sm.Cells(r, 1).Value = cats(c)
            sm.Cells(r, 2).Value = cnt(c)
            sm.Cells(r, 3).Value = FixIn(cats(c))
            r = r + 1
        End If
    Next
    r = r + 1
    sm.Cells(r, 1).Value = "Application-level items (MG&E Joint Construction Make-Ready Review)"
    sm.Cells(r, 1).Font.Bold = True
    r = r + 1
    Dim fixed, it
    fixed = Array( _
        "A4: TDS proposed midspan heights and the mid-span summary report with SpanMaster/CommScope sag-tension charts (NESC Heavy and 120 F) must be in the submittal - required to verify 30"" in-span clearance (Field 4d).", _
        "A7: O-Calc Pro .pplx pole files must be supplied for all structures and guying (not only PDF reports).", _
        "A6: include a summary sheet of overloaded poles / guying issues (cause and who caused it).", _
        "A9: proposed TDS risers and guy/anchor locations must be shown; every new TDS guy in O-Calc must be listed in the Vital.", _
        "Field 4b: streetlight clearance is checked at 40"" (ungrounded); 12"" applies only if the fixture is grounded - say which.", _
        "Field 3/5: down guy insulators (required in all down guys) and guying/anchoring issues of other utilities must be noted.", _
        "A10: Grade C unless the pole crosses a railroad, rail-trail, state/US highway or navigable water (Grade B).", _
        "A8: setting depth 10% + 2' for new/replacement poles; existing poles are modeled from the measured height above ground.")
    For Each it In fixed
        sm.Cells(r, 1).Value = it
        r = r + 1
    Next
    For Each it In AppExtra
        sm.Cells(r, 1).Value = it
        sm.Cells(r, 1).Font.Color = RGB(192, 0, 0)
        r = r + 1
    Next
    SetWidths sm, Array(60, 8, 22)

    ' ---- Pivot_By_Error ----
    Set ws = NewSheet(wb, "Pivot_By_Error", sm)
    PutRow ws, 1, Array("Error", "Fix in", "# Poles", "# Findings", "Vital items")
    StyleHeader ws.Range("A1:E1")
    r = 2
    For c = 0 To UBound(cats)
        If nf2(c) > 0 Then
            PutRow ws, r, Array(cats(c), FixIn(cats(c)), cnt(c), nf2(c), items(c))
            r = r + 1
        End If
    Next
    r = r + 1
    ws.Cells(r, 1).Value = "DETAIL BY ERROR"
    ws.Cells(r, 1).Font.Bold = True
    r = r + 1
    For c = 0 To UBound(cats)
        If nf2(c) > 0 Then
            PutRow ws, r, Array(cats(c), FixIn(cats(c)))
            ws.Range(ws.Cells(r, 1), ws.Cells(r, 2)).Font.Bold = True
            r = r + 1
            For j = 1 To nfin
                f = fin(j)
                If CatIdx(FCat(f)) = c Then
                    PutRow ws, r, Array(Empty, "Item " & KItem(FPole(f)), OName(LocPid(FPole(f))), PPole(FPole(f)), FText(f))
                    r = r + 1
                End If
            Next
        End If
    Next
    SetWidths ws, Array(44, 20, 12, 13, 120)

    ' ---- Pivot_By_Pole ----
    Dim pp As Object, used() As Long, nu As Long, ord() As Long, tot As Long
    Set pp = NewSheet(wb, "Pivot_By_Pole", ws)
    ReDim used(0 To UBound(cats))
    For c = 0 To UBound(cats)
        If nf2(c) > 0 Then
            used(nu) = c
            nu = nu + 1
        End If
    Next
    PutRow pp, 1, Array("Vital Row", "Item", "O-Calc PoleID", "Pole #", "Total")
    For q = 0 To nu - 1
        pp.Cells(1, 6 + q).Value = cats(used(q))
    Next
    StyleHeader pp.Range(pp.Cells(1, 1), pp.Cells(1, 5 + nu))
    ReDim ord(1 To NP)
    For i = 1 To NP
        ord(i) = i
    Next
    For i = 2 To NP                  ' sort by (length of item #, item #)
        j = ord(i)
        q = i - 1
        Do While q >= 1
            If ItemKeyLE(ord(q), j) Then Exit Do
            ord(q + 1) = ord(q)
            q = q - 1
        Loop
        ord(q + 1) = j
    Next
    r = 2
    For q = 1 To NP
        i = ord(q)
        tot = 0
        PutRow pp, r, Array(PRow(i), ItemVal(i), OName(LocPid(i)), PPole(i))
        For c = 0 To nu - 1
            Dim k2 As Long
            k2 = 0
            For j = 1 To nfin
                If FPole(fin(j)) = i And CatIdx(FCat(fin(j))) = used(c) Then k2 = k2 + 1
            Next
            If k2 > 0 Then pp.Cells(r, 6 + c).Value = k2
            tot = tot + k2
        Next
        pp.Cells(r, 5).Value = tot
        r = r + 1
    Next
    pp.Cells(r, 4).Value = "TOTAL POLES"
    pp.Cells(r, 5).Formula = "=COUNTIF(E2:E" & (r - 1) & ","">0"")"
    For c = 0 To nu - 1
        pp.Cells(r, 6 + c).Formula = "=COUNTA(" & ColLetter(6 + c) & "2:" & ColLetter(6 + c) & (r - 1) & ")"
    Next
    pp.Rows(r).Font.Bold = True
    SetWidths pp, Array(7, 7, 12, 13, 7)

    ' ---- OCalc_Fix_List ----
    Dim ofl As Object, ol() As Long, no2 As Long, lastKey As String, nfix As Long, key As String
    Set ofl = NewSheet(wb, "OCalc_Fix_List", pp)
    PutRow ofl, 1, Array("O-Calc PoleID", "Item", "Pole #", "Vital Row", "# Fixes", "Error", "What to change / verify", "Done")
    StyleHeader ofl.Range("A1:H1")
    ReDim ol(1 To nfin + 1)
    For j = 1 To nfin
        If IsOCalcCat(FCat(fin(j))) Then
            no2 = no2 + 1
            ol(no2) = fin(j)
            q = no2
            Do While q > 1                         ' sort by (O-Calc pole, Vital row, category)
                If OclKeyLE(ol(q - 1), ol(q)) Then Exit Do
                f = ol(q - 1)
                ol(q - 1) = ol(q)
                ol(q) = f
                q = q - 1
            Loop
        End If
    Next
    r = 2
    For j = 1 To no2
        f = ol(j)
        key = OName(LocPid(FPole(f))) & "|" & PRow(FPole(f))
        PutRow ofl, r, Array(OName(LocPid(FPole(f))), ItemVal(FPole(f)), PPole(FPole(f)), PRow(FPole(f)), Empty, FCat(f), FText(f))
        If key <> lastKey Then
            nfix = 0
            For q = 1 To no2
                If OName(LocPid(FPole(ol(q)))) & "|" & PRow(FPole(ol(q))) = key Then nfix = nfix + 1
            Next
            ofl.Cells(r, 5).Value = nfix
            lastKey = key
        End If
        r = r + 1
    Next
    SetWidths ofl, Array(13, 7, 13, 8, 8, 34, 110, 7)

    ' ---- Midspan_PWR_COMM ----
    Dim ms As Object, mr
    Set ms = NewSheet(wb, "Midspan_PWR_COMM", ofl)
    PutRow ms, 1, Array("Row", "Item", "Pole #", "PWR midspan", "Highest comm midspan", "Comm owner", "Clearance (in)", "Short of 30"" (in)", "Span type", "Action / note to add")
    StyleHeader ms.Range("A1:J1")
    r = 2
    For Each mr In MidRows
        PutRow ms, r, Array(mr(0), IIf(RxTest(CStr(mr(1)), "^\d+$"), Val(mr(1)), mr(1)), mr(2), mr(3), mr(4), mr(5), mr(6), mr(7), mr(8), mr(9))
        Select Case mr(10)
            Case "orange": ms.Range(ms.Cells(r, 1), ms.Cells(r, 10)).Interior.Color = RGB(248, 203, 173)
            Case "yellow": ms.Range(ms.Cells(r, 1), ms.Cells(r, 10)).Interior.Color = RGB(255, 242, 204)
            Case "grey": ms.Range(ms.Cells(r, 1), ms.Cells(r, 10)).Interior.Color = RGB(217, 217, 217)
        End Select
        r = r + 1
    Next
    ms.Cells(r + 1, 3).Value = "Legend:"
    ms.Cells(r + 1, 4).Value = "Orange = D/W span (add D/W note)   Yellow = span type not labeled in Vital (add 'D/W' to the midspan line if it is a driveway)   Grey = midspan data error"
    SetWidths ms, Array(6, 7, 13, 12, 14, 12, 11, 11, 18, 80)

    ' ---- QC_Findings (after the Vital sheet) ----
    Dim qf As Object
    Set qf = NewSheet(wb, "QC_Findings", wb.Worksheets(wb.Worksheets.Count))
    PutRow qf, 1, Array("Row", "Item", "Pole #", "Category", "Finding", "Fix in")
    StyleHeader qf.Range("A1:F1")
    r = 2
    For j = 1 To nfin
        f = fin(j)
        PutRow qf, r, Array(PRow(FPole(f)), ItemVal(FPole(f)), PPole(FPole(f)), FCat(f), FText(f), FixIn(FCat(f)))
        r = r + 1
    Next
    SetWidths qf, Array(6, 8, 13, 34, 110, 20)
    ' sheet order: summary sheets, then the Vital sheet, then QC_Findings
    vws.Move , ms
    WriteOutput = nfin
End Function

Private Function ItemKeyLE(ByVal a As Long, ByVal b As Long) As Boolean
    Dim ka As String, kb As String, la As Long, lb As Long
    ka = KItem(a)
    kb = KItem(b)
    la = Len(Split(ka & ".", ".")(0))
    lb = Len(Split(kb & ".", ".")(0))
    If la <> lb Then
        ItemKeyLE = la < lb
    Else
        ItemKeyLE = StrComp(ka, kb, vbBinaryCompare) <= 0
    End If
End Function

Private Function OclKeyLE(ByVal fa As Long, ByVal fb As Long) As Boolean
    Dim a As String, b As String
    a = OName(LocPid(FPole(fa)))
    b = OName(LocPid(FPole(fb)))
    If a <> b Then
        OclKeyLE = StrComp(a, b, vbBinaryCompare) < 0
    ElseIf PRow(FPole(fa)) <> PRow(FPole(fb)) Then
        OclKeyLE = PRow(FPole(fa)) < PRow(FPole(fb))
    Else
        OclKeyLE = CatIdx(FCat(fa)) <= CatIdx(FCat(fb))
    End If
End Function

' =====================================================================================
'  Entry points
' =====================================================================================
Public Function RunQCCore(ByVal vitalPath As String, ByVal analysisPdf As String, ByVal summaryPdf As String, ByVal outPath As String) As String
    ' Runs the whole QC and saves outPath (a copy of the Vital with the QC sheets). Returns a one-line result.
    Dim wb As Object, vws As Object, hdr As Long, i As Long, numericH As Long, txt As String, inputsTxt As String, n As Long
    NF = 0
    ReDim FPole(1 To 256): ReDim FCat(1 To 256): ReDim FText(1 To 256)
    Set AppExtra = New Collection
    Set MidRows = New Collection
    NS = 0

    QCStage = "reading the Analysis Report"
    ParseAnalysis PdfToText(analysisPdf)
    If NO = 0 Then Err.Raise vbObjectError + 2, , "No 'Pole ID: ....pplx' pages found in the Analysis Report - is it an O-Calc Pro Analysis Report?"
    If summaryPdf <> "" Then
        QCStage = "reading the Summary Report"
        ParseSummary PdfToText(summaryPdf)
        If NS = 0 Then Err.Raise vbObjectError + 3, , "No poles found in the Summary Report - is it an O-Calc Pro Summary Report?"
    End If

    QCStage = "opening the Vital"
    FileCopy vitalPath, outPath
    SetAttr outPath, vbNormal           ' a read-only source gives a read-only copy
    Set wb = Workbooks.Open(outPath)
    On Error Resume Next
    Set vws = wb.Worksheets("Sheet1")
    On Error GoTo 0
    If Not vws Is Nothing Then
        If Not HasPoleHeader(vws) Then Set vws = Nothing
    End If
    ' the Vital sheet is the one with the "Pole #" header (designers sometimes keep QC sheets in front of it)
    If vws Is Nothing Then
        Dim sh As Object
        For Each sh In wb.Worksheets
            If HasPoleHeader(sh) Then
                Set vws = sh
                Exit For
            End If
        Next
    End If
    If vws Is Nothing Then Set vws = wb.Worksheets(1)
    hdr = LoadVital(vws)
    If NP = 0 Then Err.Raise vbObjectError + 4, , "No pole rows found under the header row on sheet " & vws.Name

    For i = 1 To NP
        If Not IsBlank(PV(i, K_HEIGHT)) And VarType(PV(i, K_HEIGHT)) <> vbString Then numericH = numericH + 1
    Next
    QCStage = "Vital checks"
    VitalChecks numericH > NP / 2
    QCStage = "matching poles"
    MatchPoles
    QCStage = "O-Calc checks"
    OCalcChecks
    TeamMap
    QCStage = "team checks"
    TeamChecks
    QCStage = "Summary checks"
    SummaryChecks
    QCStage = "application-level items"
    AppLevel vws, hdr

    inputsTxt = "Vital: " & FileName(vitalPath) & "   Analysis: " & FileName(analysisPdf) & " (" & NO & " poles)" & _
                IIf(summaryPdf <> "", "   Summary: " & FileName(summaryPdf) & " (" & NS & " poles)", "   Summary: not given") & _
                "   Run: " & Year(Now) & "-" & Right("0" & Month(Now), 2) & "-" & Right("0" & Day(Now), 2) & " " & Right("0" & Hour(Now), 2) & ":" & Right("0" & Minute(Now), 2)
    QCStage = "writing the QC sheets"
    n = WriteOutput(wb, vws, hdr, inputsTxt)
    wb.Worksheets("QC_Summary").Activate
    wb.Save
    RunQCCore = n & " findings on " & NP & " poles"
End Function

Private Function FileName(ByVal p As String) As String
    Dim k As Long
    k = InStrRev(Replace(p, "/", "\"), "\")
    FileName = Mid(p, k + 1)
End Function

Public Sub RunQC()
    ' button macro: pick the three files, run, open the result
    Dim v, a, s0, outPath As String, res As String, baseW As String
    On Error GoTo bad
    v = Application.GetOpenFilename("Vital Pole Data Sheet (*.xlsx;*.xlsm),*.xlsx;*.xlsm", , "1 of 3 - Select the Vital Pole Data Sheet")
    If VarType(v) = vbBoolean Then Exit Sub
    a = Application.GetOpenFilename("PDF (*.pdf),*.pdf", , "2 of 3 - Select the O-Calc ANALYSIS Report (PDF)")
    If VarType(a) = vbBoolean Then Exit Sub
    s0 = Application.GetOpenFilename("PDF (*.pdf),*.pdf", , "3 of 3 - Select the O-Calc SUMMARY Report (PDF) - Cancel to skip")
    If VarType(s0) = vbBoolean Then s0 = ""
    baseW = Left(v, InStrRev(v, ".") - 1)
    outPath = baseW & "_QC_checked.xlsx"
    If Dir(outPath) <> "" Then
        If MsgBox(FileName(outPath) & " already exists. Replace it?", vbYesNo + vbQuestion, "Pole QC") <> vbYes Then Exit Sub
        Kill outPath
    End If
    Application.ScreenUpdating = False
    Application.StatusBar = "Pole QC: reading the PDF reports..."
    res = RunQCCore(CStr(v), CStr(a), CStr(s0), outPath)
    Application.StatusBar = False
    Application.ScreenUpdating = True
    MsgBox "QC complete: " & res & "." & vbLf & vbLf & "Saved as:" & vbLf & outPath, vbInformation, "Pole QC"
    Exit Sub
bad:
    Application.StatusBar = False
    Application.ScreenUpdating = True
    MsgBox "QC stopped while " & QCStage & ":" & vbLf & Err.Description, vbExclamation, "Pole QC"
End Sub

Public Sub SetupToolSheet()
    ' one-time: builds the "QC Tool" sheet with instructions and a Run QC button in this workbook
    Dim ws As Object, b As Object, r As Long, it
    On Error Resume Next
    Set ws = ThisWorkbook.Worksheets("QC Tool")
    On Error GoTo 0
    If ws Is Nothing Then
        Set ws = ThisWorkbook.Worksheets.Add(ThisWorkbook.Worksheets(1))
        ws.Name = "QC Tool"
    End If
    ws.Cells.Clear
    For Each b In ws.Buttons
        b.Delete
    Next
    ws.Range("A1").Value = "MG&E Pole Attachment QC - TDS (pre-submittal check)"
    ws.Range("A1").Font.Bold = True
    ws.Range("A1").Font.Size = 16
    Set b = ws.Buttons.Add(ws.Range("A3").Left, ws.Range("A3").Top, 160, 36)
    b.Caption = "Run QC"
    b.OnAction = "RunQC"
    b.Font.Bold = True
    r = 6
    For Each it In Array( _
        "How to run", _
        "1. Keep pdftotext.exe in the same folder as this workbook (Xpdf command line tools, bin64 folder).", _
        "2. Click Run QC and pick, in order: the Vital Pole Data Sheet (.xlsx), the O-Calc ANALYSIS Report (PDF), the O-Calc SUMMARY Report (PDF, or Cancel to skip).", _
        "3. The result is saved next to the Vital as <Vital name>_QC_checked.xlsx and opens when done. Your Vital file is not changed.", _
        "", _
        "What the result contains", _
        "QC_Summary - poles with findings per category and application-level items (start here).", _
        "Pivot_By_Error / Pivot_By_Pole - the same findings grouped by error and by pole.", _
        "OCalc_Fix_List - what to change in the O-Calc models.", _
        "Midspan_PWR_COMM - power-to-comm midspan clearance under 30"" (MG&E 4d) and the note or make-ready needed.", _
        "Vital sheet - a QC FINDINGS column on every pole row (QC OK - NO VIOLATIONS FOUND when clean).", _
        "QC_Findings - one row per finding with where to fix it (Vital / O-Calc / Design).", _
        "", _
        "Fix every finding (or explain it in the notes) and run the QC again before you submit.")
        ws.Cells(r, 1).Value = it
        If it = "How to run" Or it = "What the result contains" Then ws.Cells(r, 1).Font.Bold = True
        r = r + 1
    Next
    ws.Columns(1).ColumnWidth = 140
    ws.Activate
End Sub
