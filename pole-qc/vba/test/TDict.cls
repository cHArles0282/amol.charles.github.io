Option ClassModule
' Minimal Scripting.Dictionary stand-in (test only): Exists, Item, Add, Keys, Items, Count, Remove
Private K() As String
Private V() As Variant
Private N As Long

Private Function Idx(ByVal key) As Long
    Dim i As Long, s As String
    s = CStr(key)
    For i = 1 To N
        If K(i) = s Then Idx = i: Exit Function
    Next
    Idx = 0
End Function
Public Function Exists(ByVal key) As Boolean
    Exists = Idx(key) > 0
End Function
Public Sub Add(ByVal key, ByVal value)
    If Idx(key) > 0 Then Err.Raise 457
    N = N + 1
    ReDim Preserve K(1 To N): ReDim Preserve V(1 To N)
    K(N) = CStr(key)
    If IsObject(value) Then Set V(N) = value Else V(N) = value
End Sub
Public Function Item(ByVal key) As Variant
    Dim i As Long: i = Idx(key)
    If i = 0 Then Item = Empty: Exit Function
    If IsObject(V(i)) Then Set Item = V(i) Else Item = V(i)
End Function
Public Sub SetItem(ByVal key, ByVal value)
    Dim i As Long: i = Idx(key)
    If i = 0 Then Add key, value: Exit Sub
    If IsObject(value) Then Set V(i) = value Else V(i) = value
End Sub
Public Function Count() As Long
    Count = N
End Function
Public Function Keys() As Variant
    Dim a(), i As Long
    If N = 0 Then Keys = Array(): Exit Function
    ReDim a(0 To N - 1)
    For i = 1 To N: a(i - 1) = K(i): Next
    Keys = a
End Function
Public Sub Remove(ByVal key)
    Dim i As Long, j As Long
    i = Idx(key)
    If i = 0 Then Exit Sub
    For j = i To N - 1
        K(j) = K(j + 1)
        V(j) = V(j + 1)
    Next
    N = N - 1
End Sub
