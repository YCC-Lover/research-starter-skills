"""Check allocation overlap or split leakage in a declared, single-level study design."""

import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import io
import json
from pathlib import Path


def check(path, mode):
    raw = Path(path).read_bytes()
    rows = csv.DictReader(io.StringIO(raw.decode('utf-8-sig'), newline=''), strict=True)
    required = {'unit_id', 'condition', 'block'} if mode == 'allocation' else {'unit_id', 'split'}
    names = rows.fieldnames or []
    if mode not in {'allocation', 'split'} or len(names) != len(required) or set(names) != required:
        raise ValueError('Expected only: ' + ', '.join(sorted(required)))
    units, blocks, counts = defaultdict(set), defaultdict(Counter), Counter()
    for row in rows:
        if None in row or any(not v or v != v.strip() for v in row.values()):
            raise ValueError('Invalid or missing field on line ' + str(rows.line_num))
        uid = row['unit_id']
        if mode == 'allocation':
            if uid in units:
                raise ValueError('Allocation needs one row per independent unit, not repeated measures.')
            label = row['condition']
            blocks[row['block']][label] += 1
        else:
            label = row['split']
            if label not in {'train', 'validation', 'test'}:
                raise ValueError('Use train, validation or test as the split name.')
        units[uid].add(label)
        counts[label] += 1
    if len(counts) < 2:
        raise ValueError('Need at least two conditions or splits.')
    flags = []
    details = {}
    if mode == 'split':
        overlap = {uid: sorted(v) for uid, v in units.items() if len(v) > 1}
        if overlap:
            flags.append('shared_unit_across_splits')
        details.update(overlap=overlap, units_per_split={s: sum(s in v for v in units.values()) for s in counts})
    else:
        if any(n == 1 for n in counts.values()):
            flags.append('single_unit_condition')
        # Connectivity, not balance alone, determines which condition contrasts
        # can be separated from fixed block effects under an additive model.
        graph = {c: set() for c in counts}
        for cells in blocks.values():
            first = next(iter(cells))
            for c in cells:
                graph[first].add(c)
                graph[c].add(first)
        remaining, components = set(counts), []
        while remaining:
            pending, group = [min(remaining)], set()
            while pending:
                vertex = pending.pop()
                if vertex not in group:
                    group.add(vertex)
                    pending.extend(graph[vertex] - group)
            remaining -= group
            components.append(sorted(group))
        if len(components) > 1:
            flags.append('disconnected_conditions_and_blocks')
        if any(set(v) != set(counts) for v in blocks.values()):
            flags.append('incomplete_blocks_review')
        details.update(block_counts=dict(blocks), connected_components=components)
    return {'mode': mode, 'sha256': hashlib.sha256(raw).hexdigest(), 'unique_units': len(units),
            'row_counts': dict(counts), 'review': flags, **details, 'files_written': 0,
            'limits': ['Only declared IDs and a single blocking factor or split are checked.',
                       'No proof of randomization, independence, power, exchangeability or absence of leakage.',
                       'For multiple folds inspect each fold separately. Use anonymized stable IDs.']}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['allocation', 'split'])
    parser.add_argument('csv', type=Path)
    args = parser.parse_args()
    try:
        report = check(args.csv, args.mode)
        print(json.dumps(report, ensure_ascii=False))
    except (ValueError, OSError, csv.Error) as exc:
        parser.exit(2, str(exc) + '\n')
    if report['review']:
        parser.exit(1)
