"""Small branch-local records for subsequent rewrites. No JS execution."""
import re
from collections import Counter
from dataclasses import dataclass

@dataclass(frozen=True)
class Event:
    base: str
    trial: str
    kept: bool
    changes: str
    observation: str
    views: tuple
    gains: tuple

def short(value, limit):
    s = ' '.join(value.replace('```', '').split())
    return s if len(s) <= limit else s[:limit-1] + '…'

# Read literal values only. Never evaluate generated JavaScript.
NAME = r'[A-Za-z_$][\w$]*'
NUMBER = r'[-+]?(?:\d+\.?\d*|\.\d+)(?:[Ee][+-]?\d+)?'
ARRAY = re.compile(r'\bconst\s+('+NAME+r')\s*=\s*(\[[\s\[\]0-9eE+.,-]{2,8000}\])\s*;')
RETURN = re.compile(r'\bfunction\s+('+NAME+r')\s*\([^()]*\)\s*\{([^{}]{1,1400})\}')
DECL = re.compile(r'^[ \t]*(?:const|let|var)\s+('+NAME+r')\s*=\s*([^;\n]{1,140});', re.M)
GEOM = re.compile('width|height|length|depth|radius|diameter|angle|tilt|offset|position|scale|spacing|size|thick|axis|center|anchor|rotation|profile|curve|outline|dimension',re.I)
TECH = re.compile(r'(?:Array\(|texture|pixels?|seed|buffer|indices|segments|samples|resolution|\buv\b|random)',re.I)

def values(code):
    rows = DECL.findall(code)
    for name, body in RETURN.findall(code):
        match = re.search(r'\breturn\s*(\[[^\[\];]{1,165}\])\s*;',body)
        if match and GEOM.search(name):
            rows.append((name+'()',match[1]))
    counts = Counter(k for k,_ in rows)
    out = {k:' '.join(v.split()) for k,v in rows if counts[k]==1}
    arrays = ARRAY.findall(code)
    unique = Counter(k for k,_ in arrays)
    for k,v in arrays:
        if unique[k]!=1 or counts[k]>1:
            continue
        coords = re.findall(r'\[\s*('+NUMBER+r'(?:\s*,\s*'+NUMBER+r'){1,3})\s*\]',v)
        if len(coords)>1:
            points = [tuple(map(float,x.split(','))) for x in coords]
            if len({len(x) for x in points})==1:
                out[k+' point ranges'] = ', '.join(f'{min(axis):.6g}..{max(axis):.6g}' for axis in zip(*points))
                out.pop(k,None)
        elif len(coords)==1:
            out[k]='['+', '.join(x.strip() for x in coords[0].split(','))+']'
    return out

def changes(old, new, hints=''):
    before, after = values(old), values(new)
    words = set(re.findall('[a-z]{4,}', hints.lower()))
    ranked = []
    for key, val in after.items():
        prev = before.get(key)
        if prev == val or TECH.search(key+' '+val):
            continue
        if prev is None and not (GEOM.search(key) and re.fullmatch(NUMBER,val)):
            continue
        if not re.search(r"""[0-9'"]""", (prev or '') + val):
            continue
        score = 0
        if val.startswith('[') or key.endswith(' point ranges'): score += 12
        if GEOM.search(key): score += 9
        if re.search(r'\.group\(|\.rotate[XYZ]\(',val): score += 12
        if re.fullmatch(NUMBER,val): score += 3
        if re.fullmatch(r"""["'][^"'\n]+["']""",val): score += 12
        if any(w.rstrip('s') in key.lower() for w in words): score += 5
        if len(key)<3: score -= 4
        line = f'{key}: {prev} → {val}' if prev is not None else f'{key}={val} (new)'
        if len(line)<=285:
            ranked.append((score,key,line))
    selected = []
    keys = set()
    for score,key,line in sorted(ranked,key=lambda r:-r[0]):
        if score<=0 and selected: continue
        if score < 6 and sum(map(len,selected)) > 490: continue
        if sum(map(len,selected))+len(line)>900: continue
        selected.append(line)
        keys.add(key)
    if not selected:
        seen = Counter(s.strip() for s in old.splitlines())
        for s in map(str.strip,new.splitlines()):
            seen[s]-=1
            if seen[s]<0 and not s.startswith(('/','*')) and not TECH.search(s) and re.search(r"""[0-9'"]""",s):
                selected.append('added: '+short(s,110))
                if len(selected)==3: break
    # Name immediate dependent declarations, without claiming their visual effects.
    deps=[]
    for k,v in after.items():
        refs = sorted(set(re.findall(NAME,v)) & keys)
        if refs and k not in keys and not TECH.search(k+' '+v):
            deps.append(k+'('+','.join(refs)+')')
    if deps:
        selected.append('Recheck dependents: '+', '.join(deps[:8]))
    return '; '.join(selected) or 'no isolated literal'

def record(parent, child, notes, gaps, kept):
    views = []
    for (where, first, text), gain in zip(notes, gaps):
        def role(match):
            return 'base' if (match[1]=='1') == first else 'trial'
        detail = re.sub(r'\bmodel\s*([12])\b', role, text, flags=re.I)
        views.append(f'{where} {gain:+g} {detail.strip()}')
    row = Event(parent.name, child.name, kept, changes(parent.raw, child.raw, child.notes),
                child.notes.split('```')[0].strip(), tuple(views), tuple(gaps))
    active = child if kept else parent
    active.trail = (parent.trail + (row,))[-20:]

def prompt(current):
    if not current.trail:
        return ''
    header = (f'\nEdit only {current.name} shown below. Historical evidence, newest first. '
              'Positive gain favors trial over its own base. Kept can include ties. '
              'Check the photo and current views. Preserve matching proportions, contacts, lettering and finish. '
              'Retry a failed edit only with a changed cause.\n')
    latest, *older = reversed(current.trail)
    def label(t):
        return f'{t.base} → {t.trial} ' + ('kept' if t.kept else 'rejected')
    lines = [header + label(latest), 'Code changes (literal samples, not projected sizes): '+latest.changes]
    if latest.observation:
        lines.extend(['Prior author observations before that edit:',latest.observation])
    lines.extend(['Recheck outstanding issues against current views, including mixed verdicts:', *latest.views])
    # Keep the first transition identical to the single-event prompt.
    if not older:
        return '\n'.join(lines)+'\n'
    # Entries are whole deltas. A newer finish cannot evict older geometry.
    sections = {'Geometry and contacts': 1600, 'Materials and color': 850,
                'Lettering and details': 800, 'Other parameters': 360}
    histories = []
    for title, room in sections.items():
        rows = []
        seen = set()
        for event in [latest, *older]:
            selected = []
            prefix = label(event)+' '+str(event.gains)+' '
            for item in event.changes.split('; '):
                if category(item)!=title or item=='no isolated literal':
                    continue
                key = item.partition(':')[0].partition('=')[0]
                # Rejections are never authoritative for the active values.
                if key in seen and event.kept and key not in ('added','Recheck dependents'):
                    continue
                if len(prefix)+len(item)+3 > room:
                    continue
                if event.kept:
                    seen.add(key)
                room -= len(item)+2
                selected.append(item)
            if selected:
                rows.append(prefix+'; '.join(selected))
                room -= len(prefix)+1
        if rows:
            histories.extend([title+':',*rows])
    lines = [header+'Historical JS values, not projected sizes. Current source is authoritative.',
             *histories, 'Previous edit: '+label(latest)]
    if latest.observation:
        lines.extend(['Prior author observations before that edit:',latest.observation])
    lines.extend(['Review against the current photo and views. Check unresolved disagreements before cosmetic edits. '
                  'If the current step locks geometry, defer shape fixes. Positive gain favors trial.',
                  *latest.views])
    # Reserve separate space for conflicting feedback and other earlier observations.
    def mixed(e):
        return bool(e.gains) and min(e.gains)<0<max(e.gains)
    for conflict, room in ((True,1200),(False,800)):
        for t in older:
            if mixed(t)!=conflict or not t.views:
                continue
            row = ('Split verdict' if conflict else 'Earlier verdict')+' '+label(t)+' (verify, may be resolved):\n'+'\n'.join(t.views)
            if len(row)+1<=room:
                lines.append(row)
                room -= len(row)+1
    return '\n'.join(lines)+'\n'

def category(item):
    key, _, value = item.partition(':')
    if re.search(r'label|letter|glyph|logo|caption|engraving|marking|inscription|text(?!ure)|count',key,re.I) or re.match(r"""\s*['"]""",value):
        return 'Lettering and details'
    if re.search(r'color|colour|rough|metal|varnish|gloss|finish|material|\.mat\(|coat|0x[\da-f]{6}',item,re.I):
        return 'Materials and color'
    if GEOM.search(key) or re.search(r'\[|\.group\(|\.rotate|dependents|point ranges',item):
        return 'Geometry and contacts'
    return 'Other parameters'
