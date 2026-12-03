"""Refresh current documentation from the validated reviewed_v3 predictions."""
import json
import hashlib
import importlib.metadata
from pathlib import Path
from src.eval.presentation import load_experiment, export_analysis, NAMES
from src.eval.sprint5 import macro

ROOT=Path(__file__).resolve().parents[2]


def main():
    e=load_experiment('reviewed_v3')
    result=export_analysis(e)
    old=load_experiment('human_v2')
    assert e['ids']==old['ids'] and (e['y']==old['y']).all()
    changes=[]
    for row in result['metrics']:
        key=(row['representation'],row['classifier'])
        previous=macro(old['y'],old['predictions'][key])
        changes.append(dict(representation=key[0],classifier=key[1],previous_macro_f1=previous,
                            current_macro_f1=row['macro_f1'],delta=row['macro_f1']-previous))
    result['comparison_with_human_v2']=changes
    portable={k:v for k,v in result.items() if k!='errors'}
    portable['packages']={name:importlib.metadata.version(name) for name in ['numpy','scikit-learn','gensim','torch','transformers']}
    portable['source_sha256']={name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in ['src/models/run_reviewed.py','src/models/run_cv.py','src/features/representations.py','src/eval/presentation.py','src/eval/sprint5.py']}
    portable['predictions_sha256']={name:hashlib.sha256((ROOT/'data/labeled/reviewed_v3'/name).read_bytes()).hexdigest() for name in ['predictions.csv','predictions_cv.csv']}
    target=ROOT/'data/labeled/reviewed_v3/results.json'
    target.write_text(json.dumps(portable,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    best=result['best']; significant=sum(r['p_holm']<.05 for r in result['tests'])
    lines=['# Kazakh-Russian sentiment classification: reviewed_v3','',
           'Current corpus: **11,000 reviewed decisions**. There are **10,980 usable rows**,',
           '**10,735 training rows** from 147 videos and **245 test rows** from 49 other videos.',
           'Nineteen skips and one separate technical exclusion stay outside modeling.','',
           'The original 1,000 decisions were independently manual. The extension contains',
           '10,000 model-assisted decisions whose review the owner confirmed on 2 December 2026.',
           'The extension is now included in training. Original provenance remains in the source exports.',
           'The original human_v2 test IDs, texts and labels are preserved exactly.','',
           f"Highest observed test macro-F1: **{NAMES[best['representation']]} + {best['classifier']}, {best['macro_f1']:.3f}**.",
           f"Accuracy: **{best['accuracy']:.3f}**. Holm-significant paired comparisons: **{significant}/16**.",'',
           '| Representation | Classifier | CV macro-F1* | Test accuracy | Macro precision | Macro recall | Test macro-F1 |',
           '|---|---|---:|---:|---:|---:|---:|']
    for row in result['metrics']:
        lines.append(f"| {NAMES[row['representation']]} | {row['classifier']} | {row['cv_macro_f1']:.3f} | {row['accuracy']:.3f} | {row['macro_precision']:.3f} | {row['macro_recall']:.3f} | {row['macro_f1']:.3f} |")
    lines += ['', '*CV is descriptive. The original teacher generated the model-assisted labels before',
              'these CV folds, using all 735 original training labels. Consequently the extension can',
              'carry information from original training labels across CV folds. High CV scores may',
              'measure consistency with the teacher and cannot establish independent generalization.',
              'The primary evaluation is the independent-manual 245-row holdout, which has already',
              'been inspected in earlier research. The analysis is retrospective and exploratory.','',
              '## Change on the same test','',
              '| System | human_v2 | reviewed_v3 | Delta macro-F1 |','|---|---:|---:|---:|']
    for r in changes:
        lines.append(f"| {r['representation']} + {r['classifier']} | {r['previous_macro_f1']:.3f} | {r['current_macro_f1']:.3f} | {r['delta']:+.3f} |")
    mono=next(r for r in result['density'] if r['group']=='mono')
    high=next(r for r in result['density'] if r['group']=='high')
    lines += ['', '## Research hypotheses', '',
              f"H1: the highest observed result belongs to {NAMES[best['representation']]} + {best['classifier']}. Statistical superiority requires the paired comparisons, not ranking alone.",
              f"H2: the XLM-R minus fastText LR gap is {mono['xlmr']-mono['fasttext']:+.3f} in mono and {high['xlmr']-high['fasttext']:+.3f} in high.",
              'H3: mono-to-high changes in LR macro-F1 are ' + ', '.join(f"{NAMES[rep]} {high[rep]-mono[rep]:+.3f}" for rep in ['tfidf_word','tfidf_char','fasttext']) + '.',
              'H2/H3 comparisons are descriptive; there is no separate representation-by-density interaction test.',
              '', 'These deltas are point estimates on identical test labels. The 16 corrected tests',
              'compare systems within reviewed_v3; they do not test these before/after deltas.','',
              '## Protocol','',
              'Four representations and two linear classifiers use identical partitions. TF-IDF',
              'vocabularies fit inside training folds. fastText uses unlabeled text from training',
              'videos only, excluding the original 1,000 sampled IDs. Extension texts may occur in',
              'its unsupervised training corpus on training videos. Frozen XLM-R uses a pinned',
              'checkpoint, mean pooling and 256-token truncation. C=1, balanced class weights,',
              'seed 2026. Unknown density remains explicit for 11 extension rows and does not',
              'exclude their sentiment targets. Density subgroup eligibility requires five assigned words.',
              'Paired inference uses 10,000 video-block permutations, 95% video-bootstrap intervals',
              'and Holm correction across 16 comparisons. McNemar is an auxiliary diagnostic.','',
              '## Original plan: outstanding items','',
              '- Independent human-human annotation agreement is unmeasured. This remains open against weeks 5-6.',
              '- Error exports cover all mistakes; length and mixing groups are measured. Notebook 03 includes assistant observations on 12 predetermined TF-IDF errors. Estimating semantic error-type prevalence still requires coding the full error set.',
              '- Thirty proposed skip corrections and 13 ambiguous scope cases remain pending in data/interim. No labels were changed to reach a target count.',
              '- The second-annotator and qualitative error-analysis requirements cannot be declared complete solely from adding 10,000 rows.','',
              '## Files and reproduction','',
              '- `data/labeled/reviewed_11000/`: reviewed source decisions and provenance.',
              '- `data/labeled/reviewed_v3/`: frozen corpus, partitions, predictions and current results.',
              '- `data/labeled/human_v2/`: historical baseline on 735 training rows.',
              '- `notebooks/01` through `04`: current corpus, comparison, errors and retraining.',
              '- Notebook 05: historical generation and human-review provenance of the extension.',
              '- `PROJECT_CONTEXT.md`: current summary followed by archived reports.',
              '- `presentation/kazakh_russian_sentiment_final.pptx`: current presentation.','',
              '```powershell',
              "$env:PYTHONHASHSEED = '2026'", "$env:HF_HUB_OFFLINE = '1'",
              './.venv/Scripts/python.exe -m src train-reviewed',
              './.venv/Scripts/python.exe -m src.eval.current_release',
              './.venv/Scripts/python.exe -m src notebooks', '```','',
              'The training runner resumes verified per-representation outputs in models_cache/reviewed_v3.',
              'Remove those generated checkpoints to force a full training rerun. The analysis commands',
              'recreate reports/ as disposable outputs. Notebook 04 independently retrains TF-IDF.',
              'Install requirements.txt for full training or requirements-notebooks.txt for offline notebook analysis.','']
    summary='\n'.join(lines)
    (ROOT/'README.md').write_text(summary,encoding='utf-8')
    context=ROOT/'PROJECT_CONTEXT.md'
    previous=context.read_text(encoding='utf-8')
    marker='<!-- HISTORICAL_CONTEXT_START -->'
    history=previous.split(marker,1)[1] if marker in previous else previous
    context.write_text(summary+'\n\n'+marker+'\n\n# Historical context before reviewed_v3\n\n'
                       'All earlier current-status claims below belong to historical versions.\n\n'+history,encoding='utf-8')
    (ROOT/'data/labeled/reviewed_v3/README.md').write_text(summary,encoding='utf-8')
    print(f"Current summary refreshed: {best['representation']} + {best['classifier']} {best['macro_f1']:.3f}; significant={significant}")


if __name__=='__main__':
    main()
