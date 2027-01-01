"""Build the Linux interface locally from the unchanged upstream v2.8 archive."""

import argparse
import hashlib
import tempfile
import zipfile
from pathlib import Path
from urllib.request import urlopen

URL = "https://github.com/WuYan-JH/Wonder-Lantern-Z-fc/releases/download/v2.8/WonderLanternZfcTool-macOS-universal.zip"
SHA = "c0815b0c8da1444b2e5c2cb3139b53e194acc889837f14f3a82c1c81a5c7b4c3"
HTML_SHA = "05fb850332c071573d1b2ea14f3c9ccaf1d6fcf654f8e0086e3573a9ef697b83"
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument(
    "archive",
    nargs="?",
    type=Path,
    help="Local macOS v2.8 ZIP; otherwise download from upstream",
)
args = parser.parse_args()
with tempfile.TemporaryDirectory() as tmp:
    archive = args.archive
    if archive is None:
        print("Downloading Wonder Lantern Z fc v2.8 from WuYan-JH…", flush=True)
        archive = Path(tmp) / "mac.zip"
        with urlopen(URL, timeout=90) as response:
            archive.write_bytes(response.read(16 * 1024**2))
    if (
        archive.stat().st_size > 16 * 1024**2
        or hashlib.sha256(archive.read_bytes()).hexdigest() != SHA
    ):
        raise SystemExit(
            "Unexpected archive SHA-256. Check the upstream version. No files installed."
        )
    with zipfile.ZipFile(archive) as z:
        data = z.read("WonderLanternZfcTool")
    start = data.index(b"<!DOCTYPE html>")
    s = data[start : data.index(b"</html>", start) + 7].decode("utf8")


# Linux-specific changes to the offline UI. The upstream binary is never executed.
def section(start, end, text):
    global s
    i = s.index(start)
    s = s[:i] + text + s[s.index(end, i) :]


s = s.replace("<title>", "<title>Ubuntu · ").replace(" · Direct-ISP`", " · Ubuntu`")
s = s.replace(
    "const target = camDrive ? camDrive.path : state.nativeDefaultDir;",
    "const target = state.nativeDefaultDir;",
)
s = s.replace(
    "function nativeHeaders()",
    """function esc(value) {
  const node=document.createElement('span'); node.textContent=String(value);
  return node.innerHTML.replaceAll('"','&quot;');
}
function nativeHeaders()""",
)
s = (
    s.replace("d.path.replace(/\"/g, '&quot;')", "esc(d.path)")
    .replace(
        "state.nativeDefaultDir.replace(/\"/g, '&quot;')", "esc(state.nativeDefaultDir)"
    )
    .replace("${lbl}</button>", "${esc(lbl)}</button>")
)
for e in ["errMsg", "e.message || e", "x"]:
    s = s.replace("${" + e + "}</", "${esc(" + e + ")}</")
section("    try {\n      const es = new EventSource", "    setInterval(() =>", "")
section(
    "      if (state.nativeApi) {\n        $('cubeState')",
    "      if (!fit) {",
    """      $('cubeState').textContent = 'RGB65…';
      await new Promise(resolve => setTimeout(resolve,25));
""",
)
s = s.replace(
    "    const url = `/api/write?",
    """    const sdRoot=state.sdHandle.root;
    const check=await fetch('/api/exists?root='+encodeURIComponent(sdRoot)+'&rel='+encodeURIComponent(rel),{headers:nativeHeaders()});
    if (!check.ok) throw Error(await check.text());
    const {version}=await check.json();
    if(version && !confirm((state.lang==='zh'?'确认覆盖已有文件？':'Replace existing file?')+'\\n'+sdRoot+'/'+rel)) throw Error(state.lang==='zh'?'已取消覆盖':'Overwrite cancelled');
    const url = `/api/write?version=${encodeURIComponent(version)}&""",
).replace(
    "version)}&root=${encodeURIComponent(state.sdHandle.root)}",
    "version)}&root=${encodeURIComponent(sdRoot)}",
)
s = s.replace(
    "  if (!tasks.length) return;",
    """  if (!tasks.length) return;
  const outputRoot=state.sdHandle?.root;
  if (state.lutSrc==='builtin' && tasks.length<state.selectedIds.length &&
      !confirm(state.lang==='zh'?'剩余槽位不足，仅导出前 '+tasks.length+' 款？':'Only '+tasks.length+' slots available. Continue?')) return;""",
)
s = s.replace(
    "        await writeFileToSd(relPath, outBytes);",
    """        if(state.sdHandle.root!==outputRoot) throw Error('Output directory changed');
        await writeFileToSd(relPath, outBytes);""",
)
s = s.replace(
    "    const decoded = await ctx.decodeAudioData(arr);",
    """    let decoded;
    try { decoded=await ctx.decodeAudioData(arr.slice(0)); }
    catch(e) {
      const r=await fetch('/api/audio',{method:'POST',headers:nativeHeaders(),body:arr});
      if(!r.ok) throw Error(await r.text());
      decoded=await ctx.decodeAudioData(await r.arrayBuffer());
    }""",
)
s = s.replace(
    "await initNativeBridge();",
    """await initNativeBridge();
  if (!state.nativeApi) showToast('Linux 服务未连接，请重新打开应用 / Please relaunch the application');""",
)
s = s.replace("sd_mounted: '已挂载: '", "sd_mounted: '输出到 '").replace(
    "sd_mounted: 'Mounted: '", "sd_mounted: 'Output: '"
)
s = s.replace("选择 SD 卡根目录…", "选择文件夹或 SD 卡…").replace(
    "Select SD Card Root…", "Choose folder or SD card…"
)
s = s.replace("go_lut_write: '写入 SD 卡'", "go_lut_write: '导出到所选目录'").replace(
    "go_lut_write: 'Write to SD Card'", "go_lut_write: 'Export to folder'"
)
s = (
    s.replace("个 LUT 到 SD 卡", "个 LUT 到所选目录")
    .replace("已写入 ${p} 到 SD 卡", "已导出 ${p} 到所选目录")
    .replace(" to SD card`", " to the selected folder`")
)
s = s.replace("已刷新 SD 卡槽位状态", "已刷新槽位状态").replace(
    "SD card slots refreshed", "Slots refreshed"
)
s = s.replace(
    "localStorage.setItem('wl_zfc_prefs', JSON.stringify({",
    "const prefs = JSON.stringify({",
).replace(
    "exportMode: state.exportMode\n    }));",
    """exportMode: state.exportMode
    });
    localStorage.setItem('wl_zfc_prefs',prefs);
    if (state.nativeApi) fetch('/api/prefs',{method:'POST',headers:nativeHeaders(),body:prefs}).catch(()=>{});""",
)
s = s.replace(
    "    await refreshNativeDrives(true);",
    """    if(info.prefs) {
      localStorage.setItem('wl_zfc_prefs',JSON.stringify(info.prefs));
      loadPrefs();
      updateAllUI();
    }
    await refreshNativeDrives(true);""",
)
s = s.replace(
    "  if (!tasks.length) return;",
    """  if (!tasks.length) return;
  const initialMode = state.exportMode, initialCam = state.cam;""",
)
s = s.replace(
    "      const relPath = [state.cam, 'LUT', fname];",
    "      const relPath = [initialCam, 'LUT', fname];",
)
i = s.index("      const relPath = [initialCam")
j = s.index("      written.push(", i)
s = s[:i] + s[i:j].replace("state.exportMode", "initialMode") + s[j:]
s = s.replace(
    "  const outputRoot=state.sdHandle?.root;",
    """  const outputRoot=state.sdHandle?.root;
  if(state.nativeDrives.some(d=>d.path===outputRoot) && !confirm((state.lang==='zh'?'写入存储卡？':'Write to card?')+'\\n'+outputRoot+'/'+initialCam+'/LUT/ · '+tasks.length+' LUT')) return;""",
)
s = s.replace(
    "      await writeFileToSd(slotObj.rel, wav);",
    """      if(state.nativeDrives.some(d=>d.path===state.sdHandle.root) && !confirm((state.lang==='zh'?'写入存储卡？':'Write to card?')+'\\n'+state.sdHandle.root+'/'+slotObj.rel.join('/'))) return;
      await writeFileToSd(slotObj.rel, wav);""",
)
if hashlib.sha256(s.encode()).hexdigest() != HTML_SHA:
    raise SystemExit("Unexpected UI output. No files installed.")
dest = Path(__file__).resolve().with_name("index.html")
with tempfile.NamedTemporaryFile(dir=dest.parent, delete=False) as f:
    f.write(s.encode())
Path(f.name).replace(dest)
print("Prepared", dest)
