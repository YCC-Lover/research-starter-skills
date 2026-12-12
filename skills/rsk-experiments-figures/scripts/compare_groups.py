"""Two-condition, one-endpoint analysis of explicitly identified units, not raw time series."""

import argparse
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import statistics
import warnings


def finite(value):
    if not math.isfinite(value):
        raise ValueError('Non-finite measurement or statistic. Inspect the scale and variation.')
    return float(value)


def read_units(raw, groups, design, aggregate):
    if len(groups) != 2 or len(set(groups)) != 2 or any(not g.strip() or g != g.strip() for g in groups):
        raise ValueError('Supply two distinct labels in reference, comparison order.')
    if design not in {'independent', 'paired'} or aggregate not in {'reject', 'mean'}:
        raise ValueError('Unknown design or technical-repeat rule.')
    data = {group: {} for group in groups}
    reader = csv.DictReader(io.StringIO(raw.decode('utf-8-sig'), newline=''), strict=True)
    fields = {'group', 'unit_id', 'reading_id', 'value', 'unit'}
    if len(reader.fieldnames or []) != len(fields) or set(reader.fieldnames) != fields:
        raise ValueError('Expected exactly: group,unit_id,reading_id,value,unit (one endpoint).')
    seen, units = set(), set()
    for row in reader:
        if None in row or any(v is None or not v.strip() or v != v.strip() for v in row.values()):
            raise ValueError(f'Missing, padded or extra field near line {reader.line_num}.')
        g, uid, rid = row['group'], row['unit_id'], row['reading_id']
        if g not in data or (g, uid, rid) in seen:
            raise ValueError(f'Unexpected group or duplicate reading ID near line {reader.line_num}.')
        seen.add((g, uid, rid))
        units.add(row['unit'])
        data[g].setdefault(uid, []).append(finite(float(row['value'])))
    if not all(data.values()) or len(units) != 1:
        raise ValueError('Both groups and exactly one measurement unit are required.')
    a, b = data.values()
    if design == 'paired' and a.keys() != b.keys():
        raise ValueError('Paired IDs differ; no incomplete pair was silently dropped.')
    if design == 'independent' and a.keys() & b.keys():
        raise ValueError('Independent groups cannot share unit IDs.')
    if aggregate == 'reject' and any(len(v) > 1 for series in data.values() for v in series.values()):
        raise ValueError('Multiple readings for a unit. Confirm technical repeats before --technical mean.')
    return data, units.pop()


def analyze(path, groups, design, technical='reject', infer=False):
    raw = Path(path).read_bytes()
    data, unit = read_units(raw, groups, design, technical)
    summaries, arrays = [], []
    for group, series in data.items():
        # ID order, not row order, pairs observations. Each unit gets equal weight.
        points = [{'id': uid, 'readings': len(series[uid]), 'value': finite(statistics.mean(series[uid]))}
                  for uid in sorted(series)]
        x = [p['value'] for p in points]
        arrays.append(x)
        summaries.append({'group': group, 'n_units': len(x), 'n_readings': sum(p['readings'] for p in points),
                          'mean': finite(statistics.mean(x)), 'sd': finite(statistics.stdev(x)) if len(x) > 1 else None,
                          'points': points})
    a, b = arrays
    delta = finite(summaries[1]['mean'] - summaries[0]['mean'])
    result = {'schema': 'rsk.two-groups.v1', 'input_sha256': hashlib.sha256(raw).hexdigest(),
              'design': design, 'unit': unit, 'technical': technical, 'groups': summaries,
              'contrast': {'comparison': groups[1], 'reference': groups[0], 'mean_difference': delta,
                           'unit': 'percentage points' if unit in ('%', '％') else unit},
              'inference': None, 'files_written': 0,
              'limits': ['Single endpoint; dependence, sampling and scientific assumptions require review.',
                         'IDs and technical-repeat status are supplied, not independently verified.',
                         'No multiplicity correction, equivalence, causal or mechanism claim.']}
    if design == 'paired':
        differences = [finite(y - x) for x, y in zip(a, b)]
        result['paired_differences'] = differences
        result['contrast']['mean_difference'] = finite(statistics.mean(differences))
    if infer:
        if min(len(a), len(b)) < 2:
            raise ValueError('Inference requires at least two units per group or two complete pairs.')
        if (design == 'paired' and len(set(differences)) == 1 or
                design == 'independent' and len(set(a)) == len(set(b)) == 1):
            raise ValueError('Zero estimated variance of the contrast; use descriptive output.')
        import scipy
        from scipy import stats
        with warnings.catch_warnings():
            warnings.simplefilter('error', RuntimeWarning)
            if design == 'paired':
                test = stats.ttest_rel(b, a, alternative='two-sided', nan_policy='raise')
            else:
                test = stats.ttest_ind(b, a, equal_var=False, alternative='two-sided', nan_policy='raise')
            interval = test.confidence_interval(confidence_level=0.95)
        result['inference'] = {'test': 'paired t' if design == 'paired' else 'Welch t',
                               'alternative': 'two-sided', 'scipy': scipy.__version__,
                               't': finite(test.statistic), 'df': finite(test.df), 'p': finite(test.pvalue),
                               'difference_ci95': [finite(interval.low), finite(interval.high)]}
    return result


def plot(result, output, outcome=None, font=None):
    """Draw unit means, never a synthetic trend or a separate dot for each reread."""
    if output.suffix.lower() not in {'.png', '.svg', '.pdf'} or output.exists() or output.is_symlink():
        raise ValueError('Select a new PNG, SVG or PDF file, never an existing file.')
    from matplotlib.figure import Figure
    from matplotlib.font_manager import FontProperties, findfont
    prop = None
    if font:
        prop = FontProperties(fname=findfont(FontProperties(family=[font]), fallback_to_default=False))
    if outcome is not None and (not outcome.strip() or len(outcome) > 80 or not outcome.isprintable()):
        raise ValueError('Use one short, printable endpoint name.')
    fig = Figure(figsize=(6.4, 4.4), layout='constrained')
    ax = fig.subplots()
    labels = [g['group'] for g in result['groups']]
    paired = result['design'] == 'paired'
    if paired:
        for left, right in zip(*(g['points'] for g in result['groups'])):
            ax.plot([0, 1], [left['value'], right['value']], color='#9aabb4', lw=1, zorder=1)
    for i, (g, marker, color) in enumerate(zip(result['groups'], ('o', '^'), ('#086b70', '#ae4626'))):
        values = [p['value'] for p in g['points']]
        ax.scatter([i] * len(values), values, marker=marker, s=55, edgecolors='white',
                   color=color, alpha=0.85, zorder=3)
        ax.plot([i-.12, i+.12], [g['mean']]*2, color='#162633', lw=2, zorder=2)
    ax.set_xlim(-.45, 1.45)
    ax.set_xticks([0, 1], [f"{label}\n(n = {g['n_units']})" for label, g in zip(labels, result['groups'])],
                  fontproperties=prop, parse_math=False)
    ylabel = f"{outcome} ({result['unit']})" if outcome else result['unit']
    ax.set_ylabel(ylabel, fontproperties=prop, parse_math=False)
    ax.spines[['top', 'right']].set_visible(False)
    ax.set_title('Unit values and means' + (' (paired by ID)' if paired else ''))
    buf = io.BytesIO()
    with warnings.catch_warnings():
        warnings.filterwarnings('error', message=r'Glyph .* missing from font.*')
        fig.savefig(buf, format=output.suffix[1:].lower(), dpi=300)
    with output.open('xb') as dest:
        dest.write(buf.getvalue())
    result.update(files_written=1, plot_sha256=hashlib.sha256(buf.getvalue()).hexdigest(),
                  y_label=ylabel, font=font,
                  plot_note='Points are unit means; points can overlap. Horizontal bars show group means.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv', type=Path)
    parser.add_argument('--groups', nargs=2, required=True, metavar=('REFERENCE', 'COMPARISON'))
    parser.add_argument('--design', choices=['paired', 'independent'], required=True)
    parser.add_argument('--technical', choices=['reject', 'mean'], default='reject')
    parser.add_argument('--infer', action='store_true', help='Explicit two-sided t test with 95%% CI; needs SciPy.')
    parser.add_argument('--plot', type=Path, help='Optional new file, needs Matplotlib.')
    parser.add_argument('--outcome', help='Name of the measured quantity for the y-axis.')
    parser.add_argument('--font', help='Installed font family for group and axis labels.')
    args = parser.parse_args()
    try:
        if (args.outcome is not None or args.font is not None) and not args.plot:
            raise ValueError('Label options require --plot.')
        result = analyze(args.csv, args.groups, args.design, args.technical, args.infer)
        if args.plot:
            plot(result, args.plot, args.outcome, args.font)
        print(json.dumps(result, ensure_ascii=False, allow_nan=False))
    except (OSError, ValueError, csv.Error, ArithmeticError, ImportError, Warning) as exc:
        parser.exit(2, 'Comparison stopped: ' + str(exc) + '\n')


if __name__ == '__main__':
    main()
