import subprocess, os
def test_jrn647_test_upload_lands_in_supabase_test_bucket():
    out = subprocess.run(['python', 'e1_tests/p114_sb_roundtrip_helper.py'], cwd='/app/backend', capture_output=True, text=True, timeout=120, env=os.environ).stdout
    for want in ('bucket_is_neetlive-test: True', 'starts_sb_bucket: True', 'readback_identical: True', 'list: 200', 'delete: 200', 'after_delete_list: []'):
        assert want in out, out
