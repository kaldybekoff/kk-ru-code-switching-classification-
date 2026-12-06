"""Freeze and evaluate the author-confirmed manual corpus.

Run with PYTHONHASHSEED=2026. Per-representation checkpoints permit resuming.
"""
import csv
import os
import hashlib
import json
from collections import Counter
from pathlib import Path

import numpy as np
from src.eval.folds import load_labeled
from src.models.run_cv import CLASSIFIERS, run_grid, validate_inputs
from src.features.representations import REPRESENTATIONS
from src.preprocess.density import Density

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / 'data/labeled'
OUT = DATA / 'reviewed_v3'


def write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix('.csv.tmp')
    with temporary.open('w', encoding='utf-8-sig', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    temporary.replace(path)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def prepare():
    source = DATA / 'reviewed_11000/combined_with_manual.csv'
    if (OUT / 'experiment.json').exists():
        meta = json.loads((OUT / 'experiment.json').read_text())
        assert meta['source_sha256'] == sha(source), 'Reviewed source changed'
        for name, digest in meta['files_sha256'].items():
            assert sha(OUT / name) == digest, name
        return
    annotations = load_labeled(source)
    assert len(annotations) == len({r['comment_id'] for r in annotations}) == 11000
    original = load_labeled(DATA / 'human_v2/corpus.csv')
    old = {r['comment_id']: r for r in original}
    split = json.loads((DATA / 'human_v2/folds.json').read_text())
    video_fold = {old[cid]['video_id']: k for k, ids in enumerate(split['folds']) for cid in ids}
    test_ids = set(split['test'])
    test_videos = {old[cid]['video_id'] for cid in test_ids}
    folds = [[] for _ in range(5)]
    counts = []
    density = Density.load()
    for row in annotations:
        cid = row['comment_id']
        assert row['label_source'] == 'human' and row['sentiment'] in ('pos','neg','neu','skip')
        if cid in old:
            assert (row['text'],row['sentiment']) == (old[cid]['text'],old[cid]['sentiment'])
        excluded = row['sentiment'] == 'skip' or bool(row['exclusion_reason'])
        row['evaluation_role'] = 'excluded' if excluded else ('human_holdout' if cid in test_ids else 'human_training')
        row['include_in_current_experiment'] = str(not excluded)
        row['density'] = row['density'] or 'unknown'
        if not excluded and cid not in test_ids:
            assert row['video_id'] not in test_videos and row['video_id'] in video_fold
            folds[video_fold[row['video_id']]].append(cid)
        measured = density.measure(row['text'])
        counts.append(dict(comment_id=cid, kk_tokens=measured['kk'], ru_tokens=measured['ru']))
    corpus = [r for r in annotations if r['evaluation_role'] != 'excluded']
    train = [r for r in corpus if r['evaluation_role'] == 'human_training']
    test = [r for r in corpus if r['evaluation_role'] == 'human_holdout']
    assert (len(corpus),len(train),len(test)) == (10980,10735,245)
    frozen = dict(seed=2026,k=5,n_labeled=len(corpus),folds=folds,test=split['test'],version='reviewed_v3')
    validate_inputs(corpus,frozen)
    for name,rows in [('annotations',annotations),('corpus',corpus),('train',train),('holdout',test),('density_word_counts',counts)]:
        write_csv(OUT / (name+'.csv'),rows)
    (OUT/'folds.json').write_text(json.dumps(frozen,indent=2)+'\n')
    meta = dict(version='reviewed_v3',protocol='reviewed_v3',total=11000,usable=10980,skipped=19,
                scope_excluded=1,train_n=len(train),test_n=len(test),train_videos=len(video_fold),test_videos=len(test_videos),
                sentiments=dict(Counter(r['sentiment'] for r in annotations)),source_sha256=sha(source),
                manual_annotations=11000,annotation_basis='author_confirmation_2026-12-06',
                selection='Preserved human_v2 holdout and video-to-CV-fold assignments; extension added to training videos only',
                inference_scope='Retrospective reused human holdout; cross-validation results are descriptive',
                files_sha256={p.name:sha(p) for p in OUT.iterdir() if p.is_file()})
    (OUT/'experiment.json').write_text(json.dumps(meta,indent=2)+'\n')
    print('Frozen reviewed_v3: 10735 training + 245 independent-manual holdout',flush=True)


def main():
    if os.environ.get('PYTHONHASHSEED') != '2026':
        raise SystemExit('Set PYTHONHASHSEED=2026 before running for reproducible fastText training')
    prepare()
    train,test,corpus = [load_labeled(OUT/(name+'.csv')) for name in ('train','holdout','corpus')]
    folds=json.loads((OUT/'folds.json').read_text())['folds']
    checkpoints=ROOT/'models_cache/reviewed_v3'
    checkpoints.mkdir(parents=True,exist_ok=True)
    for rep_name in REPRESENTATIONS:
        cv_path, test_path = checkpoints/(rep_name+'_cv.csv'),checkpoints/(rep_name+'_test.csv')
        if cv_path.exists() and test_path.exists():
            print('Resume:',rep_name,flush=True)
            continue
        print('Training:',rep_name,flush=True)
        if rep_name == 'xlmr':
            import torch
            torch.set_num_threads(4)
            rep=REPRESENTATIONS[rep_name]().fit()
            all_rows=train+test
            feature_path=checkpoints/'xlmr.npy'
            fingerprint=hashlib.sha256(json.dumps([r['text'] for r in all_rows],ensure_ascii=False).encode()).hexdigest()
            hash_path=checkpoints/'xlmr.sha256'
            if feature_path.exists() and hash_path.exists() and hash_path.read_text()==fingerprint:
                features=np.load(feature_path)
            else:
                batches=[]
                for start in range(0,len(all_rows),256):
                    batches.append(rep.transform([r['text'] for r in all_rows[start:start+256]]))
                    print('Encoded',min(start+256,len(all_rows)),'/',len(all_rows),flush=True)
                features=np.vstack(batches)
                np.save(feature_path,features);hash_path.write_text(fingerprint)
            feature_by_id={r['comment_id']:x for r,x in zip(all_rows,features)}
            class CachedEncoder:
                def fit(self,*args): return self
                def transform(self,texts):
                    by_text={r['text']:feature_by_id[r['comment_id']] for r in all_rows}
                    return np.stack([by_text[t] for t in texts])
            original=REPRESENTATIONS['xlmr']
            REPRESENTATIONS['xlmr']=CachedEncoder
            cv,_=run_grid(rep_name,list(CLASSIFIERS),corpus,folds)
            REPRESENTATIONS['xlmr']=original
            x_train,x_test=features[:len(train)],features[len(train):]
        else:
            cv,_=run_grid(rep_name,list(CLASSIFIERS),corpus,folds,fasttext_training_videos=True)
            options={'training_videos':{r['video_id'] for r in train}} if rep_name=='fasttext' else {}
            rep=REPRESENTATIONS[rep_name](**options).fit([r['text'] for r in train])
            x_train=rep.transform([r['text'] for r in train]);x_test=rep.transform([r['text'] for r in test])
        records=[]
        for name,factory in CLASSIFIERS.items():
            clf=factory().fit(x_train,[r['sentiment'] for r in train])
            for row,pred in zip(test,clf.predict(x_test)):
                records.append(dict(comment_id=row['comment_id'],video_id=row['video_id'],gold=row['sentiment'],
                                    density=row['density'],n_tokens=row['n_tokens'],representation=rep_name,
                                    classifier=name,fold='reviewed_v3',pred=str(pred)))
        write_csv(cv_path,[r for rows in cv.values() for r in rows]);write_csv(test_path,records)
        print('Completed:',rep_name,flush=True)
    for suffix,name in [('cv','predictions_cv'),('test','predictions')]:
        write_csv(OUT/(name+'.csv'),[r for rep in REPRESENTATIONS for r in load_labeled(checkpoints/(rep+'_'+suffix+'.csv'))])
    # Activate only after the complete grid passes the shared evaluator.
    from src.eval.presentation import load_experiment
    load_experiment('reviewed_v3')
    (DATA/'active_experiment.json').write_text(json.dumps(dict(version='reviewed_v3',protocol='reviewed_v3'),indent=2)+'\n')
    print('Activated reviewed_v3',flush=True)


if __name__ == '__main__':
    main()
