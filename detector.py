"""Offline SOC alert grouping using lexical similarity and complete-link constraints."""
import argparse
import json
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def group_alerts(alerts, threshold=0.65):
    if not 0 < threshold <= 1:
        raise ValueError('threshold must be in (0, 1]')
    ids = set()
    for a in alerts:
        if not all(isinstance(a.get(k), str) and a[k].strip() for k in ('id','host','message','severity')):
            raise ValueError('required nonempty string fields: id, host, message, severity')
        if a['id'] in ids:
            raise ValueError('duplicate alert ID')
        ids.add(a['id'])
    if not alerts:
        return []
    alerts = sorted(alerts, key=lambda a: a['id'])
    vectors = TfidfVectorizer(analyzer='char', ngram_range=(2,4), lowercase=True).fit_transform([a['message'] for a in alerts])
    similarity = cosine_similarity(vectors)
    groups = []
    for i, a in enumerate(alerts):
        candidates = [(min(similarity[i,j] for j in g), n) for n,g in enumerate(groups)
                      if all(a['host'] == alerts[j]['host'] and a['severity'] == alerts[j]['severity'] for j in g)]
        best = max(candidates, default=(0,-1))
        if best[0] >= threshold:
            groups[best[1]].append(i)
        else:
            groups.append([i])
    return [{'representative': alerts[g[0]]['id'], 'members': [alerts[j]['id'] for j in g],
             'host': alerts[g[0]]['host'], 'severity': alerts[g[0]]['severity'],
             'minimum_similarity': round(float(min(similarity[i,j] for i in g for j in g)), 6)} for g in groups]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('input', type=Path)
    p.add_argument('--threshold', type=float, default=.65)
    p.add_argument('--output', type=Path)
    args = p.parse_args()
    alerts = json.loads(args.input.read_text())
    groups = group_alerts(alerts, args.threshold)
    report = json.dumps({'input_count':len(alerts),'group_count':len(groups),'groups':groups}, indent=2)+'\n'
    if args.output:
        args.output.write_text(report)
    else:
        print(report, end='')

if __name__ == '__main__':
    main()
