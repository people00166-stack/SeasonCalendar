# Move one desktop icon to (X,Y) physical pixels.  usage: place_icon.ps1 -Path <lnk> -X 2200 -Y 700 [-Get]
param([string]$Path, [int]$X = 0, [int]$Y = 0, [switch]$Get, [switch]$Center)
$src = @"
using System;
using System.Runtime.InteropServices;
public static class DeskIcon {
  [StructLayout(LayoutKind.Sequential)] public struct POINT { public int x; public int y; }
  [ComImport, Guid("6D5140C1-7436-11CE-8034-00AA006009FA"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
  interface IServiceProvider { [return: MarshalAs(UnmanagedType.IUnknown)] object QueryService(ref Guid sid, ref Guid iid); }
  [ComImport, Guid("000214E2-0000-0000-C000-000000000046"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
  interface IShellBrowser {
    void GetWindow(out IntPtr h); void ContextSensitiveHelp(int f); void InsertMenusSB(IntPtr a, IntPtr b);
    void SetMenuSB(IntPtr a, IntPtr b, IntPtr c); void RemoveMenusSB(IntPtr a); void SetStatusTextSB(IntPtr a);
    void EnableModelessSB(int f); void TranslateAcceleratorSB(IntPtr a, short b); void BrowseObject(IntPtr p, uint f);
    void GetViewStateStream(uint m, out IntPtr s); void GetControlWindow(uint id, out IntPtr h);
    void SendControlMsg(uint id, uint msg, IntPtr w, IntPtr l, out IntPtr r);
    [return: MarshalAs(UnmanagedType.IUnknown)] object QueryActiveShellView();
  }
  [ComImport, Guid("cde725b0-ccc9-4519-917e-325d72fab4ce"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
  interface IFolderView {
    void GetCurrentViewMode(out uint m); void SetCurrentViewMode(uint m);
    void GetFolder(ref Guid riid, out IntPtr ppv); void Item(int i, out IntPtr pidl); void ItemCount(uint f, out int c);
    void Items(uint f, ref Guid riid, out IntPtr ppv); void GetSelectionMarkedItem(out int i); void GetFocusedItem(out int i);
    void GetItemPosition(IntPtr pidl, out POINT pt); void GetSpacing(ref POINT pt); void GetDefaultSpacing(out POINT pt);
    [PreserveSig] int GetAutoArrange(); void SelectItem(int i, uint f);
    void SelectAndPositionItems(uint cidl, [MarshalAs(UnmanagedType.LPArray)] IntPtr[] apidl, [MarshalAs(UnmanagedType.LPArray)] POINT[] apt, uint f);
  }
  [DllImport("shell32.dll", CharSet = CharSet.Unicode)] static extern int SHParseDisplayName(string name, IntPtr bc, out IntPtr pidl, uint a, out uint o);
  [DllImport("shell32.dll")] static extern IntPtr ILFindLastID(IntPtr pidl);
  [DllImport("ole32.dll")] static extern void CoTaskMemFree(IntPtr p);
  [DllImport("user32.dll")] static extern bool SetProcessDPIAware();

  static IFolderView View() {
    SetProcessDPIAware();
    Type t = Type.GetTypeFromCLSID(new Guid("9BA05972-F6A8-11CF-A442-00A0C90A8F39"));
    object sw = Activator.CreateInstance(t);
    object[] args = new object[] { 0, Type.Missing, 8, 0, 1 };
    var pm = new System.Reflection.ParameterModifier(5); pm[3] = true;
    object disp = t.InvokeMember("FindWindowSW", System.Reflection.BindingFlags.InvokeMethod, null, sw, args,
                                 new System.Reflection.ParameterModifier[] { pm }, null, null);
    Guid sidTop = new Guid("4C96BE40-915C-11CF-99D3-00AA004AE837"), iidSB = typeof(IShellBrowser).GUID;
    var sb = (IShellBrowser)((IServiceProvider)disp).QueryService(ref sidTop, ref iidSB);
    return (IFolderView)sb.QueryActiveShellView();
  }
  public static string Run(string path, int x, int y, bool get, bool center) {
    IFolderView fv = View();
    if (center) { POINT s0 = new POINT(); fv.GetSpacing(ref s0); x -= s0.x / 2; y -= s0.y / 2; }
    IntPtr abs; uint o;
    int hr = SHParseDisplayName(path, IntPtr.Zero, out abs, 0, out o);
    if (hr != 0) return "parse fail " + hr;
    IntPtr child = ILFindLastID(abs);
    POINT p;
    if (!get) {
      POINT[] pts = new POINT[] { new POINT { x = x, y = y } };
      fv.SelectAndPositionItems(1, new IntPtr[] { child }, pts, 0x80);
    }
    fv.GetItemPosition(child, out p);
    POINT sp = new POINT(); fv.GetSpacing(ref sp);
    CoTaskMemFree(abs);
    return p.x + "," + p.y + " spacing=" + sp.x + "," + sp.y + " autoarrange=" + (fv.GetAutoArrange() == 0);
  }
}
"@
Add-Type -TypeDefinition $src -Language CSharp
[DeskIcon]::Run($Path, $X, $Y, [bool]$Get, [bool]$Center)
