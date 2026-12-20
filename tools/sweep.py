"""Discovery sweep: find MBA business roles that are NOT yet on the board. Read-only."""
import json, re, sys, time, urllib.request, urllib.error

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
UA = {'Accept': 'application/json', 'User-Agent': 'Mozilla/5.0'}
TIMEOUT = 30

WANT = re.compile(r'(?i)\b(mba|summer 2027|intern)\b')
BIZ = re.compile(r'(?i)(strateg|business|operations|product manage|product manager|corporate|'
                 r'commercial|bizops|biz ops|development|insights|planning|marketing|finance|'
                 r'supply chain|growth|partnership)')
NOT = re.compile(r'(?i)(software|engineer|scientist|phd|research scien|data scien|machine learn|'
                 r'hardware|silicon|asic|firmware|security engineer|designer|artist|animat|'
                 r'audio|qa |test engineer|technician|mechanical|electrical)')


def get(url, data=None, hdrs=None):
    h = dict(UA)
    if hdrs:
        h.update(hdrs)
    r = urllib.request.Request(url, data=data, headers=h, method='POST' if data else 'GET')
    return urllib.request.urlopen(r, timeout=TIMEOUT).read().decode('utf-8', 'replace')


def keep(title):
    return bool(WANT.search(title)) and bool(BIZ.search(title)) and not NOT.search(title)


HITS = []


def record(co, rid, title, loc, url):
    if keep(title):
        HITS.append((co, str(rid), title.strip()[:70], str(loc)[:34], url))


def greenhouse(co, slug):
    d = json.loads(get('https://boards-api.greenhouse.io/v1/boards/%s/jobs' % slug))
    for j in d.get('jobs', []):
        record(co, j.get('id'), j.get('title', ''), (j.get('location') or {}).get('name', ''),
               j.get('absolute_url', ''))
    return len(d.get('jobs', []))


def lever(co, slug):
    d = json.loads(get('https://api.lever.co/v0/postings/%s?mode=json&limit=400' % slug))
    for p in d:
        record(co, p.get('id', '')[:8], p.get('text', ''),
               (p.get('categories') or {}).get('location', ''), p.get('hostedUrl', ''))
    return len(d)


def ashby(co, slug):
    d = json.loads(get('https://api.ashbyhq.com/posting-api/job-board/%s' % slug))
    for j in d.get('jobs', []):
        record(co, j.get('id', '')[:8], j.get('title', ''), j.get('location', ''),
               j.get('jobUrl', ''))
    return len(d.get('jobs', []))


def smart(co, slug):
    n = 0
    for off in (0, 100, 200):
        d = json.loads(get('https://api.smartrecruiters.com/v1/companies/%s/postings'
                           '?limit=100&offset=%d' % (slug, off)))
        c = d.get('content', [])
        n += len(c)
        for j in c:
            record(co, j.get('refNumber', ''), j.get('name', ''),
                   (j.get('location') or {}).get('city', ''),
                   'https://jobs.smartrecruiters.com/%s/%s' % (slug, j.get('id', '')))
        if len(c) < 100:
            break
        time.sleep(2)
    return n


def workday(co, host, org, site, terms=('MBA', 'intern 2027')):
    n = 0
    for t in terms:
        body = json.dumps({'appliedFacets': {}, 'limit': 20, 'offset': 0, 'searchText': t}).encode()
        for attempt in range(3):
            try:
                d = json.loads(get('https://%s/wday/cxs/%s/%s/jobs' % (host, org, site), body,
                                   {'Content-Type': 'application/json'}))
                n = max(n, d.get('total') or 0)
                for j in d.get('jobPostings', []):
                    record(co, (j.get('bulletFields') or [''])[0], j.get('title', ''),
                           j.get('locationsText', ''),
                           'https://%s/%s%s' % (host, site, j.get('externalPath', '')))
                break
            except urllib.error.HTTPError as e:
                if e.code == 429 and attempt < 2:
                    time.sleep(40)
                else:
                    raise
        time.sleep(8)
    return n


def amazon(co, queries=('MBA intern 2027', 'MBA summer 2027')):
    n = 0
    for q in queries:
        d = json.loads(get('https://www.amazon.jobs/en/search.json?base_query=%s&result_limit=50'
                           % urllib.parse.quote(q)))
        n += d.get('hits') or 0
        for j in d.get('jobs', []):
            record(co, j.get('id_icims'), j.get('title', ''), j.get('normalized_location', ''),
                   'https://www.amazon.jobs' + (j.get('job_path') or ''))
        time.sleep(2)
    return n



def snapapi(co, _unused=None):
    """Snap runs its own board. careers.snap.com/api/jobs returns every posting as
       JSON in one call - found 20 Dec 2026 after the Greenhouse and Ashby slugs
       all 404'd and the careers page turned out to render entirely client-side."""
    d = json.loads(get('https://careers.snap.com/api/jobs'))
    body = d.get('body') or []
    for j in body:
        s = j.get('_source') or j
        record(co, s.get('id', ''), str(s.get('title', '')),
               str(s.get('primary_location', '') or ''), s.get('absolute_url', ''))
    return len(body)


import urllib.parse  # noqa: E402

TARGETS = [
    ('Riot Games', greenhouse, ('riotgames',)),
    ('Epic Games', greenhouse, ('epicgames',)),
    ('PlayStation', greenhouse, ('sonyinteractiveentertainmentglobal',)),
    ('Stripe', greenhouse, ('stripe',)),
    ('Block (Square)', greenhouse, ('block',)),
    ('Pinterest', greenhouse, ('pinterest',)),
    ('GoFundMe', greenhouse, ('gofundme',)),
    ('Databricks', greenhouse, ('databricks',)),
    ('Dropbox', greenhouse, ('dropbox',)),
    ('Instacart', greenhouse, ('instacart',)),
    ('DoorDash', greenhouse, ('doordashusa',)),
    ('Snap', snapapi, ()),
    ('HubSpot', greenhouse, ('hubspotjobs',)),
    ('Anthropic', greenhouse, ('anthropic',)),
    ('Scale AI', greenhouse, ('scaleai',)),
    ('Figure AI', greenhouse, ('figureai',)),
    ('OpenAI', ashby, ('openai',)),
    ('Palantir', lever, ('palantir',)),
    ('Amazon', amazon, ()),
    ('NBCUniversal', smart, ('NBCUniversal3',)),
    ('Booking.com', smart, ('BookingCom',)),
    ('Expedia', workday, ('expedia.wd108.myworkdayjobs.com', 'expedia', 'search')),
    ('Chanel', workday, ('cc.wd3.myworkdayjobs.com', 'cc', 'ChanelCareers')),
    ('Tapestry', workday, ('tapestry.wd108.myworkdayjobs.com', 'tapestry', 'Tapestry_Careers')),
    ('Nordstrom', workday, ('nordstrom.wd501.myworkdayjobs.com', 'nordstrom', 'nordstrom_careers')),
    ('Adobe', workday, ('adobe.wd5.myworkdayjobs.com', 'adobe', 'external_experienced')),
    ('Salesforce', workday, ('salesforce.wd12.myworkdayjobs.com', 'salesforce',
                             'External_Career_Site')),
    ('Workday', workday, ('workday.wd5.myworkdayjobs.com', 'workday', 'Workday')),
]

for name, fn, args in TARGETS:
    t0 = time.time()
    try:
        n = fn(name, *args)
        print('%-16s ok   scanned=%-5s hits_so_far=%d  (%.0fs)' % (name, n, len(HITS),
                                                                   time.time() - t0))
    except urllib.error.HTTPError as e:
        print('%-16s HTTP %s' % (name, e.code))
    except Exception as e:
        print('%-16s ERR %s' % (name, str(e)[:48]))
    time.sleep(3)

print('\n==== CANDIDATE HITS:', len(HITS))
with open('sweep_hits.tsv', 'w', encoding='utf-8') as f:
    for h in HITS:
        f.write('\t'.join(h) + '\n')
for h in HITS:
    print('  %-15s %-12s %-62s %s' % (h[0], h[1][:12], h[2][:62], h[3][:22]))
