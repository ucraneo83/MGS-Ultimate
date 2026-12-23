"""List articulated MGS1 models in the recomp asset manifest, with the stages that use them.

    py -3 list_characters.py <manifest.json> [stage] [min_parts]
"""
import collections
import json
import sys


def strcode(name):
    """MGS1 16-bit file name hash (GV_StrCode)."""
    h = 0
    for c in name.encode():
        h = (((h << 5) | (h >> 11)) + c) & 0xFFFF
    return h


NAMES = """snake sna_def sna_def1 sna_def2 sne_def sna_suit sne_suit snake_def sna_face sna_head sne_head
liquid liq_def meryl mer_def mrl_def ocelot ninja nin_def otacon wolf mantis raven genome soldier
enemy gen_def darpa donald sna_kao sna_auto snake2 sna_wet sna_scb cb_box socom rex hind""".split()


def main():
    data = json.load(open(sys.argv[1], encoding='utf-8'))
    stage = sys.argv[2] if len(sys.argv) > 2 else None
    min_parts = int(sys.argv[3]) if len(sys.argv) > 3 else 12
    assets = data['assets']
    names = {strcode(n): n for n in NAMES}
    uses, ids = collections.defaultdict(set), collections.defaultdict(set)
    for o in data['occurrences']:
        if assets[o['asset']]['type'] != 'k':
            continue
        uses[o['asset']].add((o['disc'], o['stage']))
        ids[o['asset']].add(int(o['id'], 16) if o['embedded_id'] is None else o['embedded_id'])
    rows = [a for a in assets if a['type'] == 'k' and a['models'] >= min_parts
            and (stage is None or any(s == stage for _, s in uses[a['index']]))]
    rows.sort(key=lambda a: -len(uses[a['index']]))
    print('asset parts faces uses ids')
    for a in rows[:60]:
        label = ' '.join(f'{i:04x}' + (f'({names[i]})' if i in names else '') for i in sorted(ids[a['index']]))
        print(f"{a['index']:5} {a['models']:5} {a['faces']:5} {len(uses[a['index']]):4}  {label}")


if __name__ == '__main__':
    main()
