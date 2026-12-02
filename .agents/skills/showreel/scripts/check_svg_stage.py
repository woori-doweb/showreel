"""Check the small signal-tab SVG profile, not arbitrary SVG safety or art quality."""
import re
import sys
from pathlib import Path
import xml.etree.ElementTree as ET

SVG = '{http://www.w3.org/2000/svg}'
DEFAULT = Path(__file__).resolve().parents[1] / 'assets/svg-stage/signal-tab.svg'
TAGS = set('svg title defs linearGradient stop g rect path ellipse circle'.split())
ATTRS = set('id viewBox width height x2 y2 offset stop-color d fill stroke stroke-width cx cy rx ry r'.split())


def check(text):
    if '<!' in text or '<?' in text:
        raise ValueError('declarations are outside the fixture profile')
    root = ET.fromstring(text)
    if root.tag != SVG + 'svg':
        raise ValueError('expected SVG root')
    ids, refs = {}, []
    for el in root.iter():
        if el.tag not in {SVG + t for t in TAGS} or set(el.attrib) - ATTRS:
            raise ValueError('element or attribute outside local profile')
        for key in ('fill', 'stroke', 'stop-color'):
            paint = el.get(key)
            if paint is None or re.fullmatch(r'none|#[0-9a-fA-F]{6}', paint):
                continue
            local = re.fullmatch(r'url\(#([\w-]+)\)', paint)
            if not local:
                raise ValueError('only local paint allowed')
            refs.append(local[1])
        if 'id' in el.attrib:
            name = el.attrib['id']
            if name in ids or not re.fullmatch(r'[a-zA-Z][\w-]*', name):
                raise ValueError('duplicate or invalid ID: ' + name)
            ids[name] = el
    for ref in refs:
        if ref not in ids or ids[ref].tag != SVG + 'linearGradient':
            raise ValueError('unresolved paint: ' + ref)
    for part in ('back', 'shadow', 'mid', 'wall', 'face', 'front', 'edge', 'ply'):
        el = ids.get('tab-' + part)
        expected = 'path' if part in ('edge', 'ply') else 'g'
        if el is None or el.tag != SVG + expected:
            raise ValueError('missing rig part: ' + part)
    for parent, parts in [(root, ('back','shadow','mid','front')), (ids['tab-mid'], ('wall','face')), (ids['tab-wall'], ('edge','ply'))]:
        order = [list(parent).index(ids['tab-' + p]) for p in parts]
        if order != sorted(order):
            raise ValueError('wrong paint order: ' + str(parts))


if __name__ == '__main__':
    try:
        source = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT
        check(source.read_text(encoding='utf-8'))
    except (OSError, ValueError, ET.ParseError) as exc:
        sys.exit('FAIL: ' + str(exc))
    print('PASS: local SVG profile, unique IDs, paint references, rig order')
