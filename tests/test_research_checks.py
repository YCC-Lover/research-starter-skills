"""Small reproducible fixtures for v2.2 single-task checks, never a network call."""

import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile


ROOT = Path(__file__).resolve().parents[1]
EX = ROOT / 'examples/worked'


def load(skill, name):
    path = ROOT / 'skills' / skill / 'scripts' / (name + '.py')
    spec = importlib.util.spec_from_file_location('test_module_' + name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


DESIGN = load('rsk-research-design', 'design_check')
COMPARE = load('rsk-experiments-figures', 'compare_groups')
TRACE = load('research-starter-paper', 'research_trace')
ACCESS = load('rsk-research-workflow', 'check_access')
REPLIES = load('rsk-rebuttal', 'check_replies')
OFFICE = load('rsk-paper-writing', 'office_guard')
LIBRARY = load('rsk-literature', 'library_audit')
DOIS = load('rsk-literature', 'literature_check')


class LocalCase(unittest.TestCase):
    def setUp(self):
        self.work = Path(tempfile.mkdtemp(prefix='rsk-checks-'))

    def file(self, name, text):
        dest = self.work / name
        dest.write_text(text, encoding='utf-8')
        return dest


class DesignTests(LocalCase):
    def test_batch_confounded(self):
        result = DESIGN.check(EX / 'allocation.csv', 'allocation')
        self.assertIn('disconnected_conditions_and_blocks', result['review'])
        self.assertEqual(result['connected_components'], [['control'], ['treated']])

    def test_partial_block_can_be_connected(self):
        path = self.file('b.csv', 'condition,unit_id,block\nA,1,x\nB,2,x\nB,3,y\nC,4,y\nA,5,x\nC,6,y\n')
        result = DESIGN.check(path, 'allocation')
        self.assertEqual(result['connected_components'], [['A', 'B', 'C']])
        self.assertEqual(result['review'], ['incomplete_blocks_review'])

    def test_complete(self):
        path = self.file('b.csv', 'condition,unit_id,block\nA,1,x\nB,2,x\nB,3,y\nA,4,y\n')
        self.assertFalse(DESIGN.check(path, 'allocation')['review'])

    def test_shared_devices_not_training_repeats(self):
        result = DESIGN.check(EX / 'splits.csv', 'split')
        self.assertEqual(result['overlap'], {'device01': ['test', 'train']})
        self.assertEqual(result['units_per_split']['train'], 2)
        self.assertEqual(result['row_counts']['train'], 3)

    def test_reject_repeated_allocation(self):
        bad = self.file('a.csv', 'unit_id,condition,block\n1,A,x\n1,B,y\n')
        with self.assertRaisesRegex(ValueError, 'one row'):
            DESIGN.check(bad, 'allocation')


class CompareTests(LocalCase):
    header = 'group,unit_id,reading_id,value,unit\n'
    groups = ['before', 'after']

    def test_confirm_repeats(self):
        with self.assertRaisesRegex(ValueError, 'technical'):
            COMPARE.analyze(EX / 'paired.csv', self.groups, 'paired')

    def test_paired_equal_unit_weights(self):
        result = COMPARE.analyze(EX / 'paired.csv', self.groups, 'paired', 'mean')
        self.assertEqual(result['paired_differences'], [2, 1, 3, -2])
        self.assertEqual([g['mean'] for g in result['groups']], [25.5, 26.5])
        self.assertEqual(result['groups'][1]['n_units'], 4)
        self.assertEqual(result['groups'][1]['n_readings'], 5)
        self.assertEqual(result['contrast']['unit'], 'percentage points')
        self.assertIsNone(result['inference'])

    def test_paired_interval_reverses_with_group_order(self):
        a, b = [COMPARE.analyze(EX / 'paired.csv', g, 'paired', 'mean', True)
                for g in (self.groups, self.groups[::-1])]
        self.assertEqual(b['contrast']['mean_difference'], -1)
        self.assertAlmostEqual(a['inference']['p'], .422826, places=5)
        self.assertEqual(a['inference']['df'], 3)
        self.assertAlmostEqual(a['inference']['difference_ci95'][0], -2.4374, places=3)
        self.assertAlmostEqual(a['inference']['difference_ci95'][0], -b['inference']['difference_ci95'][1])

    def test_welch(self):
        path = self.file('i.csv', self.header + 'a,1,a,1,g\na,2,a,3,g\nb,3,a,2,g\nb,4,a,6,g\n')
        result = COMPARE.analyze(path, ['a', 'b'], 'independent', infer=True)
        self.assertEqual(result['inference']['test'], 'Welch t')
        self.assertAlmostEqual(result['inference']['t'], 2 / 5**.5)
        self.assertAlmostEqual(result['inference']['df'], 25 / 17)

    def test_reject_incomparable_and_nonfinite(self):
        for design, extra in [('independent', 'b,U,a,3,g'), ('paired', 'b,V,a,3,g'),
                              ('paired', 'b,U,a,3,kg'), ('paired', 'b,U,a,nan,g'),
                              ('paired', 'b,U,a,inf,g'), ('paired', 'a,U,a,3,g\nb,U,b,1,g'),
                              ('paired', 'b,U,b,,g'), ('paired', 'b,U,b,1,g,extra')]:
            with self.subTest(extra=extra), self.assertRaises(ValueError):
                COMPARE.read_units((self.header + 'a,U,a,1,g\n' + extra).encode(), ['a', 'b'], design, 'mean')

    def test_no_fake_precision(self):
        for extra in ('', 'a,2,a,3,g\nb,2,a,4,g\n'):
            path = self.file('i.csv', self.header + 'a,1,a,1,g\nb,1,a,2,g\n' + extra)
            with self.assertRaises(ValueError):
                COMPARE.analyze(path, ['a', 'b'], 'paired', infer=True)

    def test_real_plot_refuses_overwrite(self):
        data = COMPARE.analyze(EX / 'paired.csv', self.groups, 'paired', 'mean')
        output = self.work / 'plot.png'
        COMPARE.plot(data, output, 'Retention')
        self.assertEqual(data['y_label'], 'Retention (%)')
        self.assertTrue(output.read_bytes().startswith(b'\x89PNG'))
        with self.assertRaises(ValueError):
            COMPARE.plot(data, output)
        self.assertEqual(data['plot_sha256'], hashlib.sha256(output.read_bytes()).hexdigest())


class TraceTests(LocalCase):
    def test_plan_not_completed(self):
        result = TRACE.audit(EX / 'trace.tsv')
        self.assertEqual(result['needs_review'], ['P1'])
        self.assertEqual(result['nodes']['C1']['line'], 4)

    def test_transitive_baseline_and_removed_nodes(self):
        for name in ('trace.tsv', 'paired.csv', 'paired-note.md'):
            (self.work / name).write_bytes((EX / name).read_bytes())
        path = self.work / 'trace.tsv'
        baseline = self.file('prior.json', json.dumps(TRACE.audit(path)))
        self.file('paired.csv', (EX / 'paired.csv').read_text().replace('20,%', '19,%'))
        self.file('trace.tsv', path.read_text().split('P1\t')[0])
        result = TRACE.audit(path, baseline)
        self.assertEqual(result['removed_ids'], ['P1'])
        self.assertEqual(result['nodes']['D1']['reasons'], ['file_changed'])
        self.assertEqual(result['nodes']['A1']['review_upstream'], ['C1'])
        self.assertEqual(result['nodes']['R1']['review_upstream'], ['M1'])
        self.assertNotIn('Q1', result['needs_review'])

    def test_mapping_only_change(self):
        for name in ('trace.tsv', 'paired.csv', 'paired-note.md'):
            (self.work / name).write_bytes((EX / name).read_bytes())
        path = self.work / 'trace.tsv'
        old = self.file('prior.json', json.dumps(TRACE.audit(path)))
        self.file('trace.tsv', path.read_text().replace('Results', 'Other'))
        self.assertIn('mapping_changed', TRACE.audit(path, old)['nodes']['C1']['reasons'])

    def test_ambiguous_anchors_and_manual(self):
        self.file('a.md', 'repeat repeat')
        self.file('b.bin', 'other')
        rows = ('A\tsource\tobserved\ta.md\tbody\trepeat\t-\n'
                'B\tanalysis\tobserved\tb.bin\tbody\tother\tA\n'
                'C\tclaim\tobserved\tabsent.md\tbody\tmissing\tB\n')
        result = TRACE.audit(self.file('x.tsv', '\t'.join(TRACE.HEADER) + '\n' + rows))['nodes']
        self.assertIn('anchor_ambiguous', result['A']['reasons'])
        self.assertIn('manual_locator_check', result['B']['reasons'])
        self.assertIn('file_missing', result['C']['reasons'])

    def test_invalid_edges_and_paths(self):
        for path, edge in [('a.txt', 'A'), ('a.txt', 'Z'), ('../a', '-'), ('/a', '-'), ('./a', '-')]:
            text = '\t'.join(TRACE.HEADER) + f'\nA\tsource\tobserved\t{path}\tbody\ttext\t{edge}\n'
            with self.assertRaises(ValueError):
                TRACE.audit(self.file('a.tsv', text))


class AccessAndRepliesTests(LocalCase):
    def test_access_is_not_a_network_check(self):
        result = ACCESS.check(EX / 'access.tsv')
        self.assertEqual(result['needs_review'], ['S1'])
        self.assertIn('not_released', result['items']['S1']['review'])
        self.assertFalse(result['network_checked'])
        self.assertNotIn('Teaching archive', json.dumps(result))

    def test_access_needs_evidence_and_stable_location(self):
        row = 'x\tcode\trepository\tavailable\tv2\thttps://example.org/a?q=one\tMIT\t\t-\n'
        data = '\t'.join(ACCESS.HEADER) + '\n' + row
        findings = ACCESS.check(self.file('a.tsv', data))['items']['x']['review']
        self.assertEqual(findings, ['missing_verification_date', 'supply_public_https_landing_page'])
        for when in ('9999-12-31', '2020-02-30', 'tomorrow'):
            with self.assertRaises(ValueError):
                ACCESS.check(self.file('a.tsv', data.replace('\t-\n', '\t' + when + '\n')))

    def test_changed_and_planned_are_different(self):
        result = REPLIES.audit(EX / 'issues.tsv', EX / 'replies.tsv', EX / 'paired-note.md')
        self.assertEqual(result['findings'], {'R2': ['pending']})
        self.assertEqual(result['lines']['R1b'], 3)
        self.assertIsNone(result['previous_sha256'])

    def test_not_a_new_change(self):
        result = REPLIES.audit(EX / 'issues.tsv', EX / 'replies.tsv', EX / 'paired-note.md', EX / 'paired-note.md')
        self.assertIn('anchor_already_in_previous_draft', result['findings']['R1b'])

    def test_coverage_and_claimed_actions(self):
        rows = ('id\tstatus\tresponse\tanchor\tbasis\nR1a\tchanged\tWe revised.\tunit\there\n'
                'R1b\tplanned\tWe have performed an experiment.\t\tplan\nR3\topen\t\t\tlater\n')
        result = REPLIES.audit(EX / 'issues.tsv', self.file('r.tsv', rows), EX / 'paired-note.md')
        self.assertEqual(result['missing'], ['R2'])
        self.assertEqual(result['unexpected'], ['R3'])
        self.assertIn('ambiguous_anchor', result['findings']['R1a'])
        self.assertIn('check_completion_language', result['findings']['R1b'])
        self.assertIn('missing_answer_or_basis', result['findings']['R3'])



class OfficeTests(LocalCase):
    def package(self, name, main, others=None):
        dest = self.work / name
        with zipfile.ZipFile(dest, 'x') as z:
            z.writestr('_rels/.rels', '<Relationships/>')
            z.writestr('[Content_Types].xml', '<Types/>')
            z.writestr(OFFICE.MAIN[dest.suffix], main)
            for key, body in (others or {}).items():
                z.writestr(key, body)
        return dest

    def test_word_selection_not_plain_text(self):
        template = ('<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                    '<w:body><w:p><w:t>prose</w:t><w:instrText>REF a</w:instrText>'
                    '<w:commentReference w:id="2"/></w:p></w:body></w:document>')
        a = self.package('a.docx', template, {'word/comments.xml': '<a/>'})
        b = self.package('b.docx', template.replace('prose', 'new'), {'word/comments.xml': '<a/>'})
        c = self.package('c.docx', template.replace('REF a', 'REF b'), {'word/comments.xml': '<b/>'})
        self.assertFalse(OFFICE.compare(a, b)['review'])
        result = OFFICE.compare(a, c)
        self.assertEqual(result['counts']['field_code'], [1, 1])
        self.assertEqual(result['review'], ['field_code', 'part:comments'])

    def test_ppt_order_table_and_media(self):
        main = ('<p:presentation xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
                '<p:sldId id="1"/><p:sldId id="2"/></p:presentation>')
        slide = '<a:tbl xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:t>12</a:t></a:tbl>'
        a = self.package('a.pptx', main, {'ppt/slides/slide1.xml': slide, 'ppt/media/image1.png': b'one'})
        b = self.package('b.pptx', main.replace('id="1"', 'id="3"'),
                         {'ppt/slides/slide1.xml': slide.replace('12', '14'), 'ppt/media/image1.png': b'two'})
        self.assertEqual(OFFICE.compare(a, b)['review'], ['native_table', 'part:media', 'slide_order'])

    def test_unknown_package_and_forbidden_dtd(self):
        for name, body in [('bad.docx', '<wrong/>'), ('dtd.docx', '<!DOCTYPE test><test/>')]:
            with self.assertRaises(ValueError):
                OFFICE.inspect(self.package(name, body))


class LibraryTests(LocalCase):
    def test_example_citations_and_comments(self):
        result = LIBRARY.audit(EX / 'sample.bib', [EX / 'sample.tex'])
        self.assertEqual(result['parsed_records'], 3)
        self.assertEqual(result['missing_keys'], ['MissingKey'])
        self.assertEqual(result['citations']['MissingKey'], [{'input': 1, 'line': 3}])
        self.assertEqual(list(result['duplicate_doi_candidates'].values()), [['TenRules', 'SecondExport']])
        self.assertFalse(result['network_used'])

    def test_duplicate_key_and_ris(self):
        bib = self.file('a.bib', '@article{dup, title={First}}\n@book{dup,title={Second}}\n')
        result = LIBRARY.audit(bib)
        self.assertIn('DuplicateBlockKeyBlock', [item['reason'] for item in result['review']])
        record = 'TY  - JOUR\nTI  - One\nDO  - 10.1234/test\nER  - \n'
        ris = self.file('a.ris', record + '\n' + record)
        result = LIBRARY.audit(ris)
        self.assertEqual(result['duplicate_doi_candidates']['10.1234/test'], ['record-1', 'record-2'])
        with self.assertRaisesRegex(ValueError, 'RIS record IDs'):
            LIBRARY.audit(ris, [EX / 'sample.tex'])
        with self.assertRaisesRegex(ValueError, 'Incomplete'):
            LIBRARY.audit(self.file('b.ris', record.split('ER  -')[0]))

    def test_no_expansion_or_input_traversal(self):
        tex = self.file('part.tex', r'\section{A \citep*[see][p. 2]{TenRules,FigureCorrection}}'
                        r'\input{does-not-exist}\nocite{*}\begin{verbatim}\cite{ignored}\end{verbatim}')
        result = LIBRARY.audit(EX / 'sample.bib', [tex])
        self.assertEqual(set(result['citations']), {'TenRules', 'FigureCorrection'})
        self.assertEqual([r['reason'] for r in result['review']], ['unexpanded_command', 'dynamic_or_wildcard_key'])


class MetadataTests(LocalCase):
    def setUp(self):
        super().setUp()
        self.calls = []
        self.path = self.file('list.txt', 'https://doi.org/10.1234/Study secret-note\n10.1234/study\n')
        self.digest = hashlib.sha256(self.path.read_bytes()).hexdigest()
        self.cr = {'DOI': '10.1234/study', 'title': ['Study'],
                   'updated-by': [{'DOI': '10.1234/update', 'type': 'correction'}]}
        self.oa = {'doi': 'https://doi.org/10.1234/study', 'title': 'Study', 'is_retracted': False, 'is_pulled': False}

    def fetch(self, host, path, params):
        self.calls.append((host, path, params))
        return ('ok', {'message': self.cr}) if host == DOIS.HOSTS[0] else ('ok', self.oa)

    def test_offline_previews_do_not_contact_hosts(self):
        self.assertEqual(DOIS.search('public', get=self.fetch)['state'], 'preview')
        self.assertEqual(DOIS.batch(self.path, get=self.fetch)['distinct_dois'], ['10.1234/study'])
        self.path.write_text('10.1234/study\n', encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'SHA-256'):
            DOIS.batch(self.path, self.digest, get=self.fetch)
        self.assertFalse(self.calls)

    def test_preview_ignores_resolver_tracking_and_note_boundaries(self):
        text = ('# public list\rhttps://dx.doi.org/10.1234%2FStudy?private=true#fragment '
                'note\u202810.1234/hidden\r\ndoi:10.1234/STUDY.\n'
                'https://doi.org/10.1234/secret%20note\nhttps://notdoi.org/10.1234/no\n'
                '10.1234/data\f10.1234/note\nhttps://doi.org/10.1234/%ff')
        self.assertEqual(DOIS.preview_ids(text), (['10.1234/study', '10.1234/data'], [4, 5, 7]))

    def test_preview_cli_in_isolated_standard_library(self):
        command = [sys.executable, '-B', '-I', '-S', DOIS.__file__, 'doi', str(self.path)]
        result = subprocess.run(command, capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)
        preview = json.loads(result.stdout)
        self.assertFalse(preview['network_requested'])
        self.assertEqual(preview['distinct_dois'], ['10.1234/study'])
        self.assertEqual(preview['input_sha256'], self.digest)
        self.assertNotIn('secret-note', result.stdout)

    def test_note_and_correction(self):
        result = DOIS.batch(self.path, self.digest, self.fetch)
        self.assertEqual(len(self.calls), 2)
        self.assertNotIn('secret-note', str(self.calls) + str(result))
        item = result['items'][0]
        self.assertIn('inspect_update_or_version', item['review'])
        self.assertEqual(item['signal'], 'no_retraction_flag_in_checked_indexes')
        self.assertEqual(item['support'], 'not_assessed')

    def test_both_indexes_unavailable_never_clear(self):
        result = DOIS.batch(self.path, self.digest, lambda *args: ('no_record', {}))
        self.assertEqual(result['state'], 'partial')
        self.assertEqual(result['items'][0]['signal'], 'unknown')

    def test_partial_index_is_unknown(self):
        for field, value in [('is_retracted', 0), ('doi', '10.1234/other')]:
            self.oa[field] = value
            result = DOIS.batch(self.path, self.digest, self.fetch)
            self.assertEqual(result['state'], 'partial')
            self.assertEqual(result['items'][0]['signal'], 'unknown')
            self.oa['is_retracted'] = False

    def test_pull_is_distinct_from_retraction(self):
        self.oa.update(is_pulled=True, title='Check this', pull_notice_works=[{'link_type': 'withdrawal'}])
        item = DOIS.batch(self.path, self.digest, self.fetch)['items'][0]
        self.assertIn('inspect_pull_notice', item['review'])
        self.assertIn('check_title_difference', item['review'])
        self.assertNotEqual(item['signal'], 'retracted')

    def test_conflict_does_not_clear(self):
        self.cr['updated-by'][0]['type'] = 'retraction'
        item = DOIS.batch(self.path, self.digest, self.fetch)['items'][0]
        self.assertEqual(item['signal'], 'disputed')
        self.assertIn('resolve_status_at_publisher', item['review'])

    def test_bad_entry_and_size_bound(self):
        for body in ('private text', '\n'.join('10.1234/' + str(i) for i in range(26))):
            path = self.file('input.txt', body)
            with self.assertRaises(ValueError):
                DOIS.batch(path, hashlib.sha256(path.read_bytes()).hexdigest(), self.fetch)
        self.assertFalse(self.calls)

    def test_rate_limit_stops_requests(self):
        path = self.file('batch.txt', '10.1234/a\n10.1234/b\n')

        def limited(host, *_):
            self.calls.append(host)
            return 'rate_limit', {}

        result = DOIS.batch(path, hashlib.sha256(path.read_bytes()).hexdigest(), limited, lambda _: None)
        self.assertEqual(self.calls, list(DOIS.HOSTS))
        self.assertEqual(set(result['items'][1]['index_status'].values()), {'skipped_after_error'})

    def test_candidates_only(self):
        result = DOIS.search('query', 1, True, lambda *_: ('ok', {'message': {'items': [self.cr, self.cr]}}))
        self.assertEqual(len(result['candidates']), 1)
        self.assertEqual(DOIS.search('query', 1, True, self.fetch)['state'], 'invalid')
        with self.assertRaises(ValueError):
            DOIS.search('query', 21, True, self.fetch)


class CommandTests(unittest.TestCase):
    def test_public_examples_run_without_site_packages(self):
        result = subprocess.run([sys.executable, '-B', '-S', str(ROOT / 'scripts/try_examples.py'),
                                 '--lang', 'en'], cwd=tempfile.gettempdir(), capture_output=True, text=True,
                                timeout=120)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.count('[OK]'), 7)

    def test_cli_review_and_input_exit_codes(self):
        cases = [
            (DESIGN, ['allocation', EX / 'allocation.csv'], 1),
            (COMPARE, [EX / 'paired.csv', '--design', 'paired', '--groups', 'before', 'after'], 2),
            (TRACE, [EX / 'trace.tsv'], 1),
            (ACCESS, [EX / 'access.tsv'], 1),
            (REPLIES, [EX / 'issues.tsv', EX / 'replies.tsv', EX / 'paired-note.md'], 1),
            (OFFICE, [EX / 'paired-note.md', EX / 'paired-note.md'], 2),
            (DOIS, ['doi', EX / 'public-dois.txt'], 0),
            (LIBRARY, [EX / 'sample.bib', '--tex', EX / 'sample.tex'], 1),
        ]
        for module, args, code in cases:
            with self.subTest(module=module.__name__):
                call = subprocess.run([sys.executable, '-B', module.__file__, *args],
                                      capture_output=True, text=True, timeout=60)
                self.assertEqual(call.returncode, code, call.stderr)
                self.assertNotIn('Traceback', call.stderr)
                if code != 2:
                    self.assertIsInstance(json.loads(call.stdout), dict)
