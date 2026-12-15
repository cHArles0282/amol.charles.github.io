' Test-only platform layer for LibreOffice (no Scripting.Dictionary / VBScript.RegExp there).
Public RxLastPos As Long
Private TS As Object

Private Function Searcher(ByVal pat As String, ByVal ic As Boolean) As Object
    Dim o As New com.sun.star.util.SearchOptions2
    o.AlgorithmType2 = 2
    o.searchString = pat
    If ic Then o.transliterateFlags = 256
    Dim t As Object
    Set t = CreateUnoService("com.sun.star.util.TextSearch2")
    t.setOptions2 o
    Set Searcher = t
End Function

' one match from position st (0-based); returns Empty or array(0..n)
Private Function FindFrom(t As Object, ByVal s As String, ByVal st As Long, ByRef mEnd As Long) As Variant
    Dim r: r = t.searchForward(s, st, Len(s))
    If r.subRegExpressions = 0 Then FindFrom = Empty: Exit Function
    Dim n As Long, i As Long, out(), so, eo
    so = r.startOffset: eo = r.endOffset
    n = r.subRegExpressions - 1
    ReDim out(0 To n)
    For i = 0 To n
        If so(i) < 0 Then
            out(i) = ""
        Else
            out(i) = Mid(s, so(i) + 1, eo(i) - so(i))
        End If
    Next
    RxLastPos = so(0)
    mEnd = eo(0)
    FindFrom = out
End Function

Public Function RxFind(ByVal s As String, ByVal pat As String, Optional ByVal ic As Boolean = False) As Variant
    Dim e As Long
    If Len(s) = 0 Then RxFind = Empty: Exit Function
    RxFind = FindFrom(Searcher(pat, ic), s, 0, e)
End Function

Public Function RxTest(ByVal s As String, ByVal pat As String, Optional ByVal ic As Boolean = False) As Boolean
    RxTest = Not IsEmpty(RxFind(s, pat, ic))
End Function

Public Function RxAll(ByVal s As String, ByVal pat As String, Optional ByVal ic As Boolean = False) As Collection
    Dim c As New Collection, t As Object, st As Long, e As Long, m
    Set RxAll = c
    If Len(s) = 0 Then Exit Function
    Set t = Searcher(pat, ic)
    Do While st <= Len(s)
        m = FindFrom(t, s, st, e)
        If IsEmpty(m) Then Exit Do
        c.Add m
        If e > st Then st = e Else st = st + 1
        If e <= RxLastPos Then st = RxLastPos + 1
    Loop
End Function

Public Function RxReplace(ByVal s As String, ByVal pat As String, ByVal repl As String, Optional ByVal ic As Boolean = False) As String
    ' replacement supports $1..$9 only
    Dim t As Object, st As Long, e As Long, m, out As String, r As String, i As Long
    If Len(s) = 0 Then RxReplace = s: Exit Function
    Set t = Searcher(pat, ic)
    Do
        m = FindFrom(t, s, st, e)
        If IsEmpty(m) Then Exit Do
        r = repl
        For i = UBound(m) To 1 Step -1
            r = Replace(r, "$" & i, m(i))
        Next
        out = out & Mid(s, st + 1, RxLastPos - st) & r
        If e > RxLastPos Then
            st = e
        Else
            If RxLastPos < Len(s) Then out = out & Mid(s, RxLastPos + 1, 1)
            st = RxLastPos + 1
        End If
        If st >= Len(s) Then Exit Do
    Loop
    If st < Len(s) Then out = out & Mid(s, st + 1)
    RxReplace = out
End Function

Public Function NewDict() As Object
    Set NewDict = New TDict
End Function

Public Function PdfToText(ByVal pdf As String) As String
    ' test: the harness writes <pdf>.txt next to it with pdftotext -layout -enc Latin1
    PdfToText = ReadTextFile(pdf & ".txt")
End Function

Public Sub DSet(ByVal d As Object, ByVal key As Variant, ByVal value As Variant)
    d.SetItem key, value
End Sub

Public Function ReadTextFile(ByVal path As String) As String
    Dim f As Integer, ln As String, parts As New Collection, i As Long, out() As String
    f = FreeFile
    Open path For Input As #f
    Do While Not EOF(f)
        Line Input #f, ln
        parts.Add ln
    Loop
    Close #f
    ReDim out(0 To parts.Count - 1)
    For i = 1 To parts.Count: out(i - 1) = parts(i): Next
    ReadTextFile = Join(out, vbLf)
End Function
