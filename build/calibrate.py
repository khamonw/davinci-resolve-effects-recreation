"""Measures how wide Fusion draws each piece of default wording, into metrics.json."""
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build
import fxlib

exec(open('/tmp/khamfx/rs.py').read())

for i, (label, recipe) in enumerate(build.EFFECTS, 1):
    fxlib.build(build.node_name(i), recipe)
have = fxlib.metrics()
todo = [k for k in fxlib.WANTED if k not in have]
print(len(todo), 'to measure')
p = project()
mp = p.GetMediaPool()
resolve.OpenPage('edit')
tl = None
for k in range(1, p.GetTimelineCount() + 1):
    t = p.GetTimelineByIndex(k)
    if t.GetName() == 'metrics':
        tl = t
if tl is None:
    tl = mp.CreateEmptyTimeline('metrics')
    p.SetCurrentTimeline(tl)
    tl.InsertFusionCompositionIntoTimeline()
p.SetCurrentTimeline(tl)
comp = tl.GetItemListInTrack('video', 1)[0].GetFusionCompByIndex(1)
comp.Execute('''
for _,t in pairs(comp:GetToolList(false, "TextPlus")) do t:Delete() end
local t = comp:AddTool("TextPlus", -32768, -32768)
t.UseFrameFormatSettings = 0; t.Width = 1920; t.Height = 1080
t.VerticalJustificationNew = 3; t.HorizontalJustificationNew = 3
comp:FindTool("MediaOut1").Input = t.Output
''')
os.makedirs('/tmp/khamfx/cal', exist_ok=True)
for n, key in enumerate(todo):
    font, style, text, spacing, line = json.loads(key)
    lua = lambda v: json.dumps(v, ensure_ascii=False)
    comp.Execute('''
    local t = comp:FindToolByType and nil
    ''') if False else None
    comp.Execute('''
    for _,t in pairs(comp:GetToolList(false, "TextPlus")) do
      t.Font = %s; t.Style = %s; t.StyledText = %s; t.CharacterSpacing = %s; t.LineSpacing = %s; t.Size = 0.05
    end''' % (lua(font), lua(style), lua(text), spacing, line))
    time.sleep(0.15)
    tl.SetCurrentTimecode('01:00:00:%02d' % (n % 2 + 1))
    p.ExportCurrentFrameAsStill('/tmp/khamfx/cal/%03d.png' % n)
with open('/tmp/khamfx/cal/keys.json', 'w') as fh:
    json.dump(todo, fh)
subprocess.run([os.path.join(HERE, '.venv/bin/python'), '-c', '''
import json, os
from PIL import Image
todo = json.load(open('/tmp/khamfx/cal/keys.json'))
path = os.path.join(%r, 'metrics.json')
have = json.load(open(path)) if os.path.exists(path) else {}
for n, key in enumerate(todo):
    im = Image.open('/tmp/khamfx/cal/%%03d.png' %% n).convert('L').point(lambda v: 255 if v > 40 else 0)
    box = im.getbbox()
    if box:
        have[key] = [(box[2]-box[0]) / im.width / 0.05, (box[3]-box[1]) / im.height / 0.05]
    else:
        print('nothing drawn for', key)
json.dump(have, open(path, 'w'), indent=0)
print(len(have), 'measured')
''' % HERE], check=True)
