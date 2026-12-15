"""Greedy class-aware IoU tracking; image-plane IDs, not world trajectories."""
def iou(a,b):
    x1=max(a[0],b[0]); y1=max(a[1],b[1]); x2=min(a[2],b[2]); y2=min(a[3],b[3])
    overlap=max(0,x2-x1)*max(0,y2-y1)
    area=lambda c:max(0,c[2]-c[0])*max(0,c[3]-c[1])
    union=area(a)+area(b)-overlap
    return overlap/union if union else 0.

class Tracker:
    def __init__(self,threshold=.3,max_age=5):
        self.tracks={}; self.next_id=1; self.threshold=threshold; self.max_age=max_age
    def update(self,detections):
        candidates=sorted(((iou(t['box'],d['box']),tid,j) for tid,t in self.tracks.items() for j,d in enumerate(detections) if t['label']==d['label']),reverse=True)
        used=set(); assigned={}
        for score,tid,j in candidates:
            if score<self.threshold: break
            if tid not in used and j not in assigned: used.add(tid); assigned[j]=tid
        for tid in list(self.tracks):
            self.tracks[tid]['age']+=1
            if self.tracks[tid]['age']>self.max_age: del self.tracks[tid]
        output=[]
        for j,d in enumerate(detections):
            tid=assigned.get(j)
            if tid is None: tid=self.next_id; self.next_id+=1
            self.tracks[tid]=dict(d,age=0)
            output.append(dict(d,track_id=tid))
        return output
