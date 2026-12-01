"""One-shot, read-only protection check after cleanup; writes only its JSON receipt.

No directory traversal, software launch, build, installation, or large-file hashes.
Run explicitly after the last deletion batch, not while cleanup is in progress.
"""
import datetime
import hashlib
import json
import os
import stat
import sys
from pathlib import Path

R = Path(__file__).resolve().parent
P = R.parents[2]
OUTPUT = R / 'FINAL_PROTECTION_CHECK.json'


def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))


def norm(path):
    text = str(path)
    if text.startswith('\\\\?\\UNC\\'):
        text = '\\\\' + text[8:]
    elif text.startswith(('\\\\?\\', '\\??\\')):
        text = text[4:]
    return os.path.normcase(os.path.abspath(text)).rstrip('\\')


def lp(path):
    text = norm(path)
    return '\\\\?\\UNC\\' + text[2:] if text.startswith('\\\\') else '\\\\?\\' + text


def main():
    checks, failures = [], []

    def fail(category, path, reason, **detail):
        row = dict(category=category, path=str(path), reason=reason, **detail)
        failures.append(row)
        return row

    def metadata(category, path):
        try:
            entry = os.lstat(lp(path))
            # Stat also follows any ancestor/entry link to reject a broken target.
            resolved = os.stat(lp(path))
            row = dict(category=category, path=str(path), pass_=True,
                       exists=True, size=resolved.st_size, file_id=resolved.st_ino,
                       mtime_ns=resolved.st_mtime_ns,
                       reparse=bool(getattr(entry, 'st_file_attributes', 0) & 0x400),
                       directory=stat.S_ISDIR(resolved.st_mode))
            checks.append(row)
            return row
        except OSError as exc:
            fail(category, path, 'MISSING_OR_UNREADABLE', error=str(exc))
            return None

    def expect(row, key, value, reason):
        if row is not None and row.get(key) != value:
            row['pass_'] = False
            fail(row['category'], row['path'], reason, field=key,
                 expected=value, actual=row.get(key))

    try:
        dep = load(R / 'PROTECTED_DEPENDENCIES.json')
        p1 = load(R / 'PRIORITY1_PLAN.json')
        p23 = load(R / 'PRIORITY23_PLAN.json')
        facts = load(P / 'deliveries/WGATT-STORAGE-AUDIT-20261201/dependency_facts.json')

        for item in dep['protectedRootsAndFiles']:
            metadata('protected_root_or_file', item['path'])
        for item in dep['allDependencyTargets']:
            metadata('dependency_target', item['path'])

        for item in dep['allRelevantDependencyLinks']:
            path = item['path']
            row = metadata('dependency_link', path)
            if row is None:
                continue
            expect(row, 'reparse', True, 'LINK_REPLACED_WITH_NON_REPARSE_ENTRY')
            if not row['reparse']:
                continue
            try:
                current = os.readlink(lp(path))
                if not os.path.isabs(current):
                    current = os.path.join(os.path.dirname(path), current)
                current = norm(current)
                expected = norm(item['target'])
                row.update(current_target=current, expected_target=expected)
                if current != expected:
                    row['pass_'] = False
                    fail('dependency_link', path, 'LINK_TARGET_DRIFT',
                         expected_target=expected, actual_target=current)
                # A successful readlink alone is insufficient: verify target metadata.
                os.stat(lp(current))
            except (OSError, KeyError) as exc:
                row['pass_'] = False
                fail('dependency_link', path, 'LINK_TARGET_UNREADABLE', error=str(exc))

        archives = p1['final_archives']
        if len(archives) != 6:
            fail('input_contract', R / 'PRIORITY1_PLAN.json',
                 'EXPECTED_SIX_FINAL_ARCHIVES', actual=len(archives))
        for item in archives:
            row = metadata('six_final_zip_metadata', item['path'])
            expect(row, 'directory', False, 'FINAL_ZIP_IS_DIRECTORY')
            expect(row, 'size', item['current_bytes'], 'FINAL_ZIP_SIZE_DRIFT')
            expect(row, 'file_id', item['file_id'], 'FINAL_ZIP_FILE_ID_DRIFT')
            expect(row, 'mtime_ns', item['mtime_ns'], 'FINAL_ZIP_MTIME_DRIFT')

        souvenir = [x for x in p23['preserve']
                    if Path(x['path']).name == 'FIRST-USABLE-RC3.1_RELEASE_R2_FINAL_20260819-1326.zip']
        if len(souvenir) != 1:
            fail('input_contract', R / 'PRIORITY23_PLAN.json',
                 'EXPECTED_ONE_SOUVENIR_ZIP', actual=len(souvenir))
        for item in souvenir:
            row = metadata('souvenir_zip_metadata', item['path'])
            expect(row, 'directory', False, 'SOUVENIR_IS_DIRECTORY')
            expect(row, 'size', 177353892, 'SOUVENIR_SIZE_DRIFT')

        for item in facts['patches']:
            for root, expected_key in [('_work/LOCAL_SOURCE_CANDIDATE_20261019', 'baseCurrent'),
                                       ('_work/INSTALL_VERIFIED_PATCHES_20261019', 'overrideCurrent')]:
                path = P / root / item['path']
                row = metadata('four_small_source_sha256', path)
                if row is None:
                    continue
                if row['directory'] or row['size'] > 2 * 1024 * 1024:
                    row['pass_'] = False
                    fail('four_small_source_sha256', path, 'REFUSED_NON_SMALL_SOURCE_HASH',
                         size=row['size'], directory=row['directory'])
                    continue
                try:
                    with open(lp(path), 'rb') as handle:
                        digest = hashlib.sha256(handle.read()).hexdigest().upper()
                    row['sha256'] = digest
                    row['expected_sha256'] = item[expected_key].upper()
                    if digest != row['expected_sha256']:
                        row['pass_'] = False
                        fail('four_small_source_sha256', path, 'SOURCE_SHA256_DRIFT',
                             expected=row['expected_sha256'], actual=digest)
                except OSError as exc:
                    row['pass_'] = False
                    fail('four_small_source_sha256', path, 'SOURCE_HASH_READ_FAILED', error=str(exc))

        original = P / 'upstream-downloads/mygo3.2.1/community-integrated-package/original/WebGAL_Terre_MyGO_v3.2.1.zip'
        row = metadata('original_mygo321_zip_metadata_only', original)
        expect(row, 'directory', False, 'ORIGINAL_HOST_ZIP_IS_DIRECTORY')
    except Exception as exc:
        fail('input_or_checker_error', R, 'CHECK_INCOMPLETE', error=repr(exc))

    receipt = dict(schema='wgatt-final-protection-check-v1',
                   at=datetime.datetime.now().astimezone().isoformat(),
                   status='PASS' if not failures else 'FAIL',
                   read_only_subjects=True, directory_traversal=False,
                   software_launch=False, large_file_hashes=False,
                   small_hash_scope='Exactly two candidate base MJS plus two override MJS',
                   check_count=len(checks), failure_count=len(failures),
                   failures=failures, checks=checks)
    OUTPUT.write_text(json.dumps(receipt, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(dict(status=receipt['status'], checks=len(checks),
                         failure_count=len(failures), output=str(OUTPUT)), ensure_ascii=False))
    for failure in failures:
        print(json.dumps(failure, ensure_ascii=False))
    return 0 if not failures else 1


if __name__ == '__main__':
    sys.exit(main())
