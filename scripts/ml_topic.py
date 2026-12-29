"""Text classifier trained on the labelled KPSC questions, combined with the keyword rules."""
import json, os
import re
import sys

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_predict
from sklearn.pipeline import make_pipeline, make_union

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from classify import classify, COMPILED, SUBJECTS

W = os.environ.get('QB_WORK', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'work')) + os.sep


def text_of(q):
    return q['question'] + ' Options: ' + ' | '.join(q['options'].values())


def rule_scores(t):
    """Per-subject total of rule weights, as features."""
    v = {c: 0.0 for c in SUBJECTS}
    for code, sec, top, w, pats in COMPILED:
        for lab, rx in pats:
            if rx.search(t):
                v[code] += w
    return [v[c] for c in SUBJECTS]


def make_model():
    vec = make_union(TfidfVectorizer(ngram_range=(1, 2), min_df=1, sublinear_tf=True, stop_words='english'),
                     TfidfVectorizer(analyzer='char_wb', ngram_range=(3, 5), min_df=2, sublinear_tf=True, max_features=60000))
    return vec, LogisticRegression(max_iter=3000, C=8, class_weight='balanced')


def fit(Q):
    X = [text_of(q) for q in Q]
    y = [q['subject_code'] for q in Q]
    vec, clf = make_model()
    Xv = vec.fit_transform(X)
    from scipy.sparse import hstack, csr_matrix
    R = csr_matrix(np.array([rule_scores(t) for t in X]) / 10.0)
    clf.fit(hstack([Xv, R]).tocsr(), y)
    return vec, clf


def predict_proba(vec, clf, texts):
    from scipy.sparse import hstack, csr_matrix
    Xv = vec.transform(texts)
    R = csr_matrix(np.array([rule_scores(t) for t in texts]) / 10.0)
    return clf.predict_proba(hstack([Xv, R]).tocsr())


if __name__ == '__main__':
    qb = json.load(open(W + 'qb_data.json', encoding='utf-8'))
    Q = qb['questions']
    # cross-validated accuracy on KPSC
    from sklearn.model_selection import StratifiedKFold
    y = np.array([q['subject_code'] for q in Q])
    texts = [text_of(q) for q in Q]
    pred = np.empty(len(Q), dtype=object)
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=0)
    ycv = np.array([c if (y == c).sum() >= 5 else 'GK' for c in y])
    for tr, te in skf.split(texts, ycv):
        vec, clf = fit([Q[i] for i in tr])
        p = predict_proba(vec, clf, [texts[i] for i in te])
        pred[te] = clf.classes_[p.argmax(1)]
    print('ML+rules subject accuracy (5-fold on KPSC):', (pred == y).mean())
