"""Run read-only public fixtures with the current Python. No model, network, or setup."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
EX = ROOT / 'examples/worked'


def execute(module, name, status, *args):
    # A parent's -S is not inherited. Exercise the same dependency-free path on every machine.
    cmd = [sys.executable, '-B', '-S', str(ROOT / 'skills' / module / 'scripts' / (name + '.py')), *args]
    proc = subprocess.run(cmd, cwd=EX, env={**os.environ, 'PYTHONUTF8': '1'},
                          text=True, capture_output=True, encoding='utf-8', timeout=60)
    if proc.returncode != status:
        raise ValueError(f'{name}: expected exit {status}, got {proc.returncode}. {proc.stderr[-500:]}')
    return json.loads(proc.stdout)


def examples():
    design = execute('rsk-research-design', 'design_check', 1, 'allocation', 'allocation.csv')
    split = execute('rsk-research-design', 'design_check', 1, 'split', 'splits.csv')
    preview = execute('rsk-literature', 'literature_check', 0, 'doi', 'public-dois.txt')
    pairs = execute('rsk-experiments-figures', 'compare_groups', 0, 'paired.csv', '--groups', 'before', 'after',
                    '--design', 'paired', '--technical', 'mean')
    trace = execute('research-starter-paper', 'research_trace', 1, 'trace.tsv')
    reply = execute('rsk-rebuttal', 'check_replies', 1, 'issues.tsv', 'replies.tsv', 'paired-note.md')
    sharing = execute('rsk-research-workflow', 'check_access', 1, 'access.tsv')
    rows = [
        ('批次与处理无法分开', 'Treatment and batch cannot be separated',
         'disconnected_conditions_and_blocks' in design['review']),
        ('device01 同时进入训练与测试', 'device01 occurs in train and test',
         split['overlap'] == {'device01': ['test', 'train']}),
        ('清单归为 2 个 DOI，仅预览，未联网', '2 distinct DOIs; offline preview only',
         not preview['network_requested'] and len(preview['distinct_dois']) == 2),
        ('9 条读数，4 对单位，平均差 +1 个百分点', '9 readings, 4 pairs, mean difference +1 percentage point',
         sum(g['n_readings'] for g in pairs['groups']) == 9 and pairs['paired_differences'] == [2, 1, 3, -2]
         and pairs['contrast']['mean_difference'] == 1 and pairs['inference'] is None),
        ('P1 尚在计划中', 'P1 remains a plan', trace['needs_review'] == ['P1']),
        ('R2 的独立验证尚未完成', 'Independent verification for R2 is pending',
         reply['findings'] == {'R2': ['pending']} and not reply['missing'] and not reply['unexpected']),
        ('S1 仅预留，不能声称代码已公开', 'S1 is reserved, not published',
         sharing['needs_review'] == ['S1'] and 'not_released' in sharing['items']['S1']['review']),
    ]
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lang', choices=['zh', 'en'], default='zh')
    args = parser.parse_args()
    english = args.lang == 'en'
    if not english and sys.stdout.encoding:
        try:
            '合成教学'.encode(sys.stdout.encoding)
        except UnicodeEncodeError:
            english = True
    try:
        rows = examples()
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        parser.exit(2, 'Demo stopped: ' + str(exc) + '\n')
    print('Offline teaching examples. Expected findings:' if english else '离线教学示例，以下为预设问题的核对结果：')
    for zh, en, matched in rows:
        print(('[OK] ' if matched else '[CHECK] ') + (en if english else zh))
    if not all(r[2] for r in rows):
        parser.exit(1, 'Unexpected fixture result. Inspect examples/worked/checks.md.\n')
    print('examples/worked/checks.md')


if __name__ == '__main__':
    main()
