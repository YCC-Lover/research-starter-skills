"""Compare protected Open XML structures in two DOCX or PPTX files. Never launch Office."""

import argparse
from collections import defaultdict
import hashlib
import io
import json
from pathlib import Path
import re
from zipfile import BadZipFile, ZipFile

from defusedxml import ElementTree as ET


W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
M = '{http://schemas.openxmlformats.org/officeDocument/2006/math}'
P = '{http://schemas.openxmlformats.org/presentationml/2006/main}'
A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
REL = '{http://schemas.openxmlformats.org/package/2006/relationships}'
MAIN = {'.docx': 'word/document.xml', '.pptx': 'ppt/presentation.xml'}
ROOTS = {'.docx': W + 'document', '.pptx': P + 'presentation'}
WORD_PART = re.compile(r'word/(document|header\d+|footer\d+|footnotes|endnotes|comments)\.xml$')
PPT_PART = re.compile(r'ppt/(slides/slide|notesSlides/notesSlide)\d+\.xml$')
LOCKS = {W + key: category for category, keys in {
    'field_code': ['instrText', 'delInstrText', 'fldSimple', 'fldChar'],
    'bookmark': ['bookmarkStart', 'bookmarkEnd'],
    'comment_anchor': ['commentRangeStart', 'commentRangeEnd', 'commentReference'],
    'notes': ['footnoteReference', 'endnoteReference'],
    'control': ['tag', 'dataBinding'],
    'revision': ['ins', 'del', 'moveFrom', 'moveTo']
}.items() for key in keys}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def inspect(path):
    path = Path(path)
    ext = path.suffix.lower()
    if ext not in MAIN or path.stat().st_size > 256 * 1024**2:
        raise ValueError('Expected a DOCX or PPTX up to 256 MiB.')
    raw = path.read_bytes()
    inventory = defaultdict(list)
    with ZipFile(io.BytesIO(raw)) as archive:
        names = archive.namelist()
        if (len(names) > 15000 or len(set(names)) != len(names) or
                not {MAIN[ext], '[Content_Types].xml', '_rels/.rels'}.issubset(names)):
            raise ValueError('Missing, duplicate or excessive package parts.')
        if sum(i.file_size for i in archive.infolist()) > 512 * 1024**2:
            raise ValueError('Package exceeds the uncompressed inspection limit.')
        for name in sorted(names):
            if name.endswith('/'):
                continue
            data = archive.read(name)
            if name.startswith(('word/media/', 'ppt/media/', 'word/embeddings/', 'ppt/embeddings/',
                                'word/charts/', 'ppt/charts/', 'customXml/', 'word/comments',
                                'word/footnotes.', 'word/endnotes.', 'ppt/notesSlides/notesSlide')):
                category = name.split('/')[1].split('.')[0] if '/' in name else name
                inventory['part:' + re.sub(r'\d+$', '', category)].append([name, sha(data)])
            if not name.endswith(('.xml', '.rels')):
                continue
            if len(data) > 32 * 1024**2:
                raise ValueError('An XML part exceeds 32 MiB; use a specialized inspection.')
            tree = ET.fromstring(data, forbid_dtd=True)
            if name == MAIN[ext] and tree.tag != ROOTS[ext]:
                raise ValueError('Unknown main document namespace or type.')
            if name.endswith('.rels'):
                for rel in tree.iter(REL + 'Relationship'):
                    if rel.get('TargetMode') == 'External' or rel.get('Type', '').rsplit('/', 1)[-1] in {
                            'image', 'chart', 'oleObject', 'package', 'hyperlink', 'slide', 'notesSlide'}:
                        inventory['relationship'].append([name, sha(ET.tostring(rel))])
                continue
            if name == MAIN['.pptx']:
                inventory['slide_order'] = [sha(ET.tostring(n)) for n in tree.iter(P + 'sldId')]
            if not WORD_PART.fullmatch(name) and not PPT_PART.fullmatch(name):
                continue
            for node in tree.iter():
                category = LOCKS.get(node.tag)
                if node.tag == M + 'oMath':
                    category = 'equation'
                if node.tag in (W + 'tbl', A + 'tbl'):
                    category = 'native_table'
                if node.tag in (A + 'blip', A + 'hlinkClick', W + 'hyperlink', P + 'oleObj'):
                    category = 'inline_reference'
                if category:
                    # Tail text belongs to the enclosing paragraph, not the field.
                    node.tail = None
                    inventory[category].append([name, sha(ET.tostring(node))])
            if PPT_PART.fullmatch(name) and name.startswith('ppt/slides/'):
                inventory['slides'].append(name)
    return {'sha256': sha(raw), 'type': ext, 'inventory': dict(inventory)}


def compare(before, after):
    a, b = inspect(before), inspect(after)
    if a['type'] != b['type']:
        raise ValueError('Compare like formats only.')
    left, right = a['inventory'], b['inventory']
    keys = sorted(left.keys() | right.keys())
    changes = [key for key in keys if left.get(key) != right.get(key)]
    return {'format': a['type'], 'before_sha256': a['sha256'], 'after_sha256': b['sha256'],
            'counts': {k: [len(left.get(k, [])), len(right.get(k, []))] for k in keys},
            'review': changes, 'files_written': 0,
            'limits': ['Conservative selected-part comparison; harmless reserialization can trigger review.',
                       'Does not validate prose, field results, layout, binding, completeness or Office rendering.',
                       'No links are followed; open only trusted copies in the native viewer.']}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before', type=Path)
    parser.add_argument('after', type=Path)
    args = parser.parse_args()
    try:
        report = compare(args.before, args.after)
    except (ValueError, OSError, BadZipFile, RuntimeError, ET.ParseError, RecursionError) as exc:
        parser.exit(2, 'Package check stopped: ' + str(exc) + '\n')
    print(json.dumps(report, ensure_ascii=False))
    if report['review']:
        parser.exit(1)


if __name__ == '__main__':
    main()
