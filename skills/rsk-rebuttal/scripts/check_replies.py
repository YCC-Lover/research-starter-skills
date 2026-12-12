"""Check author response coverage against explicit issue IDs and a current text manuscript."""

import argparse
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path
import re


def table(path, header):
    raw = Path(path).read_bytes()
    reader = csv.DictReader(io.StringIO(raw.decode('utf-8-sig'), newline=''), delimiter='\t', strict=True)
    if reader.fieldnames != header:
        raise ValueError('Expected columns: ' + ', '.join(header))
    result = {}
    for row in reader:
        if None in row or any(v is None or v.strip() != v for v in row.values()):
            raise ValueError(f'Invalid count or whitespace at row {reader.line_num}.')
        key = row['id']
        if key in result or not re.fullmatch('[A-Za-z0-9][A-Za-z0-9_.-]*', key):
            raise ValueError('Duplicate or invalid comment ID.')
        result[key] = row
    return result, hashlib.sha256(raw).hexdigest()


def audit(comments, responses, manuscript, previous=None):
    issues, issue_sha = table(comments, ['id', 'issue'])
    if not issues or any(not r['issue'] for r in issues.values()):
        raise ValueError('Supply the complete explicit issue list first.')
    replies, reply_sha = table(responses, ['id', 'status', 'response', 'anchor', 'basis'])
    raw = Path(manuscript).read_bytes()
    text = raw.decode('utf-8-sig')
    if not text.strip():
        raise ValueError('Empty manuscript.')
    original = Path(previous).read_bytes() if previous is not None else None
    old_text = original.decode('utf-8-sig') if original is not None else None
    if old_text is not None and not old_text.strip():
        raise ValueError('Empty previous draft.')
    findings, lines = {}, {}
    for key, row in replies.items():
        flags = []
        status, anchor = row['status'], row['anchor']
        if status not in {'changed', 'clarified', 'declined', 'planned', 'open'}:
            raise ValueError('Unknown response status: ' + key)
        if not row['response'] or not row['basis']:
            flags.append('missing_answer_or_basis')
        if status in {'planned', 'open'}:
            flags.append('pending')
        if status != 'changed' and re.search(
                r'已(?:经)?(?:完成|补充|修改|新增|更正)|\bwe (?:have )?(?:added|revised|performed|completed)\b',
                row['response'], flags=re.I):
            flags.append('check_completion_language')
        if anchor or status in {'changed', 'clarified'}:
            start = text.find(anchor)
            if not anchor or start == -1:
                flags.append('missing_anchor')
            elif text.find(anchor, start + 1) != -1:
                flags.append('ambiguous_anchor')
            else:
                lines[key] = len(re.findall(r'\r\n?|\n', text[:start])) + 1
                if status == 'changed' and old_text is not None and anchor in old_text:
                    flags.append('anchor_already_in_previous_draft')
        if flags:
            findings[key] = flags
    return {'missing': sorted(issues.keys() - replies.keys()), 'unexpected': sorted(replies.keys() - issues.keys()),
            'findings': findings, 'lines': lines, 'status_counts': dict(Counter(r['status'] for r in replies.values())),
            'comments_sha256': issue_sha, 'responses_sha256': reply_sha,
            'manuscript_sha256': hashlib.sha256(raw).hexdigest(), 'files_written': 0,
            'previous_sha256': hashlib.sha256(original).hexdigest() if original is not None else None,
            'limits': ['Coverage depends on the supplied issue list; no reviewer intent inferred.',
                       'A matching span is not proof of a change or experiment. Compare the old draft and evidence.',
                       'Text lines are not rendered page or line numbers. Status terms are review hints.']}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('comments', type=Path)
    parser.add_argument('responses', type=Path)
    parser.add_argument('manuscript', type=Path)
    parser.add_argument('--previous', type=Path, help='Flag changed anchors also present in this previous text draft.')
    args = parser.parse_args()
    try:
        result = audit(args.comments, args.responses, args.manuscript, args.previous)
    except (ValueError, OSError, csv.Error) as exc:
        parser.exit(2, 'Response check stopped: ' + str(exc) + '\n')
    print(json.dumps(result, ensure_ascii=False))
    if any(result[k] for k in ('missing', 'unexpected', 'findings')):
        parser.exit(1)


if __name__ == '__main__':
    main()
