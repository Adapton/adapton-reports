"""Join the historical replay with the primary Report 035 series."""
import csv
import re
from html import escape
from pathlib import Path

root = Path(__file__).resolve().parent
study = root.parents[1] / '035'


def measurements():
    for source in ('logic-audit', 'forest', 'submission', 'compact'):
        with (study / (source + '.csv')).open() as file:
            samples = list(csv.DictReader(file))
        if source == 'logic-audit':
            for r in samples:
                if r['K'] == '5':
                    yield ('Datalog · ' + r['pattern'].title() + ' · K5', 'logic-status',
                           r['runtime'], int(r['size']), r['first'], r['sustained'],
                           float(r['startup']), float(r['final_gain']))
            continue
        clients = {
            ('linked', 'named', ''): ('Forest · named sites', 'forest-replay'),
            ('tree', 'tree', '3'): ('Forest · stable tree · K3', 'forest-root'),
            ('submission', 'indexed', '3'): ('Forest · Indexed · K3', 'forest-submission'),
            ('compact', 'compact', '3'): ('Forest · Compact · K3', 'forest-compact')
        }
        def key(r):
            return r['runtime'], r['sites'], r['schedule'], r['level']
        fresh = {key(r): r for r in samples if r['client'] == 'scan'}
        for r in samples:
            spec = clients.get((r['schedule'], r['client'], r['level']))
            if spec:
                ref = fresh[key(r)]
                yield (*spec, r['runtime'], int(r['sites']), r['first_lead'],
                       r['sustained_lead'], float(r['open_us']) / float(ref['open_us']),
                       float(ref['e120_us']) / float(r['e120_us']))


def comparison(replay):
    combined = []
    for row in replay:
        lang, label, size = re.match(r'<tr><th>(.*?) · (.*?)</th><td>([\d,]+)</td>', row).groups()
        combined.append(((label.lower(), int(size.replace(',', '')), lang), row))
    for label, anchor, env, size, first, lead, startup, gain in measurements():
        lang = 'OCaml' if env == 'native' else 'OCaml · Chrome'
        row = (f'<tr><th>{lang} · <a href="../035/#{anchor}">{escape(label)}</a></th>'
               f'<td>{size:,}</td><td>120</td><td>·</td><td>·</td>'
               f'<td>{first or "—"}</td><td>{lead or "—"}</td>'
               f'<td>{startup:.2f}×</td><td>{gain:.2f}×</td></tr>')
        combined.append(((label.lower(), size, lang), row))
    assert len(combined) == len(replay) + 44
    assert len({key for key, row in combined}) == len(combined)
    return '\n'.join(row for key, row in sorted(combined))
