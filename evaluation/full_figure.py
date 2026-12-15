"""Vector figure of observed IoU and ground-truth-normalized error rates."""
from pathlib import Path
import json
import numpy as np
from training.labels import CLASSES
from evaluation.aggregate_seeds import aggregate


def figure(base):
    import matplotlib.pyplot as plt
    from matplotlib.ticker import PercentFormatter
    reports = [json.loads((base/f'b0-{seed}.json').read_text()) for seed in (42,43,44)]
    metrics = aggregate(reports)['models']['segformer']['per_class_iou']
    cm = sum(np.asarray(r['confusion']) for r in reports)
    ids = np.where(cm.sum(1)>0)[0]
    labels = ['Οδός','Πεζοδρόμιο','Πεζός','Οχήματα','Φανάρι','Διάβαση','Κράσπεδο',
              'Ποδήλατο','Εμπόδιο','Βλάστηση','Κτίριο','Ουρανός','Λοιπά']
    values = np.asarray([metrics[CLASSES[i]]['values'] for i in ids])
    plt.rcParams.update({'svg.fonttype':'none','font.size':10,'svg.hashsalt':'hermes'})
    fig,(left,right) = plt.subplots(1,2,figsize=(14,6.6),gridspec_kw={'width_ratios':[1,1.55]})
    fig.subplots_adjust(left=.1,bottom=.22,right=.98,top=.81,wspace=.35)
    fig.text(.025,.93,'HERMES    /    SegFormer-B0    •    WalkScapes',fontsize=18,weight='bold',color='#103551')
    fig.text(.025,.88,'222 εικόνες δοκιμής   ·   128 × 256   ·   μία εποχή   ·   αρχικοποιήσεις 42, 43, 44',color='#365360')
    y = np.arange(len(ids))
    left.barh(y,values.mean(1),height=.55,color='#157973',xerr=values.std(1,ddof=1),capsize=3)
    left.set_yticks(y,[labels[i] for i in ids])
    left.set_xlim(0,1.06)
    left.xaxis.set_major_formatter(PercentFormatter(1))
    left.invert_yaxis()
    left.spines[['top','right','left']].set_visible(False)
    left.set_title('Μέση IoU και τυπική απόκλιση',loc='left',pad=14)
    for i,row in enumerate(values):
        left.text(row.mean()+row.std(ddof=1)+.02,i,f'{100*row.mean():.1f}%',va='center')
    p = cm[ids]/cm[ids].sum(1,keepdims=True)
    right.imshow(p,cmap='Blues',aspect='auto',vmin=0,vmax=1)
    right.set_yticks(y,[labels[i] for i in ids])
    right.set_xticks(range(len(labels)),labels,rotation=47,ha='right')
    right.set_title('Πραγματική κλάση ανά γραμμή, πρόβλεψη ανά στήλη',loc='left',pad=14)
    for i,j in zip(*np.where(p>=.01)):
        right.text(j,i,f'{p[i,j]*100:.0f}',va='center',ha='center',color='white' if p[i,j]>.55 else '#163555')
    fig.text(.025,.035,'Δεξιά εμφανίζονται ποσοστά ≥1% μετά τη συνένωση των τριών πινάκων. Οι κενές τιμές μπορεί να είναι μη μηδενικές.',fontsize=10)
    fig.savefig(base/'results.svg',metadata={'Date':None})
    plt.close(fig)


if __name__ == '__main__':
    figure(Path('experiments/results/full_cpu/test'))
