import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('installer', ROOT / 'scripts/install_skills.py')
INSTALLER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(INSTALLER)
NAMES = [s['name'] for s in json.loads((ROOT / 'catalog.json').read_text(encoding='utf-8'))['skills']]


class InstallTests(unittest.TestCase):
    def setUp(self):
        # Leave fixtures in the configured work directory; no recursive cleanup.
        self.work = Path(tempfile.mkdtemp(prefix='rsk-install-test-'))
        self.destination = self.work / 'installed'

    def test_clean_install_keeps_sibling_layout(self):
        result = INSTALLER.install(self.destination)
        self.assertEqual(result['installed'], NAMES)
        self.assertEqual(result['deleted_files'], 0)
        for name in NAMES:
            self.assertTrue((self.destination / name / 'SKILL.md').is_file())
        router = self.destination / 'research-starter-paper'
        self.assertTrue((router / '../rsk-paper-writing/SKILL.md').resolve().is_file())

    def test_receipt_records_version_and_detects_later_local_changes(self):
        result = INSTALLER.install(self.destination)
        receipt = json.loads(Path(result['receipt']).read_text(encoding='utf-8'))
        current = INSTALLER.check_installation(self.destination)
        self.assertEqual(current['installed_version'], receipt['package_version'])
        changed = self.destination / 'rsk-paper-writing/SKILL.md'
        changed.write_text('local customizations', encoding='utf-8')
        status = next(s for s in INSTALLER.check_installation(self.destination)['skills']
                      if s['name'] == 'rsk-paper-writing')
        self.assertEqual(status['local_changes_since_install'], ['SKILL.md'])
        self.assertEqual(changed.read_text(encoding='utf-8'), 'local customizations')

    def test_legacy_and_doctor_checks_do_not_write(self):
        diagnosis = INSTALLER.diagnose_environment(self.destination)
        self.assertFalse(self.destination.exists())
        self.assertIsNone(diagnosis['installation']['installed_version'])
        self.assertEqual(diagnosis['files_written'], 0)
        self.assertFalse(diagnosis['network_checked'])

    def test_receipt_is_backed_up_and_unsafe_receipt_rejected(self):
        result = INSTALLER.install(self.destination)
        receipt = Path(result['receipt'])
        old = receipt.read_bytes()
        update = INSTALLER.install(self.destination, update=True, backup_dir=self.work / 'backups')
        self.assertEqual((Path(update['backup']) / INSTALLER.RECEIPT).read_bytes(), old)
        linked = self.work / 'receipt-hardlink'
        try:
            os.link(receipt, linked)
        except OSError:
            self.skipTest('Creating hardlinks is not available.')
        with self.assertRaises(ValueError):
            INSTALLER.install(self.destination, update=True, backup_dir=self.work / 'new-backup')
        self.assertFalse((self.work / 'new-backup').exists())

    def test_collision_aborts_before_partial_install(self):
        target = self.destination / NAMES[-1]
        target.mkdir(parents=True)
        marker = target / 'user-file.txt'
        marker.write_text('preserve', encoding='utf-8')
        with self.assertRaises(ValueError):
            INSTALLER.install(self.destination)
        self.assertEqual(marker.read_text(encoding='utf-8'), 'preserve')
        self.assertFalse((self.destination / NAMES[0]).exists())

    def test_learning_and_specialist_guides_are_installed(self):
        INSTALLER.install(self.destination)
        paths = [
            'research-starter-paper/references/learning.md',
            'research-starter-paper/references/handoff.md',
            'research-starter-paper/assets/project-state.md',
            'rsk-experiments-figures/references/measurement-checks.md',
            'rsk-paper-writing/references/discussion-submission.md',
            'rsk-research-workflow/references/responsible-ai.md',
            'research-starter-paper/references/task-brief.md',
            'rsk-research-design/references/decision.md',
            'rsk-literature/references/synthesis.md',
            'rsk-paper-writing/references/thesis-longform.md',
            'rsk-paper-writing/references/results-discussion.md',
            'rsk-experiments-figures/references/thermal-task.md',
            'rsk-experiments-figures/scripts/check_thermal_data.py',
            'rsk-rebuttal/references/revision-trace.md',
            'rsk-research-workflow/references/rehearsal.md',
            'research-starter-paper/scripts/research_trace.py',
            'rsk-research-design/scripts/design_check.py',
            'rsk-literature/scripts/literature_check.py',
            'rsk-literature/scripts/library_audit.py',
            'rsk-experiments-figures/scripts/compare_groups.py',
            'rsk-paper-writing/scripts/office_guard.py',
            'rsk-rebuttal/scripts/check_replies.py',
            'rsk-research-workflow/scripts/check_access.py',
        ]
        for relative in paths:
            self.assertEqual((self.destination / relative).read_bytes(),
                             (ROOT / 'skills' / relative).read_bytes())

    def test_installed_thermal_helper_runs_on_public_fixture(self):
        INSTALLER.install(self.destination)
        result = subprocess.run([sys.executable,
                                 str(self.destination / 'rsk-experiments-figures/scripts/check_thermal_data.py'),
                                 str(ROOT / 'examples/worked/thermal.csv'), '--metadata',
                                 str(ROOT / 'examples/worked/thermal.json')],
                                capture_output=True, text=True, check=True)
        data = json.loads(result.stdout)
        self.assertEqual(data['files_written'], 0)
        self.assertFalse(data['derived'])
        self.assertEqual(data['comparison']['different_conditions'], ['atmosphere', 'heating_rate_C_min'])

    def test_update_requires_explicit_backup(self):
        INSTALLER.install(self.destination)
        with self.assertRaises(ValueError):
            INSTALLER.install(self.destination, update=True)

    def test_update_backs_up_changes_and_preserves_unrelated_files(self):
        INSTALLER.install(self.destination)
        skill = self.destination / 'rsk-paper-writing'
        edited = skill / 'SKILL.md'
        edited.write_text('local edits', encoding='utf-8')
        extra = skill / 'my-notes.txt'
        extra.write_text('my notes', encoding='utf-8')
        result = INSTALLER.install(self.destination, update=True, backup_dir=self.work / 'backups')
        saved = Path(result['backup']) / 'rsk-paper-writing/SKILL.md'
        self.assertEqual(saved.read_text(encoding='utf-8'), 'local edits')
        self.assertEqual(extra.read_text(encoding='utf-8'), 'my notes')
        self.assertEqual(edited.read_bytes(), (ROOT / 'skills/rsk-paper-writing/SKILL.md').read_bytes())

    def test_codex_home_selects_another_profile(self):
        home = self.work / 'another-codex-profile'
        result = subprocess.run([sys.executable, str(ROOT / 'scripts/install_skills.py')],
                                env={**os.environ, 'CODEX_HOME': str(home)},
                                capture_output=True, text=True, check=True)
        self.assertEqual(Path(json.loads(result.stdout)['destination']), (home / 'skills').resolve())
        self.assertTrue((home / 'skills/rsk-research-workflow/references/conferences.md').is_file())

    def test_source_overlap_is_rejected(self):
        with self.assertRaises(ValueError):
            INSTALLER.install(ROOT / 'skills', update=True, backup_dir=self.work / 'backups')

    def test_dry_run_does_not_create_destination_or_backup(self):
        result = INSTALLER.install(self.destination, dry_run=True)
        self.assertTrue(result['dry_run'])
        self.assertGreater(result['files_to_copy'], 0)
        self.assertFalse(self.destination.exists())
        INSTALLER.install(self.destination)
        backups = self.work / 'backups'
        INSTALLER.install(self.destination, update=True, backup_dir=backups, dry_run=True)
        self.assertFalse(backups.exists())

    @unittest.skipUnless(os.name == 'nt', 'Windows drive compatibility test.')
    def test_c_drive_backup_can_be_previewed_without_writes(self):
        backup = Path('C:/rsk-preview-only-' + self.work.name)
        self.assertFalse(backup.exists())
        result = INSTALLER.install(self.destination, update=True, backup_dir=backup, dry_run=True)
        self.assertTrue(result['dry_run'])
        self.assertFalse(self.destination.exists())
        self.assertFalse(backup.exists())

    def test_check_reports_missing_and_changed_files_without_writing(self):
        check = INSTALLER.check_installation(self.destination)
        self.assertFalse(check['current'])
        self.assertFalse(self.destination.exists())
        INSTALLER.install(self.destination)
        self.assertTrue(INSTALLER.check_installation(self.destination)['current'])
        edited = self.destination / 'rsk-paper-writing/SKILL.md'
        edited.write_text('local edits', encoding='utf-8')
        check = INSTALLER.check_installation(self.destination)
        status = next(skill for skill in check['skills'] if skill['name'] == 'rsk-paper-writing')
        self.assertEqual(status['modified'], ['SKILL.md'])
        self.assertEqual(edited.read_text(encoding='utf-8'), 'local edits')

    def test_symlink_destination_is_rejected_before_resolution(self):
        real = self.work / 'real'
        real.mkdir()
        linked = self.work / 'linked'
        try:
            linked.symlink_to(real, target_is_directory=True)
        except OSError:
            self.skipTest('Creating directory symlinks is not available.')
        with self.assertRaises(ValueError):
            INSTALLER.install(linked)
        self.assertEqual(list(real.iterdir()), [])

    def test_hardlinked_destination_is_not_overwritten(self):
        INSTALLER.install(self.destination)
        target = self.destination / 'rsk-paper-writing/SKILL.md'
        shared = self.work / 'shared.md'
        try:
            os.link(target, shared)
        except OSError:
            self.skipTest('Creating hardlinks is not available.')
        before = shared.read_bytes()
        with self.assertRaises(ValueError):
            INSTALLER.install(self.destination, update=True, backup_dir=self.work / 'backups')
        self.assertEqual(shared.read_bytes(), before)
        self.assertFalse((self.work / 'backups').exists())

    def test_linked_backup_directory_is_rejected(self):
        INSTALLER.install(self.destination)
        real = self.work / 'real-backups'
        real.mkdir()
        linked = self.work / 'linked-backups'
        try:
            linked.symlink_to(real, target_is_directory=True)
        except OSError:
            self.skipTest('Creating directory symlinks is not available.')
        with self.assertRaises(ValueError):
            INSTALLER.install(self.destination, update=True, backup_dir=linked)
        self.assertEqual(list(real.iterdir()), [])

    def test_nested_directory_collision_precedes_any_copy(self):
        folder = self.destination / NAMES[-1]
        folder.mkdir(parents=True)
        (folder / 'references').write_text('keep', encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'Unsafe destination'):
            INSTALLER.install(self.destination, update=True, backup_dir=self.work / 'backups')
        self.assertFalse((self.destination / NAMES[0]).exists())

    def test_backup_failure_does_not_replace_original(self):
        target = self.destination / NAMES[0] / 'SKILL.md'
        target.parent.mkdir(parents=True)
        target.write_text('keep', encoding='utf-8')
        with patch.object(INSTALLER.shutil, 'copy2', side_effect=lambda src, dst: dst.write_bytes(b'broken')):
            with self.assertRaisesRegex(ValueError, 'Backup verification failed'):
                INSTALLER.install(self.destination, update=True, backup_dir=self.work / 'backups')
        self.assertEqual(target.read_bytes(), b'keep')
        self.assertFalse((self.destination / INSTALLER.RECEIPT).exists())

    def test_preflight_does_not_authorize_newly_appeared_file(self):
        first = self.destination / NAMES[0] / 'SKILL.md'
        extra = self.destination / NAMES[-1] / 'SKILL.md'
        first.parent.mkdir(parents=True)
        first.write_text('previous', encoding='utf-8')
        copy = INSTALLER.shutil.copy2

        def concurrent_copy(src, dst):
            copy(src, dst)
            if src == first:
                extra.parent.mkdir(parents=True)
                extra.write_bytes(b'unplanned')

        with patch.object(INSTALLER.shutil, 'copy2', side_effect=concurrent_copy):
            with self.assertRaisesRegex(ValueError, 'Destination changed'):
                INSTALLER.install(self.destination, update=True, backup_dir=self.work / 'backups')
        self.assertEqual(extra.read_bytes(), b'unplanned')
        self.assertFalse((self.destination / INSTALLER.RECEIPT).exists())

    def test_catalog_path_must_match_skill_name(self):
        malformed = {'version': '1.0.0', 'skills': [{'name': 'rsk-paper-writing',
                      'path': 'skills/rsk-rebuttal'}]}
        with patch.object(INSTALLER.json, 'loads', return_value=malformed):
            with self.assertRaises(ValueError):
                INSTALLER.install(self.destination)
        self.assertFalse(self.destination.exists())


if __name__ == '__main__':
    unittest.main()
