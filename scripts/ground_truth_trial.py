"""Ground-truth instrumentation for one isolated Gazebo run (simulation only).

Records simulator truth for the robot model, wheel odometry and the map->base_link estimate,
then derives localization error and footprint clearance against the known world boxes.
Clearance is planar: rotated robot footprint against each obstacle's box, no padding."""
import argparse,json,math,signal,time
import xml.etree.ElementTree as ET
import numpy as np
FOOT=(0.36,0.31)
def boxes(world):
    out={}
    for m in ET.parse(world).getroot().iter('model'):
        if m.get('name') in ('ground','sidewalk') or m.find('.//collision') is None:continue
        p=list(map(float,m.find('pose').text.split()));s=list(map(float,m.find('.//collision/geometry/box/size').text.split()))
        out[m.get('name')]=rect(p[0],p[1],p[5],s[0]/2,s[1]/2)
    return out
def rect(x,y,a,hx,hy):
    c,s=math.cos(a),math.sin(a)
    return np.array([[x+c*u-s*v,y+s*u+c*v] for u,v in((hx,hy),(-hx,hy),(-hx,-hy),(hx,-hy))])
def overlap(p,q):
    for poly in(p,q):
        for i in range(4):
            e=poly[(i+1)%4]-poly[i];n=np.array([-e[1],e[0]])
            a,b=p@n,q@n
            if a.max()<b.min() or b.max()<a.min():return False
    return True
def ptseg(p,a,b):
    d=b-a;t=np.clip(((p-a)@d)/(d@d),0,1);return float(np.linalg.norm(p-a-t*d))
def gap(p,q):
    if overlap(p,q):return 0.
    return min(min(ptseg(p[i],q[j],q[(j+1)%4]),ptseg(q[i],p[j],p[(j+1)%4])) for i in range(4) for j in range(4))
def yaw(q):return math.atan2(2*(q.w*q.z+q.x*q.y),1-2*(q.y*q.y+q.z*q.z))
def main():
    a=argparse.ArgumentParser();a.add_argument('--out',required=True);a.add_argument('--world',required=True);a=a.parse_args()
    import rclpy
    from rclpy.node import Node
    from rclpy.parameter import Parameter
    from rclpy.qos import qos_profile_sensor_data as Q
    from tf2_msgs.msg import TFMessage
    from nav_msgs.msg import Odometry
    import tf2_ros
    rclpy.init();n=Node('gt_recorder',parameter_overrides=[Parameter('use_sim_time',value=True)])
    buf=tf2_ros.Buffer();tf2_ros.TransformListener(buf,n);gt=[];od=[];est=[]
    def on(m):
        # The bridge drops entity names; the model pose is first. analyse() checks it starts at spawn.
        for t in m.transforms[:1]:
            x=t.transform.translation;gt.append((n.get_clock().now().nanoseconds*1e-9,  # bridge leaves stamps empty
                x.x,x.y,yaw(t.transform.rotation),x.z))
    def o(m):
        s=m.header.stamp;p=m.pose.pose;od.append((s.sec+s.nanosec*1e-9,p.position.x,p.position.y,yaw(p.orientation)))
    def tick():
        try:t=buf.lookup_transform('map','base_link',rclpy.time.Time())
        except Exception:return
        s=t.header.stamp;x=t.transform.translation;est.append((s.sec+s.nanosec*1e-9,x.x,x.y,yaw(t.transform.rotation)))
    n.create_subscription(TFMessage,'/ground_truth',on,Q);n.create_subscription(Odometry,'/odom',o,10);n.create_timer(.1,tick)
    stop=[0];signal.signal(signal.SIGTERM,lambda *_:stop.__setitem__(0,1));signal.signal(signal.SIGINT,lambda *_:stop.__setitem__(0,1))
    while not stop[0]:
        try:rclpy.spin_once(n,timeout_sec=.1)
        except Exception:break
    json.dump({'gt':gt,'odom':od,'est':est},open(a.out,'w'))
def analyse(path,world):
    d=json.load(open(path));g=np.unique(np.array(d['gt']),axis=0);B=boxes(world);r={'gt_samples':len(g)}
    if len(g)<10:return r
    if math.hypot(g[0,1],g[0,2]-2)>.05:raise ValueError('First pose is not the spawn pose')
    _,i=np.unique(g[:,0],return_index=True);g=g[i];yw=np.unwrap(g[:,3])
    r['path_length_m']=float(np.hypot(*np.diff(g[:,1:3],axis=0).T).sum())
    c={k:min(gap(rect(x,y,a,*FOOT),b) for x,y,a in g[::2,1:4]) for k,b in B.items()}
    r['min_footprint_clearance_m']=min(c.values());r['nearest_obstacle']=min(c,key=c.get);r['footprint_contact']=min(c.values())==0.
    r['final_xy']=g[-1,1:3].tolist();r['height_drop_m']=float(g[0,4]-g[:,4].min());r['left_sidewalk']=r['height_drop_m']>.05
    for key in('odom','est'):
        e=np.array(d[key])
        if len(e)<10:continue
        e=e[np.unique(e[:,0],return_index=True)[1]];e=e[(e[:,0]>=g[0,0])&(e[:,0]<=g[-1,0])]
        G=np.stack([np.interp(e[:,0],g[:,0],v) for v in(g[:,1],g[:,2],yw)],1);X=e[:,1:3]
        if key=='odom': # express odometry in the world frame through its first sample only
            t=G[0,2]-e[0,3];R=np.array([[math.cos(t),-math.sin(t)],[math.sin(t),math.cos(t)]]);X=(X-X[0])@R.T+G[0,:2]
        z=np.hypot(*(X-G[:,:2]).T);r[key+'_ate_rmse_m']=float(np.sqrt((z**2).mean()));r[key+'_ate_max_m']=float(z.max())
        if key=='est':
            dy=(e[:,3]-G[:,2]+np.pi)%(2*np.pi)-np.pi;r['est_yaw_rmse_deg']=float(np.degrees(np.sqrt((dy**2).mean())))
    return r
if __name__=='__main__':main()
