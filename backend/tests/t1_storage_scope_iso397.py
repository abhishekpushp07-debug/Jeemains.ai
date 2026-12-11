# T1 iter 397: JRN-309 storage delete scope — refusal-only checks (no storage call is made on any refused path)
import os, sys, uuid
sys.path.insert(0, '/app/backend')
from dotenv import load_dotenv
load_dotenv('/app/backend/.env')
import tejas_storage as ts

ok = fail = 0
def check(name, cond):
    global ok, fail
    print(('PASS ' if cond else 'FAIL ') + name)
    ok += cond; fail += (not cond)

def refused(fn, *a):
    try:
        fn(*a); return False
    except ValueError:
        return True

i = str(uuid.uuid4())
check('own_folder books ok', ts.own_folder('books', i) == f'jeelive/books/{i}/')
check('own_folder written ok', ts.own_folder('written', i) == f'jeelive/written/{i}/')
check('own_folder other kind refused', refused(ts.own_folder, 'imports', i))
check('own_folder bad id refused', refused(ts.own_folder, 'books', '../x'))
check('own_folder empty id refused', refused(ts.own_folder, 'books', ''))
check('delete_folder root refused', refused(ts.delete_folder, 'jeelive/'))
check('delete_folder books root refused', refused(ts.delete_folder, 'jeelive/books/'))
check('delete_folder traversal folder refused', refused(ts.delete_folder, f'jeelive/books/{i}/../'))
check('delete_folder empty refused', refused(ts.delete_folder, ''))
check('delete_folder None refused', refused(ts.delete_folder, None))
other = str(uuid.uuid4())
check('path in another item refused', refused(ts.delete_folder, f'jeelive/books/{i}/', [f'jeelive/books/{other}/a.png']))
check('path with .. refused', refused(ts.delete_folder, f'jeelive/books/{i}/', [f'jeelive/books/{i}/../{other}/a.png']))
check('path with // refused', refused(ts.delete_folder, f'jeelive/books/{i}/', [f'jeelive/books/{i}//a.png']))
check('path outside root refused', refused(ts.delete_folder, f'jeelive/books/{i}/', ['jeelive/other.png']))
check('Supabase path in another item refused', refused(ts.delete_folder, f'jeelive/books/{i}/', [f'sb://jeelive/books/{other}/a.png']))
check('Supabase path with .. refused', refused(ts.delete_folder, f'jeelive/books/{i}/', [f'sb://jeelive/books/{i}/../x.png']))
check('Supabase path inside the folder accepted', not refused(ts.delete_folder, f'jeelive/books/{i}/', [f'sb://jeelive/books/{i}/a.png']))
print(f'RESULT {ok} pass {fail} fail')
