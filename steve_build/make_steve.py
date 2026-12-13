# Build TCS/Steve project archives (.steve) offline, mirroring src/steve_desktop/cad_archive.py (create_archive)
# and the imported-STEP part code from cad_imports.py. Repo clone used read-only.
import hashlib, io, json, sys, zipfile
sha = lambda d: hashlib.sha256(d).hexdigest()
def build(step_path, name, out):
    data = open(step_path, 'rb').read(); h = sha(data)
    code = f'from steve import Model\n\nmodel = Model()\nmodel.import_step("imported", "{h}")\nresult = model.result()\n'
    asset_path = f'assets/imports/{h}.step'
    row = {'name': name, 'kind': 'part', 'document_id': 'archive-root', 'revision': 1, 'links': {}, 'studio_origin': None,
           'code': {'path': 'model.py', 'sha256': sha(code.encode())}, 'files': {}}
    manifest = {'format': 'steve.project', 'version': 2, 'documents': [row],
                'assets': [{'path': asset_path, 'sha256': h, 'kind': 'step', 'id': h, 'name': step_path.split('/')[-1]}]}
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('model.py', code.encode())
        z.writestr(asset_path, data)
        z.writestr('steve-project.json', json.dumps(manifest, ensure_ascii=False, indent=2).encode())
    open(out, 'wb').write(buf.getvalue()); print(out, len(buf.getvalue()), h)
build('/workspace/battlebot/out_files/beetle_drum_assembly.step', 'beetle_drum_assembly', 'beetle_drum_assembly.steve')
build('/workspace/battlebot/out_files/chassis_uhmw.step', 'beetle_chassis_uhmw', 'beetle_chassis_uhmw.steve')
build('/workspace/battlebot/out_files/guard_ti64_0p040in.step', 'beetle_guard_ti64_0p040in', 'beetle_guard_ti64_0p040in.steve')
