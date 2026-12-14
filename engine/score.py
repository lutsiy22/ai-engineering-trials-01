"""Испытание всех проектов раунда: 3 прогона (PHASE 0/1/2) на башню, медиана.
python score.py 1  → results/round1.json (+ sim/round1/<slug>_p<k>/result.json)"""
import json, os, subprocess, sys, statistics
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
BLENDER = os.environ.get('BLENDER', r'C:\Tools\blender-5.3.0-windows-x64\blender.exe')
MODELS = {m['slug']: m for m in json.load(open(os.path.join(HERE, 'models.json'), encoding='utf-8'))}


def sim(design, out, phase):
    if not os.path.exists(os.path.join(out, 'result.json')):
        env = dict(os.environ, TOWER=design, PHASE=str(phase))
        subprocess.run([BLENDER, '-b', '--factory-startup', '-P', os.path.join(HERE, 'shake_table.py'), '--', out],
                       env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    r = json.load(open(os.path.join(out, 'result.json'), encoding='utf-8'))
    return list(r['towers'].values())[0]


def orig_index(spec, xyz):
    """Движок нумерует узлы в своём порядке; модели сообщаем номер из её собственного списка."""
    return min(range(len(spec['nodes'])), key=lambda i: sum((a - b) ** 2 for a, b in zip(spec['nodes'][i], xyz)))


def main(rnd):
    dd = os.path.join(HERE, 'designs', f'round{rnd}')
    jobs = []
    for f in sorted(os.listdir(dd)):
        slug = f[:-5]
        for p in range(3):
            jobs.append((slug, p, os.path.join(dd, f), os.path.join(HERE, 'sim', f'round{rnd}', f'{slug}_p{p}')))
    with ThreadPoolExecutor(int(os.environ.get('JOBS', 4))) as ex:
        runs = list(ex.map(lambda j: (j[0], j[1], sim(j[2], j[3], j[1])), jobs))
    res = dict(round=rnd, models={})
    for slug in sorted({r[0] for r in runs}):
        rs = sorted([r for r in runs if r[0] == slug], key=lambda r: (r[2]['survived_levels'], r[1]))
        med = rs[1]                                   # медианный прогон (средний из трёх по результату)
        spec = json.load(open(os.path.join(dd, slug + '.json'), encoding='utf-8'))
        L = med[2]
        res['models'][slug] = dict(
            label=MODELS[slug]['label'], name=spec['name'], score=L['survived_levels'],
            runs=[r[2]['survived_levels'] for r in sorted(rs, key=lambda r: r[1])], median_phase=med[1],
            fail_level=L['fail_level'], fail_t=L['fail_t'], length_m=L['length_m'], members=L['members'],
            first_breaks=[dict(b, node=orig_index(spec, b['xyz'])) for b in L['first_breaks']],
            sway=', '.join(f'L{k} {v}' for k, v in L['max_sway_mm_by_level'].items()))
    res['ranking'] = sorted(res['models'], key=lambda s: (-res['models'][s]['score'], res['models'][s]['length_m']))
    os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
    json.dump(res, open(os.path.join(HERE, 'results', f'round{rnd}.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    for s in res['ranking']:
        m = res['models'][s]; print(f"{m['label']:18s} {m['score']:2d}/15  прогоны {m['runs']}  {m['length_m']} м")


if __name__ == '__main__':
    main(int(sys.argv[1]))
