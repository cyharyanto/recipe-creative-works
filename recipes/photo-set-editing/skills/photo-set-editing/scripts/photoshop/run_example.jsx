// Example runner. Put this file, xmpset.jsx, batch.jsx and the jobs file from make_jobs.py
// in one folder, then (Windows, or from WSL through powershell.exe):
//   $ps = New-Object -ComObject Photoshop.Application; $ps.DoJavaScriptFile('C:\path\run_example.jsx')
// The returned text is the per-job log. Test on 2 to 4 files first (make_jobs.py --only ...).
// var PREVIEW_ONLY = true;   // uncomment for fast 1600 px previews
#include "xmpset.jsx"
#include "jobs.jsx"
#include "batch.jsx"
