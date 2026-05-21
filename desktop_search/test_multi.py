"""
Multi-document test — proves the engine works on ANY folder/files,
not just sample.txt.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from engine import SearchEngine

INDEX    = '/tmp/multi_doc_test.json'
DOCS_DIR = os.path.join(os.path.dirname(__file__), 'sample_docs')

engine = SearchEngine(index_path=INDEX)

print('=' * 65)
print('  MULTI-DOCUMENT TEST — Any folder, any .txt file')
print('=' * 65)

# ── Index ALL docs in sample_docs/ ──────────────────────────
print()
print('[1] INDEXING ALL DOCUMENTS IN sample_docs/')
print('-' * 50)
files = sorted(f for f in os.listdir(DOCS_DIR) if f.endswith('.txt'))
for fname in files:
    path = os.path.join(DOCS_DIR, fname)
    ok = engine.index_file(path)
    print(f'  {"OK" if ok else "skip":4s}  {fname}')

stats = engine.stats()
print()
print(f'  Total documents : {stats["documents"]}')
print(f'  Total terms     : {stats["terms"]}')

# ── Queries targeting SPECIFIC documents ────────────────────
print()
print('[2] TARGETED SEARCH QUERIES')
print('-' * 50)

queries = [
    ('python django flask',         'AND', 'python_programming.txt'),
    ('machine learning neural',     'AND', 'machine_learning.txt'),
    ('SQL database relational',     'AND', 'databases.txt'),
    ('information retrieval index', 'AND', 'sample.txt'),
    ('artificial intelligence',     'AND', 'machine_learning.txt'),
    ('pip packages library',        'AND', 'python_programming.txt'),
    ('NoSQL MongoDB Redis',         'OR',  'databases.txt'),
]

all_pass = True
for query, mode, expected in queries:
    results = engine.search(query, mode=mode)
    if results:
        titles = [r['title'] for r in results]
        hit    = expected in titles
        status = 'HIT  ✓' if hit else 'WRONG ✗'
        if not hit: all_pass = False
        print(f'  [{status}] "{query}" [{mode}]')
        print(f'           Expected : {expected}')
        print(f'           Got      : {titles}')
    else:
        all_pass = False
        print(f'  [MISS ✗] "{query}" [{mode}] — no results')
    print()

# ── Cross-document OR query ──────────────────────────────────
print('[3] CROSS-DOCUMENT OR QUERY')
print('-' * 50)
results = engine.search('python database retrieval', mode='OR')
print(f'  Query: "python database retrieval" [OR]')
print(f'  Matched {len(results)} document(s):')
for r in results:
    print(f'    - {r["title"]:40s}  score={r["score"]:.6f}')

# ── Query that matches NO document ──────────────────────────
print()
print('[4] QUERY WITH NO MATCH')
print('-' * 50)
results = engine.search('cooking recipe banana', mode='AND')
ok = not results
if not ok: all_pass = False
print(f'  "cooking recipe banana" [AND] -> {"MISS ✓ (correct)" if ok else "UNEXPECTED HIT ✗"}')

# ── Cleanup ──────────────────────────────────────────────────
if os.path.exists(INDEX):
    os.unlink(INDEX)

print()
print('=' * 65)
print(f'  RESULT: {"ALL TESTS PASSED ✓" if all_pass else "SOME FAILED ✗"}')
print('=' * 65)
