"""Generate a small accessible dot plot using only the archived audit."""
from pathlib import Path
import json


def chart(summary):
    names = [('segformer','SegFormer-B0'),('deeplabv3plus','DeepLabV3+'),
             ('segformer_b2','SegFormer-B2'),('segformer_b3','SegFormer-B3'),
             ('pidnet','PIDNet-S'),('lraspp','LR-ASPP')]
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="435" viewBox="0 0 1000 435">',
             '<title>HERMES • WalkScapes validation, 24 train / 8 validation</title>',
             '<rect width="1000" height="435" rx="14" fill="#f3f7fa"/>',
             '<g font-family="DejaVu Sans,sans-serif" fill="#112d49" font-size="16">']
    def label(x,y,s,weight=400):
        parts.append(f'<text x="{x}" y="{y}" font-weight="{weight}">{s}</text>')
    label(26,35,'HERMES    /    WalkScapes     •     24 train, 8 validation     •     128 × 256',700)
    for x,field,title in [(220,'miou','mIoU • 9 κλάσεις'),(620,'person_iou','IoU πεζών')]:
        label(x,78,title,700)
        for t in range(0,26,5):
            pos = x+t*11
            parts.append(f'<path d="M {pos} 95 v263" stroke="#c1d0dd"/>')
            label(pos-8,380,str(t)+'%')
        for i,(key,name) in enumerate(names):
            row = summary['models'][key][field]
            y = 116+i*44
            if x==220:
                label(26,y+5,name)
            for offset,score in zip([-7,0,7],row['values']):
                parts.append(f'<circle cx="{x+1100*score:.2f}" cy="{y+offset}" r="4" fill="#087e82"/>')
            pos = x+1100*row['mean']
            parts.append(f'<path d="M {pos:.2f} {y-13} v26" stroke="#c44d24" stroke-width="3"/>')
            label(x+300,y+5,format(row['mean'],'.2%'),700)
    label(26,417,'Κουκκίδες ανά αρχικοποίηση (42, 43, 44 από πάνω προς τα κάτω)   •   Πορτοκαλί γραμμή και τιμή = μέσος όρος')
    return '\n'.join(parts+['</g></svg>'])


if __name__ == '__main__':
    base = Path('experiments/results/validation18')
    (base/'comparison.svg').write_text(chart(json.loads((base/'summary.json').read_text())))
