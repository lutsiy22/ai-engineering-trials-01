"""Check the SHA-256 fingerprints from the video description against this repository.

    python verify_fingerprints.py

Needs git and Python 3. Each fingerprint is checked at the git tag where it was recorded,
and the final engine is also checked at the current checkout (HEAD).
"""
import hashlib, subprocess

CHECKS = {
    # Locked 2026-12-12 06:44 -0500, before any model saw the task
    'lock-1': {
        'shake_table.py':   '2c2eacad099e98157d3f1325589440316cd51f65519cacb300d7df9224107bd0',
        'validate.py':      '8c3503da39e6714cfa6bc12f966c234a809a1c5148c9503f97951a6812cefe45',
        'prompt_round1.md': 'c79c7c438b44f738eaf32b67a55ccd6635323b851dc7d0d4271025d0914a25f7',
        'prompt_round2.md': '4e53bc4eb622c37b0b71baa1f4e298f1c2db01bf55c7fd5fc61d2124da18bcd3',
        'models.json':      '4541b285a4347800c4eafcdcca8289e2145c5885ee04d223d5388d7269e2f89c',
        'run_round.py':     '1bd6d357661426b74e62613f8db54ca2e8da8c4aef7d3389cde3ca0b1bf5fde1',
        'score.py':         '4e042649d733cf80b9c25422f138aa32c56dd31ec30530ce4b2fe2bd0deb7a4b',
    },
    # Added after the HTTP 429 outage, 08:13 -0500
    'resume-429': {
        'resume_round.py':  '39cd3f8fc560d406dd1054dec77947ac0780c9f387107cc4909ddbeacc88abf6',
    },
    # After the 30-level extension, 11:21 -0500 (resume_round.py changed at 09:46)
    'lock-2-table30': {
        'shake_table.py':   'e3abfc5fe9ac0fd2ec817a99a1aaaf7ad2ae24e7690bbc9ffe5dee29cece7f20',
        'run_round.py':     'fa42ed59293b162225fee23c73364aa805045fc570cd6f71489387f434545ae8',
        'score.py':         '0de2a540b7f50f0ddf765f92332b8a85a49bf508bd0961267f50a8042354c1eb',
        'prompt_round2.md': 'b656e571687dd5bb75a5e559b1ee64b7835531a7ebf429d6b0f651ac35b4eadc',
        'resume_round.py':  '584f4666aa1a039a236c7d101d9713a9c6dc5a10229f9d30e94c1a3eb86d5bb7',
        'validate.py':      '8c3503da39e6714cfa6bc12f966c234a809a1c5148c9503f97951a6812cefe45',
        'prompt_round1.md': 'c79c7c438b44f738eaf32b67a55ccd6635323b851dc7d0d4271025d0914a25f7',
        'models.json':      '4541b285a4347800c4eafcdcca8289e2145c5885ee04d223d5388d7269e2f89c',
    },
}
CHECKS['HEAD'] = CHECKS['lock-2-table30']   # nothing in the engine changed after the extension

ok = True
for ref, files in CHECKS.items():
    for name, want in files.items():
        data = subprocess.run(['git', 'show', f'{ref}:engine/{name}'], capture_output=True, check=True).stdout
        got = hashlib.sha256(data).hexdigest()
        good = got == want
        ok &= good
        print(f"{'OK  ' if good else 'FAIL'} {ref:15} {name:17} {got}")
print('\nAll fingerprints match.' if ok else '\nSome fingerprints do NOT match.')
raise SystemExit(0 if ok else 1)
