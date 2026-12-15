import argparse,json,time
import numpy as np
import onnxruntime as ort

def main():
    p=argparse.ArgumentParser(); p.add_argument('--model',required=True); p.add_argument('--runs',type=int,default=100); p.add_argument('--provider',default='CPUExecutionProvider'); a=p.parse_args()
    if a.runs<1 or a.provider not in ort.get_available_providers(): raise ValueError('Unavailable provider or invalid runs')
    session=ort.InferenceSession(a.model,providers=[a.provider])
    inp=session.get_inputs()[0]; x=np.zeros(tuple(inp.shape),np.float32)
    for _ in range(10):session.run(None,{inp.name:x})
    times=[]
    for _ in range(a.runs):
        t=time.perf_counter(); session.run(None,{inp.name:x});times.append(time.perf_counter()-t)
    print(json.dumps({'providers':session.get_providers(),'runs':a.runs,'input':'synthetic zero tensor; performance only','p50_ms':1000*np.percentile(times,50),'p95_ms':1000*np.percentile(times,95),'fps':1/np.mean(times)},indent=2))
if __name__=='__main__':main()
