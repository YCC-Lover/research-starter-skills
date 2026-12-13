"""Preview a DOI batch offline or request public metadata. Never retrieve a manuscript."""

import argparse
from datetime import datetime, timedelta, timezone
import hashlib
import http.client
import json
from pathlib import Path
import re
import sys
import time
from urllib import error, parse, request


ENGINE = Path(__file__).resolve().parents[2] / 'research-starter-paper/resources/research-engine/scripts'


HOSTS = ('api.crossref.org', 'api.openalex.org')
MAX_BYTES = 4_000_000
LIMITS = ['Metadata only. No full text, author identity or claim support was checked.',
          'Records are not independent studies. Absence of an update is not clearance.']


def normalize_doi(value):
    if not isinstance(value, str):
        return None
    token = value.strip()
    if re.match(r'https?://(?:dx\.)?doi\.org/', token, re.I):
        try:
            token = parse.unquote(parse.urlsplit(token).path[1:], errors='strict')
        except ValueError:
            return None
    else:
        token = re.sub(r'^doi:\s*', '', token, flags=re.I)
    token = token.rstrip('.').lower()
    if not re.fullmatch(r'10\.[0-9]{4,9}/[^\s\x00-\x1f\x7f<>"{}|\\^\x60\[\]]+', token):
        return None
    return token


def preview_ids(text):
    # Only CR and LF start another record. A Unicode separator inside a note is not a DOI boundary.
    identifiers, invalid = {}, []
    for number, line in enumerate(re.split(r'\r\n?|\n', text), 1):
        fields = line.split(None, 1)
        if not fields or fields[0].startswith('#'):
            continue
        doi = normalize_doi(fields[0])
        if doi is None:
            invalid.append(number)
        else:
            identifiers[doi] = None
    return list(identifiers), invalid


def load_resolver():
    # The advanced resolver imports optional schema and YAML dependencies.
    sys.path.insert(0, str(ENGINE))
    try:
        from retraction_status import resolve_retraction_signal
    except ImportError as exc:
        raise ValueError('Online DOI checks require the research engine and requirements-research.txt. '
                         'No request sent. Omit the approval flag for an offline preview.') from exc
    finally:
        sys.path.pop(0)
    return resolve_retraction_signal


class NoRedirect(request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def fetch(host, path, params):
    if host not in HOSTS or not path.startswith('/works'):
        raise ValueError('Unknown bibliographic service.')
    url = 'https://' + host + path
    if params:
        url += '?' + parse.urlencode(params)
    req = request.Request(url, headers={'User-Agent': 'ResearchStarterSkills/2.2 (+https://github.com/'
                                       'YCC-Lover/research-starter-skills)', 'Accept': 'application/json'})
    try:
        with request.build_opener(NoRedirect()).open(req, timeout=15) as response:
            raw = response.read(MAX_BYTES + 1)
            if len(raw) > MAX_BYTES:
                return 'oversize', {}
            data = json.loads(raw.decode('utf-8'))
            return ('ok', data) if isinstance(data, dict) and data else ('invalid', {})
    except error.HTTPError as exc:
        return {404: 'no_record', 429: 'rate_limit'}.get(exc.code, 'unavailable'), {}
    except (ValueError, OSError, http.client.HTTPException):
        return 'unavailable', {}


def one(values):
    return values[0] if isinstance(values, list) and values and isinstance(values[0], str) else None


def metadata(item):
    issued = item.get('issued')
    parts = issued.get('date-parts') if isinstance(issued, dict) else None
    year = parts[0][0] if (isinstance(parts, list) and parts and isinstance(parts[0], list)
                           and parts[0] and type(parts[0][0]) is int) else None
    updates = []
    for direction in ('updated-by', 'update-to'):
        events = item.get(direction)
        if isinstance(events, list):
            for event in events:
                if isinstance(event, dict):
                    updates.append({'direction': direction, 'kind': event.get('type') or event.get('label'),
                                    'doi': normalize_doi(event.get('DOI') or event.get('id'))})
    authors = item.get('author')
    names = [{k: a[k] for k in ('given', 'family', 'name', 'ORCID') if isinstance(a.get(k), str)}
             for a in authors if isinstance(a, dict)] if isinstance(authors, list) else []
    return {'doi': normalize_doi(item.get('DOI')), 'title': one(item.get('title')), 'authors': names,
            'venue': one(item.get('container-title')), 'year': year, 'type': item.get('type'),
            'updates': updates, 'relation': item.get('relation', {})}


def search(query, limit=5, online=False, get=fetch):
    if not query.strip() or len(query) > 300 or not 1 <= limit <= 20:
        raise ValueError('Use a concise public query (1-300 characters), 1-20 results.')
    params = {'query.bibliographic': query, 'rows': limit}
    output = {'request': params, 'source': HOSTS[0], 'limits': LIMITS, 'network_requested': online,
              'state': 'preview', 'candidates': []}
    if online:
        output['checked_at'] = datetime.now(timezone.utc).isoformat()
        status, data = get(HOSTS[0], '/works', params)
        message = data.get('message')
        rows = message.get('items') if isinstance(message, dict) else None
        if status == 'ok' and (not isinstance(rows, list) or not all(isinstance(i, dict) for i in rows)):
            status = 'invalid'
        output['state'] = status
        if status == 'ok':
            output['candidates'] = [metadata(row) for row in rows[:limit]]
    return output


def batch(path, approved_sha256=None, get=fetch, pause=time.sleep):
    raw = Path(path).read_bytes()
    identifiers, invalid = preview_ids(raw.decode('utf-8-sig'))
    digest = hashlib.sha256(raw).hexdigest()
    result = {'input_sha256': digest, 'distinct_dois': identifiers,
              'invalid_lines': invalid, 'sources': HOSTS, 'limits': LIMITS,
              'state': 'preview', 'network_requested': False, 'items': []}
    if approved_sha256 is None:
        return result
    if approved_sha256 != digest or invalid or not 1 <= len(identifiers) <= 25:
        raise ValueError('Recheck the exact file and authorize its SHA-256; 1-25 valid distinct DOIs required.')
    resolve_retraction_signal = load_resolver()
    result.update(state='checked', network_requested=True)
    stopped = set()
    for i, doi in enumerate(identifiers):
        if i:
            pause(1)
        quoted = parse.quote(doi, safe='')
        lookups = ((HOSTS[0], '/works/' + quoted, {}),
                   (HOSTS[1], '/works/doi:' + quoted,
                    {'select': 'id,doi,title,is_retracted,is_pulled,pull_notice_works'}))
        states, records = {}, {}
        for host, url, params in lookups:
            state, response = ('skipped_after_error', {}) if host in stopped else get(host, url, params)
            record = response.get('message') if host == HOSTS[0] else response
            if state == 'ok':
                key = 'DOI' if host == HOSTS[0] else 'doi'
                if not isinstance(record, dict) or normalize_doi(record.get(key)) != doi:
                    state = 'wrong_or_missing_doi'
                elif host == HOSTS[1] and type(record.get('is_retracted')) is not bool:
                    state = 'missing_flag'
            if state in ('rate_limit', 'unavailable'):
                stopped.add(host)
            if state != 'ok':
                result['state'] = 'partial'
            states[host] = state
            records[host] = record if state == 'ok' else {}
        cr, oa = (records[h] for h in HOSTS)
        now = datetime.now(timezone.utc)
        stamp = now.strftime('%Y-%m-%dT%H:%M:%SZ')
        signal = resolve_retraction_signal(
            {'citation_key': f'entry-{i+1}', 'doi': doi},
            openalex={'status': 'checked' if oa else 'degraded', 'record': oa},
            crossref={'status': 'checked' if cr else 'degraded', 'records': [cr] if cr else []},
            checked_at=stamp, recorded_at=stamp,
            stale_after=(now + timedelta(days=1)).strftime('%Y-%m-%dT%H:%M:%SZ'))
        context = signal['retraction_context']
        verdict = context['effective_status']
        summary = metadata(cr) if cr else None
        title = summary['title'] if summary else None
        other = oa.get('title')
        flags = []
        if not cr or not oa:
            flags.append('incomplete_index_coverage')
        if not title or not isinstance(other, str) or not other:
            flags.append('missing_title')
        elif re.sub(r'\W+', '', title.casefold()) != re.sub(r'\W+', '', other.casefold()):
            flags.append('check_title_difference')
        if summary and (summary['updates'] or summary['relation']):
            flags.append('inspect_update_or_version')
        if oa and type(oa.get('is_pulled')) is not bool:
            flags.append('missing_pull_status')
            result['state'] = 'partial'
        if oa.get('is_pulled') is True or oa.get('pull_notice_works'):
            flags.append('inspect_pull_notice')
        if verdict != 'not_retracted':
            flags.append('resolve_status_at_publisher')
        signal_name = verdict
        if verdict == 'not_retracted':
            signal_name = 'no_retraction_flag_in_checked_indexes' if cr and oa else 'unknown'
        result['items'].append({'doi': doi, 'checked_at': stamp, 'index_status': states,
                                'crossref': summary, 'openalex_title': other,
                                'is_pulled': oa.get('is_pulled'), 'pull_notices': oa.get('pull_notice_works'),
                                'signal': signal_name, 'review': flags,
                                'observations': context['resolver_observations'], 'support': 'not_assessed'})
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='action', required=True)
    find = commands.add_parser('search', help='Crossref candidates, no automatic inclusion.')
    find.add_argument('query')
    find.add_argument('--limit', type=int, default=5)
    find.add_argument('--allow-public-query', action='store_true')
    check = commands.add_parser('doi', help='Preview normalized IDs. Only approved DOI tokens leave the machine.')
    check.add_argument('file', type=Path)
    check.add_argument('--allow-doi-network-for-sha256')
    args = parser.parse_args()
    try:
        result = (search(args.query, args.limit, args.allow_public_query) if args.action == 'search'
                  else batch(args.file, args.allow_doi_network_for_sha256))
        print(json.dumps(result, ensure_ascii=False, allow_nan=False))
    except (OSError, ValueError, ArithmeticError) as exc:
        parser.exit(2, 'Metadata check stopped: ' + str(exc) + '\n')
    if (result['state'] not in {'ok', 'checked', 'preview'} or result.get('invalid_lines') or
            any(item['review'] for item in result.get('items', []))):
        parser.exit(1)


if __name__ == '__main__':
    main()
