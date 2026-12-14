"""Продолжение раунда после сбоя связи (HTTP 429/5xx), без изменения зафиксированного run_round.py.

1. Оборачивает run_round.call повтором при 429/5xx (ждёт 30, 60, 120, 240, 480 с). Неудачный запрос
   не тарифицируется и в ledger не пишется, так что условия для модели не меняются.
2. Если у модели есть errors_1.txt, но нет ответа 2 (сбой случился перед попыткой исправления),
   выполняет попытку 2 ровно так, как её собрал бы run_round.run: та же история и то же сообщение об ошибках.
3. Затем вызывает run_round.run для оставшихся моделей; уже готовые модели он пропускает сам.

python resume_round.py N
"""
import json, os, sys, time, urllib.error
import run_round as rr
from validate import extract_json, validate, stats

_call = rr.call


def call_retry(m, messages, tag):
    for wait in (30, 60, 120, 240, 480, None):
        try:
            return _call(m, messages, tag)
        except urllib.error.HTTPError as e:
            if e.code != 429 and e.code < 500 or wait is None: raise
            print(f'  {m["label"]}: HTTP {e.code}, повтор через {wait} с', flush=True); time.sleep(wait)
        except (json.JSONDecodeError, ConnectionError, TimeoutError, urllib.error.URLError) as e:
            # оборванный ответ: OpenRouter такой запрос не тарифицирует (проверено по /api/v1/key)
            if wait is None: raise
            print(f'  {m["label"]}: оборванный ответ ({type(e).__name__}), повтор через {wait} с', flush=True); time.sleep(wait)


rr.call = call_retry


def finish_attempt2(rnd, m):
    out = os.path.join(rr.HERE, 'runs', f'round{rnd}', m['slug']); des = os.path.join(rr.HERE, 'designs', f'round{rnd}')
    if not os.path.exists(os.path.join(out, 'errors_1.txt')) or os.path.exists(os.path.join(out, 'response_2.json')): return
    if os.path.exists(os.path.join(des, m['slug'] + '.json')) or os.path.exists(os.path.join(out, 'DISQUALIFIED')): return
    messages = json.load(open(os.path.join(out, 'request.json'), encoding='utf-8'))
    text = open(os.path.join(out, 'answer_1.md'), encoding='utf-8').read()
    errors = open(os.path.join(out, 'errors_1.txt'), encoding='utf-8').read().split('\n')
    ptok = len(messages[0]['content']) // 3
    if rr.spent() + rr.worst_cost(m, ptok * 2) > rr.CAP:
        print(f'СТОП перед исправлением {m["label"]}: лимит ${rr.CAP}'); sys.exit()
    messages += [dict(role='assistant', content=text), dict(role='user', content=
        'Your design breaks these rules:\n- ' + '\n- '.join(errors) +
        '\n\nThis is your one chance to fix it. End your answer with the corrected JSON object in a ```json code block.')]
    resp = rr.call(m, messages, f'round{rnd}/{m["slug"]}/2')
    json.dump(resp, open(os.path.join(out, 'response_2.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    text = resp['choices'][0]['message'].get('content') or ''
    open(os.path.join(out, 'answer_2.md'), 'w', encoding='utf-8').write(text)
    try:
        spec = extract_json(text); errors = validate(spec)
    except Exception as e:
        spec, errors = None, [f'Could not read a JSON object from your answer ({e}).']
    if not errors:
        os.makedirs(des, exist_ok=True)
        json.dump(spec, open(os.path.join(des, m['slug'] + '.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
        print(f"{m['label']}: OK с попытки 2, {stats(spec)}, потрачено всего ${rr.spent():.2f}")
    else:
        open(os.path.join(out, 'errors_2.txt'), 'w', encoding='utf-8').write('\n'.join(errors))
        open(os.path.join(out, 'DISQUALIFIED'), 'w', encoding='utf-8').write('\n'.join(errors))
        print(f"{m['label']}: ДИСКВАЛИФИКАЦИЯ — {errors[0]}")


if __name__ == '__main__':
    rnd = int(sys.argv[1])
    for m in rr.MODELS: finish_attempt2(rnd, m)
    rr.run(rnd)
