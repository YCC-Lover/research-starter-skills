"""Read-only comparison of common protected spans in Markdown, text and LaTeX."""

import argparse
from collections import Counter
from html.parser import HTMLParser
import json
from pathlib import Path
import re


# ASCII boundaries keep digits beside Han characters visible. Restrict separated
# units so an ordinary following word ("12 samples") is not locked as a unit.
UNIT = (r'(?:[kMGTmunpμµ]?(?:Hz|Pa|mol|[gmsLlhWJVAKN])|MPa|bar|rpm|min|hr|'
        r'[°º][CF]|[℃℉%％‰]|个|次|秒|分钟|小时|天|年|月|日|毫米|厘米|米|克|毫克|毫升|百分点)')
NUMBER = re.compile(
    r'(?<![A-Za-z_0-9])(?:[<>≤≥≈≠]=?[ \t]*)?[+−-]?(?:\d+(?:[.,]\d+)*|\.\d+)(?:[eE][+−-]?\d+)?'
    rf'(?:[ \t]*{UNIT}(?:/{UNIT})*(?:[²³]|[−-]\d+)?(?![A-Za-z])|[A-Za-zμµ]+(?:/[A-Za-zμµ]+)*)?'
)
SCOPE = re.compile(r'尚未|并未|不能|没有|未|无|不|仅|可能|提示|推测|显著|所有|全部|至少|至多|'
                   r'\b(?:no|not|never|without|all|every|only|may|might|could|significantly?)\b', re.I)


class LinkTargets(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.targets = []

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name in {'href', 'src'} and value is not None:
                self.targets.append(value)

    handle_startendtag = handle_starttag


def markdown_targets(text):
    targets = []
    for start in re.finditer(r'(?<!\\)\]\(', text):
        depth, end = 1, start.end()
        while end < len(text) and depth:
            if text[end] == '\\':
                end += 2
                continue
            if text[end] == '(':
                depth += 1
            elif text[end] == ')':
                depth -= 1
            end += 1
        if depth == 0:
            targets.append(text[start.end():end - 1])
    targets.extend(re.findall(r'(?m)^ {0,3}\[[^\]\n]+\]:[ \t]*(.+)$', text))
    return targets


def spans(text):
    result = {'frontmatter': [], 'code': [], 'link_targets': [], 'citations': [], 'math': [], 'numbers': []}
    frontmatter = re.match(r'\A---\n.*?\n(?:---|\.\.\.)\s*(?:\n|$)', text, re.S)
    if frontmatter:
        result['frontmatter'].append(frontmatter.group())
        text = text[frontmatter.end():]
    lines = text.splitlines(keepends=True)
    plain, block, fence = [], [], None
    for line in lines:
        opening = re.match(r'^ {0,3}(`{3,}|~{3,})(.*)', line)
        if fence is None and opening:
            fence = opening.group(1)
            block = [line]
        elif fence is not None:
            block.append(line)
            if re.fullmatch(r' {0,3}' + re.escape(fence[0]) + '{' + str(len(fence)) + r',}[ \t]*(?:\n)?', line):
                result['code'].append(''.join(block))
                block, fence = [], None
        else:
            plain.append(line)
    if fence is not None:
        result['code'].append(''.join(block))
    text = ''.join(plain)
    inline = re.compile(r'(?<!`)(`+)(?!`)(.+?)(?<!`)\1(?!`)', re.S)
    result['code'].extend(match.group() for match in inline.finditer(text))
    text = inline.sub('', text)
    result['link_targets'] = markdown_targets(text)
    html = LinkTargets()
    html.feed(text)
    result['link_targets'].extend(html.targets)
    result['link_targets'].extend(re.findall(r'<((?:https?://|mailto:)[^<>]+)>', text))
    result['citations'] = re.findall(
        r'\\(?:[a-zA-Z]*[Cc]ite\w*|[Cc]ref|ref|eqref|autoref|label)\*?(?:\[[^\]]*\])*\{[^}]*\}'
        r'|(?<![A-Za-z0-9_@])@[A-Za-z][A-Za-z0-9_:./-]*'
        r'|\[\d[\d,;，\s–-]*\]|<!--ref:[^>]+-->', text)
    math = re.compile(r'(?s)\\\[.*?\\\]|\\\(.*?\\\)|(?<!\\)\$\$.*?(?<!\\)\$\$|(?<![\\$])\$(?!\$).*?(?<![\\$])\$(?!\$)|\\begin\{(equation\*?|align\*?|gather\*?)\}.*?\\end\{\1\}')
    result['math'] = [match.group() for match in math.finditer(text)]
    result['numbers'] = NUMBER.findall(text)
    return result


def protected(text):
    return {name: Counter(values) for name, values in spans(text).items()}


def compare(before, after):
    original, revised = spans(before), spans(after)
    changes = []
    sequence = []
    for kind, tokens in original.items():
        left, right = Counter(tokens), Counter(revised[kind])
        if left != right:
            changes.append({'kind': kind, 'removed': list((left - right).elements()),
                            'added': list((right - left).elements())})
        elif tokens != revised[kind] and kind in ('numbers', 'citations', 'math'):
            sequence.append(kind)
    scope = SCOPE.findall(before.casefold()) != SCOPE.findall(after.casefold())
    return {'protected_spans_unchanged': not changes, 'changes': changes,
            'sequence_review': sequence, 'scope_review': scope,
            'needs_review': bool(changes or sequence or scope),
            'limits': ['Lexical checks cover common Markdown/text/LaTeX forms, not a complete document parser.',
                       'No semantic, authorship, scientific-validity or AI-detection judgment is made.',
                       'Negation, quantifiers, units, scope and author voice also need contextual review.'],
            'files_written': 0}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before', type=Path)
    parser.add_argument('after', type=Path)
    parser.add_argument('--strict', action='store_true', help='Also stop on order and wording review signals.')
    args = parser.parse_args()
    try:
        if args.before.suffix.lower() not in {'.md', '.txt', '.tex'} or args.after.suffix.lower() not in {'.md', '.txt', '.tex'}:
            raise ValueError('Export prose to MD/TXT/TEX first; this tool does not edit or parse Word/PDF binaries.')
        result = compare(args.before.read_text(encoding='utf-8-sig'), args.after.read_text(encoding='utf-8-sig'))
    except (ValueError, OSError) as error:
        parser.exit(2, 'Prose check failed: ' + str(error) + '\n')
    print(json.dumps(result, ensure_ascii=False))
    if not result['protected_spans_unchanged'] or args.strict and result['needs_review']:
        parser.exit(1)


if __name__ == '__main__':
    main()
