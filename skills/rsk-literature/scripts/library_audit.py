"""Audit explicit local BibTeX/RIS files and literal TeX citation keys without compiling TeX."""

import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit


def read(path):
    if not path.is_file() or path.stat().st_size > 16 * 1024**2:
        raise ValueError('Select a regular UTF-8 input up to 16 MiB.')
    raw = path.read_bytes()
    return raw.decode('utf-8-sig'), hashlib.sha256(raw).hexdigest()


def doi_key(value):
    doi = str(value).strip()
    if re.match(r'https?://(?:dx\.)?doi\.org/', doi, re.I):
        doi = unquote(urlsplit(doi).path.lstrip('/'))
    doi = re.sub(r'^doi:\s*', '', doi, flags=re.I).lower()
    return doi if re.fullmatch(r'10\.[0-9]{4,9}/[^\s{}<>]+', doi) else None


def records(path, text, review):
    if path.suffix.lower() == '.bib':
        import bibtexparser
        parsed = bibtexparser.parse_string(text)
        for block in parsed.failed_blocks:
            review.append({'reason': type(block).__name__, 'line': block.start_line + 1,
                           'key': getattr(block, 'key', None)})
        for entry in parsed.entries:
            fields = {f.key.lower(): f.value for f in entry.fields}
            if len(fields) != len(entry.fields):
                review.append({'reason': 'duplicate_field', 'key': entry.key})
            yield entry.key, fields.get('title'), fields.get('doi')
    elif path.suffix.lower() == '.ris':
        import rispy
        # rispy accepts incomplete exports; check record boundaries independently.
        opened = False
        starts = 0
        for line in text.splitlines():
            if re.match('^TY  - ', line):
                if opened:
                    raise ValueError('Nested RIS record or missing ER tag.')
                opened = True
                starts += 1
            if re.fullmatch(r'ER  -\s*', line):
                if not opened:
                    raise ValueError('Unexpected RIS end tag.')
                opened = False
        rows = rispy.loads(text)
        if opened or len(rows) != starts:
            raise ValueError('Incomplete RIS export or unparsed records.')
        for i, row in enumerate(rows, 1):
            yield 'record-' + str(i), row.get('title') or row.get('primary_title'), row.get('doi')
    else:
        raise ValueError('Select a .bib or .ris file.')


def citations(text, review, index):
    from pylatexenc.latexwalker import LatexWalker, get_default_latex_context_db
    from pylatexenc.macrospec import MacroSpec
    names = ('cite Cite citep Citep citet Citet citealt citealp citeauthor citeyear citeyearpar nocite '
             'parencite textcite autocite footcite supercite fullcite smartcite').split()
    # Avoid executing any macros, opening included files or expanding bibliography commands.
    context = get_default_latex_context_db()
    context.add_context_category('rsk-keys', macros=[MacroSpec(n, '*[[{') for n in names], prepend=True)
    walker = LatexWalker(text, latex_context=context, tolerant_parsing=False)

    def walk(nodes):
        for node in nodes:
            if getattr(node, 'environmentname', '') in {'verbatim', 'verbatim*', 'lstlisting', 'minted'}:
                continue
            name = getattr(node, 'macroname', '')
            args = getattr(getattr(node, 'nodeargd', None), 'argnlist', []) or []
            pos = {'input': index, 'line': walker.pos_to_lineno_colno(node.pos)[0]}
            if name in names:
                arg = args[-1]
                raw = arg.latex_verbatim()
                if (raw.startswith('{') and raw.endswith('}') and
                        all(type(v).__name__ == 'LatexCharsNode' for v in getattr(arg, 'nodelist', []))):
                    keys = [k.strip() for k in raw[1:-1].split(',')]
                    if all(re.fullmatch(r'[^\s\\#{}%*,]+', k) for k in keys):
                        for key in keys:
                            yield key, pos
                        continue
                review.append({'reason': 'dynamic_or_wildcard_key', **pos})
                continue
            if name in {'input', 'include', 'subfile'} or 'cite' in name.lower():
                review.append({'reason': 'unexpanded_command', 'command': name, **pos})
            for arg in args:
                if arg is not None:
                    yield from walk([arg])
            yield from walk(getattr(node, 'nodelist', None) or [])

    try:
        yield from walk(walker.get_latex_nodes()[0])
    except Exception as exc:
        raise ValueError(f'Cannot parse TeX input {index}: {type(exc).__name__}; inspect locally.') from exc


def audit(library, chapters=()):
    path = Path(library)
    if chapters and path.suffix.lower() != '.bib':
        raise ValueError('RIS record IDs are not TeX citation keys; pair your TeX files with a .bib export.')
    text, digest = read(path)
    review, keys = [], set()
    grouped, locations = defaultdict(list), defaultdict(list)
    count = 0
    for key, title, doi in records(path, text, review):
        count += 1
        if not key or key in keys:
            review.append({'reason': 'missing_or_duplicate_key', 'key': key})
        keys.add(key)
        if not title or not str(title).strip():
            review.append({'reason': 'check_missing_title', 'key': key})
        if doi:
            normalized = doi_key(doi)
            if normalized:
                grouped[normalized].append(key)
            else:
                review.append({'reason': 'check_doi_format', 'key': key})
    if not count:
        raise ValueError('No readable library entries.')
    files = []
    for i, chapter in enumerate(chapters, 1):
        source = Path(chapter)
        if source.suffix.lower() != '.tex':
            raise ValueError('Only explicitly listed .tex files may be checked.')
        body, sha = read(source)
        files.append({'input': i, 'sha256': sha})
        for key, location in citations(body, review, i):
            locations[key].append(location)
    return {'parsed_records': count, 'library_sha256': digest, 'tex': files,
            'duplicate_doi_candidates': {k: v for k, v in grouped.items() if len(v) > 1},
            'citations': dict(locations), 'missing_keys': sorted(locations.keys() - keys),
            'review': review, 'files_written': 0, 'network_used': False,
            'limits': ['Local structural checks only. No metadata, text support or publisher status verified.',
                       'No macro expansion, include traversal, compilation or deletion recommendation.',
                       'TeX locations are 1-based and refer to supplied files in argument order.',
                       'Inspect generated keys, customized commands, parse failures and versions separately.']}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('library', type=Path)
    parser.add_argument('--tex', type=Path, nargs='+', default=[])
    args = parser.parse_args()
    try:
        report = audit(args.library, args.tex)
    except (ValueError, OSError, ImportError, LookupError, RecursionError) as exc:
        parser.exit(2, 'Library check stopped: ' + str(exc) + '\n')
    print(json.dumps(report, ensure_ascii=False))
    if report['missing_keys'] or report['duplicate_doi_candidates'] or report['review']:
        parser.exit(1)


if __name__ == '__main__':
    main()
