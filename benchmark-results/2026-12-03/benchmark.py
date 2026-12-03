import csv, datetime, hashlib, html, json, pathlib, re, statistics, subprocess, sys, urllib.parse

OUT = pathlib.Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
QUERIES = ['econ', 'measure theory', 'computer science', 'calculus', 'psychology', 'data science', 'organic chemistry', 'linear algebra', 'history', 'machine learning']
rows = []
for trial in range(1, 4):
    for qi, query in enumerate(QUERIES):
        order = ['YES', 'Classdore'] if (qi + trial) % 2 else ['Classdore', 'YES']
        for endpoint in order:
            params = {'keywords': query}
            if endpoint == 'Classdore':
                params.update(dept='all', school='all', broadSearch='false', sortField='course_code', sortDirection='asc')
            base = 'https://more.app.vanderbilt.edu/more/SearchClassesExecute!search.action' if endpoint == 'YES' else 'https://classdore.vercel.app/api/courses/search'
            url = base + '?' + urllib.parse.urlencode(params)
            stem = f'{qi+1:02d}-{trial}-{endpoint.lower()}'
            body = OUT / (stem + ('.html' if endpoint == 'YES' else '.json'))
            headers = OUT / (stem + '.headers.txt')
            start = datetime.datetime.now(datetime.timezone.utc).isoformat()
            cmd = ['curl', '--silent', '--show-error', '--location', '--compressed', '--connect-timeout', '15', '--max-time', '60', '--output', str(body), '--dump-header', str(headers), '--write-out', '%{json}', url]
            p = subprocess.run(cmd, capture_output=True, text=True)
            metrics = json.loads(p.stdout)
            metrics.pop('certs', None)
            raw = body.read_bytes() if body.exists() else b''
            text = raw.decode('utf-8', errors='replace')
            count, sample, terms = None, [], []
            if endpoint == 'Classdore':
                try:
                    data = json.loads(text)
                    if isinstance(data, list):
                        count = len(data)
                        sample = [f"{c.get('course_dept')} {c.get('course_code')}: {c.get('course_title')}" for c in data[:5]]
                        terms = sorted(set(re.findall(r'tc(\d+)', ' '.join(str(c.get('id', '')) for c in data))))
                except Exception:
                    pass
            else:
                count = len(re.findall(r'id="classNumber_\d+"', text))
                sample = [html.unescape(re.sub('<[^>]+>', '', s)).strip() for s in re.findall(r'<span class="classAbbreviation">(.*?)</span>', text, re.S)[:5]]
                terms = sorted(set(re.findall(r"termCode\s*:\s*'(\d+)'", text)))
            row = dict(sequence=len(rows)+1, query=query, trial=trial, endpoint=endpoint, started_utc=start, url=url, exit_code=p.returncode, stderr=p.stderr, status=metrics.get('http_code'), total_ms=metrics['time_total']*1000, ttfb_ms=metrics['time_starttransfer']*1000, downloaded_bytes=metrics['size_download'], decoded_body_bytes=len(raw), result_rows=count, sample_results=sample, term_codes=terms, body_file=body.name, headers_file=headers.name, body_sha256=hashlib.sha256(raw).hexdigest(), curl=metrics)
            rows.append(row)
            with (OUT / 'requests.jsonl').open('a') as f:
                f.write(json.dumps(row) + '\n')
            print(json.dumps({k: row[k] for k in ['sequence','query','trial','endpoint','status','total_ms','result_rows','term_codes']}), flush=True)

fields = [k for k in rows[0] if k != 'curl']
with (OUT / 'requests.csv').open('w') as f:
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader()
    w.writerows({k: json.dumps(r[k]) if isinstance(r[k], list) else r[k] for k in fields} for r in rows)
summary = []
for q in QUERIES:
    groups = {e: [r for r in rows if r['query'] == q and r['endpoint'] == e] for e in ['YES','Classdore']}
    means = {e: statistics.mean(r['total_ms'] for r in rr) for e, rr in groups.items()}
    summary.append(dict(query=q, yes_mean_ms=means['YES'], classdore_mean_ms=means['Classdore'], speedup=means['YES']/means['Classdore'], yes_runs_ms=[r['total_ms'] for r in groups['YES']], classdore_runs_ms=[r['total_ms'] for r in groups['Classdore']], yes_rows=[r['result_rows'] for r in groups['YES']], classdore_rows=[r['result_rows'] for r in groups['Classdore']]))
ratios = [s['speedup'] for s in summary]
report = dict(started_utc=rows[0]['started_utc'], finished_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(), mean_speedup=statistics.mean(ratios), min_speedup=min(ratios), max_speedup=max(ratios), aggregate_speedup=sum(s['yes_mean_ms'] for s in summary)/sum(s['classdore_mean_ms'] for s in summary), summary=summary, curl_version=subprocess.check_output(['curl','--version'], text=True), method='10 queries x 3 trials x 2 endpoints; serial fresh curl processes, alternating order; compressed transfers; redirects followed; no cookie persistence, retries, or cache busting; two preflight econ requests excluded; full transfer including DNS/TCP/TLS; results may differ in term, pagination and matching semantics')
(OUT / 'summary.json').write_text(json.dumps(report, indent=2))
print(json.dumps(report, indent=2))
