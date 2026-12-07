"""Regress missing scope, overwritten masters, stale review hashes and unsafe ZIP roots."""
import json
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from PIL import Image
from project import initialize, validate, digest
from unpack import unpack


class ProjectRegression(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='coopanion-project-test-')
        self.root = Path(self.temp.name)
        master = self.root / 'input.png'
        Image.new('RGBA', (40, 60), (255, 200, 180, 255)).save(master)
        self.project = self.root / 'project'
        initialize(self.project, master, 'test-pet')

    def tearDown(self):
        self.temp.cleanup()

    def test_new_project_cannot_be_released_before_master_and_work(self):
        with self.assertRaisesRegex(ValueError, 'user-confirmed master'):
            validate(self.project, True)
        file = self.project / 'project.json'
        state = json.loads(file.read_text('utf-8'))
        state['master'].update(confirmed=True, confirmation='test fixture', facing='right')
        file.write_text(json.dumps(state), 'utf-8')
        with self.assertRaisesRegex(ValueError, 'Feature still incomplete: idle'):
            validate(self.project, True)

    def test_master_replacement_is_detected(self):
        Image.new('RGBA', (40, 60), (0, 0, 0, 255)).save(self.project / 'source/master.png')
        with self.assertRaisesRegex(ValueError, 'Master changed'):
            validate(self.project)

    def test_inventory_cannot_silently_drop_head_actions(self):
        file = self.project / 'project.json'
        state = json.loads(file.read_text('utf-8'))
        state['features'] = [f for f in state['features'] if f['id'] != 'nod']
        file.write_text(json.dumps(state), 'utf-8')
        with self.assertRaisesRegex(ValueError, 'inventory incomplete'):
            validate(self.project)

    def test_runtime_edit_invalidates_prior_review_fingerprints(self):
        file = self.project / 'project.json'
        state = json.loads(file.read_text('utf-8'))
        state['master'].update(confirmed=True, confirmation='test fixture', facing='right')
        (self.project / 'review/result.md').write_text('Fixture evidence; not real character acceptance.', 'utf-8')
        (self.project / 'prompts/whole.md').write_text('Fixture prompt', 'utf-8')
        state['art_jobs'] = [{'id': 'base', 'prompt': 'prompts/whole.md',
                              'references': ['source/master.png'], 'adopted': ['source/master.png']}]
        state['layers'] = [dict(id='base', source='source/master.png', owner='body', box=[0, 0, 40, 60],
                                pivot=[20, 30], parent=None, depth=0, occluded_by=[], reveals=[])]
        for feature in state['features']:
            feature.update(status='verified', trigger='fixture', handler='fixture', exit='fixture',
                           evidence=['review/result.md'])
        state.update(build_commands=[['fixture']], preview_command=['fixture'],
                     sandbox_command=['fixture', '{pack}'], install_files=['figure.json'])
        manifest = self.project / 'runtime/figure.json'
        manifest.write_text('{}', 'utf-8')
        state['validation'] = {k: ['review/result.md'] for k in ['visual', 'sandbox', 'native']}
        state['validation']['reviewed_sha256'] = {'figure.json': digest(manifest)}
        file.write_text(json.dumps(state), 'utf-8')
        validate(self.project, True)
        native = next(f for f in state['features'] if f['id'] == 'native-import')
        native.update(status='pending-native', reason='Fixture has no native desktop')
        file.write_text(json.dumps(state), 'utf-8')
        validate(self.project, True)
        ordinary = state['features'][0]
        ordinary.update(status='pending-native', reason='Not permitted for ordinary work')
        file.write_text(json.dumps(state), 'utf-8')
        with self.assertRaisesRegex(ValueError, 'Feature still incomplete: idle'):
            validate(self.project, True)
        ordinary.update(status='verified')
        file.write_text(json.dumps(state), 'utf-8')
        manifest.write_text('{"changed":true}', 'utf-8')
        with self.assertRaisesRegex(ValueError, 'differs from reviewed fingerprints'):
            validate(self.project, True)

    def test_install_zip_rejects_engineering_wrapper_and_escaping_entry(self):
        for name in ['wrapper/figure.json', '../figure.json']:
            archive = self.root / 'bad.zip'
            with ZipFile(archive, 'w') as out:
                out.writestr(name, '{}')
            dest = self.root / 'unpacked'
            dest.mkdir(exist_ok=True)
            with self.assertRaises(ValueError):
                unpack(archive, dest)


if __name__ == '__main__':
    unittest.main()
