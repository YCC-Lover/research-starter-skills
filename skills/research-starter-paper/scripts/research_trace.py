"""Check an explicit map of sources, claims and deliverables. Read-only, no file discovery."""

import argparse
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import re
import stat


HEADER = ('id', 'role', 'status', 'file', 'locator', 'anchor', 'depends_on')
ROLES = {'source', 'analysis', 'claim', 'figure', 'section', 'comment', 'reply', 'slide', 'dataset'}
STATES = {'observed', 'inferred', 'planned', 'missing', 'reported'}
TEXT = {'.txt', '.md', '.tex', '.csv', '.tsv', '.json', '.bib', '.ris'}


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def read_map(path):
    raw = path.read_bytes()
    reader = csv.DictReader(io.StringIO(raw.decode('utf-8-sig'), newline=''), delimiter='\t', strict=True)
    if tuple(reader.fieldnames or ()) != HEADER:
        raise ValueError('Expected TSV columns: ' + ', '.join(HEADER))
    entries = {}
    for item in reader:
        if None in item or any(value is None or value != value.strip() for value in item.values()):
            raise ValueError(f'Invalid field count or surrounding whitespace on row {reader.line_num}.')
        key = item['id']
        if key in entries or not re.fullmatch('[A-Za-z][A-Za-z0-9_.-]{0,63}', key):
            raise ValueError(f'Invalid or duplicate id at row {reader.line_num}.')
        if item['role'] not in ROLES or item['status'] not in STATES:
            raise ValueError('Unknown role or status: ' + key)
        item['depends_on'] = [] if item['depends_on'] in ('', '-') else item['depends_on'].split(',')
        if len(set(item['depends_on'])) != len(item['depends_on']):
            raise ValueError('Duplicate dependency for ' + key)
        entries[key] = item
    if not entries:
        raise ValueError('Empty trace map.')
    return entries, digest(raw)


def local_path(root, name):
    rel = PurePosixPath(name)
    if (not rel.parts or '..' in rel.parts or rel.is_absolute() or '\\' in name or ':' in name
            or rel.as_posix() != name or any(p.endswith((' ', '.')) for p in rel.parts)):
        raise ValueError('Use plain project-relative paths with forward slashes.')
    path = root
    for part in rel.parts:
        path = path / part
        if path.is_symlink() or (path.exists() and getattr(path.lstat(), 'st_file_attributes', 0)
                                 & getattr(stat, 'FILE_ATTRIBUTE_REPARSE_POINT', 0)):
            raise ValueError('Linked source or directory refused.')
    if not path.resolve().is_relative_to(root):
        raise ValueError('File must be in the selected project.')
    return path


def observe(path):
    before = path.stat()
    if not stat.S_ISREG(before.st_mode):
        raise ValueError('Expected a regular project file.')
    sha = hashlib.sha256()
    content = None
    if path.suffix.lower() in TEXT and before.st_size <= 16 * 1024 * 1024:
        raw = path.read_bytes()
        sha.update(raw)
        try:
            content = raw.decode('utf-8-sig')
        except UnicodeDecodeError:
            pass
    else:
        with path.open('rb') as handle:
            for block in iter(lambda: handle.read(1024 * 1024), b''):
                sha.update(block)
    after = path.stat()
    if (before.st_size, before.st_mtime_ns, before.st_ino) != (after.st_size, after.st_mtime_ns, after.st_ino):
        raise ValueError('File changed during inspection.')
    return sha.hexdigest(), content


def audit(path, baseline=None):
    path = Path(path)
    entries, map_hash = read_map(path)
    root = path.parent.resolve()
    prior = {}
    if baseline is not None:
        data = json.loads(Path(baseline).read_bytes())
        if not isinstance(data, dict) or data.get('schema') != 'rsk.trace.v1' or not data.get('nodes'):
            raise ValueError('Use a previous trace report as baseline.')
        prior = data['nodes']
        if not isinstance(prior, dict) or any(not isinstance(v, dict) or not v.get('record_sha256')
                                             for v in prior.values()):
            raise ValueError('Invalid baseline nodes.')
    nodes, files, active = {}, {}, set()

    def visit(key):
        if key in active or key not in entries:
            raise ValueError('Cycle or unknown dependency: ' + key)
        if key in nodes:
            return nodes[key]
        active.add(key)
        item = entries[key]
        deps = item['depends_on']
        upstream = [dep for dep in deps if visit(dep)['needs_review']]
        active.remove(key)
        reasons = []
        source_hash = line = None
        name, anchor = item['file'], item['anchor']
        if item['status'] in ('missing', 'planned', 'reported'):
            reasons.append('not_independently_observed')
        if not deps and item['role'] not in ('source', 'dataset', 'comment'):
            reasons.append('no_evidence_link')
        if not item['locator']:
            reasons.append('no_locator')
        if not name:
            reasons.append('no_local_file')
        else:
            if name not in files:
                resolved = local_path(root, name)
                files[name] = observe(resolved) if resolved.is_file() else (None, None)
            source_hash, content = files[name]
            if source_hash is None:
                reasons.append('file_missing')
            elif content is None or not anchor:
                reasons.append('manual_locator_check')
            else:
                position = content.find(anchor)
                if position == -1:
                    reasons.append('anchor_missing')
                elif content.find(anchor, position + 1) != -1:
                    reasons.append('anchor_ambiguous')
                else:
                    line = len(re.findall(r'\r\n?|\n', content[:position])) + 1
        record_hash = digest(json.dumps(item, ensure_ascii=False, sort_keys=True).encode())
        if baseline is not None:
            if key not in prior:
                reasons.append('new_node')
            else:
                if prior[key]['record_sha256'] != record_hash:
                    reasons.append('mapping_changed')
                if prior[key].get('file_sha256') != source_hash:
                    reasons.append('file_changed')
        if upstream:
            reasons.append('dependency_needs_review')
        nodes[key] = {'role': item['role'], 'status': item['status'], 'record_sha256': record_hash,
                      'file_sha256': source_hash, 'line': line, 'depends_on': deps,
                      'review_upstream': upstream, 'reasons': reasons, 'needs_review': bool(reasons)}
        return nodes[key]

    for key in entries:
        visit(key)
    removed = sorted(prior.keys() - entries.keys())
    return {'schema': 'rsk.trace.v1', 'map_sha256': map_hash, 'nodes': nodes,
            'baseline_used': baseline is not None, 'removed_ids': removed,
            'needs_review': [k for k, v in nodes.items() if v['needs_review']],
            'counts': dict(Counter(v['role'] for v in nodes.values())),
            'limits': ['Exact UTF-8 anchors and dependency changes only, not truth, interpretation or completeness.',
                       'Manual review for binary files, files above 16 MiB, ambiguous or missing anchors.',
                       'Each comparison is against the supplied baseline, not automatic sign-off.'],
            'files_written': 0}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('map', type=Path)
    parser.add_argument('--baseline', type=Path)
    args = parser.parse_args()
    try:
        report = audit(args.map, args.baseline)
    except (OSError, ValueError, csv.Error, RecursionError) as exc:
        parser.exit(2, 'Trace stopped: ' + str(exc) + '\n')
    print(json.dumps(report, ensure_ascii=False))
    if report['needs_review'] or report['removed_ids']:
        parser.exit(1)


if __name__ == '__main__':
    main()
