"""Apply effects to test clips inside Resolve and export frames.

usage: test_in_resolve.py <effect numbers, e.g. 1,2,5 or all> [frames, e.g. 9,36]
Reads stills from /tmp/khamfx/in/eNN/, writes PNGs to /tmp/khamfx/out/.
"""
import hashlib
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build

exec(open('/tmp/khamfx/rs.py').read())

nums = range(1, 31) if sys.argv[1] == 'all' else [int(x) for x in sys.argv[1].split(',')]
frames = [int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else '0,9,16,36,60,108').split(',')]

OVERRIDES = {14: {"MLeft": 0.26}, 23: {"Figure": 0.95}, 30: {"MThr": 0.76}}
# extra control values for a run, e.g. OV='{"1": {"TxSiz": 0.6}}'
for k, v in json.loads(os.environ.get('OV', '{}')).items():
    OVERRIDES.setdefault(int(k), {}).update(v)

p = project()
mp = p.GetMediaPool()
resolve.OpenPage('edit')
for i in nums:
    name = 'fx%02d' % i
    for k in range(1, p.GetTimelineCount() + 1):
        old = p.GetTimelineByIndex(k)
        if old and old.GetName() == name:
            mp.DeleteTimelines([old])
            break
    clip = mp.ImportMedia(['/tmp/khamfx/in/e%02d/clip%02d.png' % (i, i)])[0]
    tl = mp.CreateEmptyTimeline(name)
    p.SetCurrentTimeline(tl)
    mp.AppendToTimeline([{'mediaPoolItem': clip, 'startFrame': 0, 'endFrame': 120}])
    item = tl.GetItemListInTrack('video', 1)[0]
    item.AddFusionComp()
    path = os.path.join(build.OUT, build.title(i) + '.setting')
    tl.SetCurrentTimecode('01:00:00:00')
    resolve.OpenPage('fusion')
    time.sleep(1.0)
    comp = resolve.Fusion().GetCurrentComp()
    log = '/tmp/khamfx/paste.txt'
    tweak = ' '.join('t2.%s = %s' % kv for kv in OVERRIDES.get(i, {}).items())
    comp.Execute('''
        comp:Lock()
        local ok = comp:Paste(bmd.readfile("%s"))
        local t = comp:FindTool("%s")
        if t then
            t.MainInput1 = comp:FindTool("MediaIn1").Output
            comp:FindTool("MediaOut1").Input = t.Output1
        end
        comp:Unlock()
        local t2 = comp:FindTool("Ctrl") %s
        if t then
            -- reconnect outside the lock so the timeline picks up the change
            comp:FindTool("MediaOut1").Input = nil
            comp:FindTool("MediaOut1").Input = t.Output1
        end
        local f = io.open("%s", "w"); f:write(tostring(ok), " ", tostring(t ~= nil)); f:close()
    ''' % (path, build.node_name(i), tweak, log))
    time.sleep(0.5)
    status = open(log).read()
    resolve.OpenPage('edit')
    time.sleep(0.5)
    start = tl.GetStartFrame()
    t0 = time.time()
    done = []
    for f in frames:
        tc = '01:00:%02d:%02d' % (f // 24, f % 24)
        tl.SetCurrentTimecode(tc)
        out = '/tmp/khamfx/out/%02d_%d.png' % (i, f)
        # Resolve can hand back the previous picture: wait until two exports agree
        last, ok = None, False
        for attempt in range(8):
            time.sleep(0.5)
            if os.path.exists(out):
                os.remove(out)
            ok = bool(p.ExportCurrentFrameAsStill(out))
            digest = hashlib.sha1(open(out, 'rb').read()).hexdigest() if ok else None
            if digest and digest == last:
                break
            last = digest
        else:
            print('  unstable frame', i, f, flush=True)
        done.append(ok)
    print(i, build.title(i), 'dur', item.GetDuration(), 'pasted', status, 'ok', all(done),
          '%.1fs' % (time.time() - t0), flush=True)
