"""Local ROS simulation panel. The only command it can publish is stop."""
import json
import math
import os
import time
from collections import deque


def main():
    if os.getenv('ROS_LOCALHOST_ONLY') != '1' or os.getenv('ROS_DOMAIN_ID') not in ('71','74','78'):
        raise RuntimeError('Choose an isolated local Hermes simulation domain (71, 74 or 78)')
    import tkinter as tk
    from PIL import Image, ImageTk
    import rclpy
    from rclpy.parameter import Parameter
    from rclpy.qos import QoSProfile, ReliabilityPolicy, DurabilityPolicy
    from sensor_msgs.msg import BatteryState, Image as Frame, LaserScan
    from nav_msgs.msg import Odometry, OccupancyGrid, Path
    from std_msgs.msg import Bool, String
    from cv_bridge import CvBridge
    import numpy as np

    rclpy.init()
    n = rclpy.create_node('simulation_panel', parameter_overrides=[Parameter('use_sim_time',value=True)])
    bridge = CvBridge()
    stop = n.create_publisher(Bool,'/estop',10)
    latest = {}
    trail = deque(maxlen=400)
    fps = deque(maxlen=50)
    def receive(key, msg):
        now = time.monotonic()
        latest[key] = (now,msg)
        if key == 'odom':
            p = msg.pose.pose.position
            trail.append((p.x,p.y))
        if key == 'latency':
            fps.append(now)

    topics = [('rgb',Frame,'/camera/image'),('overlay',Frame,'/perception/overlay'),
              ('scan',LaserScan,'/scan'),('odom',Odometry,'/odom'),('state',String,'/delivery/state'),
              ('battery',BatteryState,'/battery_state'),('tracks',String,'/perception/tracks'),
              ('latency',String,'/perception/latency'),('map',OccupancyGrid,'/map'),('plan',Path,'/plan')]
    for key, typ, topic in topics:
        qos = QoSProfile(depth=1,reliability=ReliabilityPolicy.BEST_EFFORT)
        if key == 'map':
            qos.durability = DurabilityPolicy.TRANSIENT_LOCAL
        n.create_subscription(typ,topic,lambda msg,k=key:receive(k,msg),qos)

    root = tk.Tk()
    root.title('HERMES   /   SIMULATION')
    root.geometry('1050x760')
    dark, teal, white = '#101d2b','#5ce3ca','#eff6ff'
    root.configure(bg=dark)
    title = tk.Label(root,text='HERMES    /    SIMULATION    •    DISCONNECTED',bg=dark,fg=teal,font=('Helvetica',16,'bold'))
    title.pack(pady=10)
    status = tk.Label(root,bg=dark,fg=white,font=('Helvetica',12))
    status.pack()
    def halt():
        stop.publish(Bool(data=True))
        button.config(text='STOP REQUEST SENT  •  VERIFY STANDSTILL')
    button = tk.Button(root,text='REQUEST SIMULATION STOP',command=halt,bg='#b82542',fg='white',font=('Helvetica',13,'bold'))
    button.pack(side='bottom',fill='x',ipady=8)
    body = tk.Frame(root,bg=dark)
    body.pack(expand=True,fill='both')
    panels = []
    for i in range(4):
        body.columnconfigure(i%2,weight=1,uniform='w')
        body.rowconfigure(i//2,weight=1,uniform='h')
        canvas = tk.Canvas(body,bg='#172a3d',width=100,height=100,highlightthickness=0)
        canvas.grid(row=i//2,column=i%2,sticky='nsew',padx=6,pady=6)
        panels.append(canvas)

    def render():
        for _ in range(30):
            rclpy.spin_once(n,timeout_sec=0.)
        now = time.monotonic()
        live = {k:v for k,(t,v) in latest.items() if now-t<2}
        connected = 'odom' in live and n.get_clock().now().nanoseconds>0
        title.config(text='HERMES    /    SIMULATION    •    '+('ODOMETRY ONLINE' if connected else 'DISCONNECTED / STALE'))
        detail = [live['state'].data if 'state' in live else 'Mission —']
        if 'battery' in live:
            detail.append(f"Battery {live['battery'].percentage:.0%}")
        if 'latency' in live and len(fps)>1 and fps[-1]>fps[0]:
            detail.append(f'{(len(fps)-1)/(fps[-1]-fps[0]):.1f} masks/s')
        if 'tracks' in live:
            try:
                detail.append(f"{len(json.loads(live['tracks'].data)['tracks'])} detections")
            except (TypeError, KeyError, ValueError):
                detail.append('Invalid tracks')
        if 'odom' in live:
            pose = live['odom'].pose.pose
            q = pose.orientation
            yaw = math.atan2(2*(q.w*q.z+q.x*q.y),1-2*(q.y*q.y+q.z*q.z))
            detail.append(f'odom ({pose.position.x:.2f}, {pose.position.y:.2f}) m  {math.degrees(yaw):.0f}°')
        status.config(text='    |    '.join(detail))
        for c,key in zip(panels,['rgb','overlay','scan','map']):
            c.delete('all')
            w,h = c.winfo_width(),c.winfo_height()
            msg = live.get(key)
            if key=='map' and 'map' in latest:
                msg = latest[key][1]
            if msg is None or min(w,h)<50:
                c.create_text(w/2,h/2,text=key.upper()+'   /   NO CURRENT DATA',fill=white)
                continue
            if key=='scan':
                for i,r in enumerate(msg.ranges):
                    if math.isfinite(r) and msg.range_min<=r<=msg.range_max:
                        a = msg.angle_min+i*msg.angle_increment
                        x,y = w/2-r*math.sin(a)*20,h/2-r*math.cos(a)*20
                        c.create_rectangle(x,y,x+1,y+1,outline=teal)
                if 'odom' in live and len(trail)>1:
                    pts=[]
                    for x,y in trail:
                        dx,dy=x-pose.position.x,y-pose.position.y
                        pts.extend([w/2+20*(dx*math.sin(yaw)-dy*math.cos(yaw)),
                                    h/2-20*(dx*math.cos(yaw)+dy*math.sin(yaw))])
                    c.create_line(*pts,fill='#ffb55e',width=2)
                c.create_text(w/2,h/2,text='▲',fill=white)
                c.create_text(10,12,text='LiDAR  •  20 px/m',anchor='w',fill=white)
                continue
            if key=='map':
                info = msg.info
                a = np.asarray(msg.data).reshape(info.height,info.width)
                im = Image.fromarray(np.where(a<0,100,245-2*a.astype(float)).astype('uint8')[::-1])
            else:
                im = Image.fromarray(bridge.imgmsg_to_cv2(msg,desired_encoding='rgb8'))
            im.thumbnail((w,h-24))
            c.photo = ImageTk.PhotoImage(im)
            c.create_image(w/2,h/2+12,image=c.photo)
            c.create_text(10,12,text=key.upper()+('  •  cached' if key not in live else ''),anchor='w',fill=white)
            if key=='overlay' and 'tracks' in live:
                try:
                    data = json.loads(live['tracks'].data)
                    if data['stamp_ns']==msg.header.stamp.sec*10**9+msg.header.stamp.nanosec and data['frame_id']==msg.header.frame_id:
                        for track in data['tracks']:
                            x,y,u,v = track['box']
                            sx,sy = im.width/msg.width,im.height/msg.height
                            ox,oy = (w-im.width)/2,(h-im.height)/2+12
                            c.create_rectangle(ox+x*sx,oy+y*sy,ox+u*sx,oy+v*sy,outline=teal,width=2)
                            c.create_text(ox+x*sx,oy+y*sy,text=track['label'],anchor='sw',fill=white)
                except (KeyError,TypeError,ValueError):
                    pass
            if key=='map' and 'plan'  in live and live['plan'].header.frame_id==msg.header.frame_id and abs(info.origin.orientation.w-1)<1e-6 and info.resolution>0:
                pts=[]
                for item in live['plan'].poses:
                    p=item.pose.position
                    pts.extend([(w-im.width)/2+(p.x-info.origin.position.x)*im.width/(info.width*info.resolution),
                                (h+im.height)/2+12-(p.y-info.origin.position.y)*im.height/(info.height*info.resolution)])
                if len(pts)>=4:
                    c.create_line(*pts,fill='#0074e8',width=3)
        root.after(100,render)
    try:
        root.after(100,render)
        root.mainloop()
    finally:
        n.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
