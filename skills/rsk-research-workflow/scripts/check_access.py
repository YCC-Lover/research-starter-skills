"""Read-only completeness check for declared research output access routes, not their truth."""

import argparse
import csv
from datetime import date
import hashlib
import io
import json
from pathlib import Path
import re
from urllib.parse import urlsplit


HEADER = ['id', 'kind', 'route', 'status', 'version', 'location', 'terms', 'procedure', 'verified_on']
ROUTES = {'repository', 'supplement', 'controlled', 'third_party', 'request', 'not_applicable'}


def check(path):
    raw = Path(path).read_bytes()
    reader = csv.DictReader(io.StringIO(raw.decode('utf-8-sig'), newline=''), delimiter='\t', strict=True)
    if reader.fieldnames != HEADER:
        raise ValueError('Use these columns in order: ' + ', '.join(HEADER))
    output = {}
    for row in reader:
        if None in row or any(v is None or v != v.strip() for v in row.values()):
            raise ValueError('Check the field count and whitespace.')
        key, kind, route, status = (row[k] for k in HEADER[:4])
        if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]*', key) or key in output:
            raise ValueError('Use unique, anonymous item IDs.')
        if kind not in {'data', 'code', 'materials'} or route not in ROUTES:
            raise ValueError('Unknown kind or route: ' + key)
        if status not in {'planned', 'reserved', 'available', 'restricted', 'not_applicable'}:
            raise ValueError('Invalid release status: ' + key)
        flags = []
        confirmed = row['verified_on'] if row['verified_on'] != '-' else ''
        if confirmed and (not re.fullmatch(r'\d{4}-\d{2}-\d{2}', confirmed)
                          or date.fromisoformat(confirmed) > date.today()):
            raise ValueError('Use a real nonfuture ISO verification date.')
        if status in {'planned', 'reserved'}:
            flags.append('not_released')
        if not row['terms']:
            flags.append('missing_terms_or_reason')
        if (status == 'not_applicable') != (route == 'not_applicable'):
            flags.append('inconsistent_applicability')
        if route != 'not_applicable':
            if not row['location'] or not row['version']:
                flags.append('missing_location_or_version')
            if status in {'available', 'restricted'} and not confirmed:
                flags.append('missing_verification_date')
        if route == 'repository' and status == 'available':
            link = urlsplit(row['location'])
            if (link.scheme != 'https' or not link.hostname or link.username is not None or link.password is not None
                    or link.query or link.fragment or '\\' in row['location']
                    or any(c.isspace() for c in row['location'])):
                flags.append('supply_public_https_landing_page')
        if route in {'third_party', 'controlled', 'request'} and not row['procedure']:
            flags.append('missing_access_procedure')
        if route in {'controlled', 'request'} and status == 'available':
            flags.append('qualify_access_conditions')
        if status == 'restricted' and not row['procedure'] and 'missing_access_procedure' not in flags:
            flags.append('missing_access_procedure')
        output[key] = {'kind': kind, 'route': route, 'status': status, 'review': flags}
    if not output:
        raise ValueError('No outputs listed; absence cannot be inferred.')
    return {'items': output, 'input_sha256': hashlib.sha256(raw).hexdigest(),
            'needs_review': [key for key, item in output.items() if item['review']],
            'files_written': 0, 'network_checked': False,
            'limits': ['No URL retrieval, file access or repository submission.',
                       'Dates are supplied, not verified. Check actual access, terms, venue policy and completeness.']}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tsv', type=Path)
    args = parser.parse_args()
    try:
        result = check(args.tsv)
        print(json.dumps(result, ensure_ascii=False))
    except (ValueError, OSError, csv.Error) as exc:
        parser.exit(2, str(exc) + '\n')
    if result['needs_review']:
        parser.exit(1)
