"""Deterministic two-layer draft router. KiCad DRC remains authoritative."""
from collections import defaultdict
from heapq import heappop, heappush
from math import floor, ceil

STEP = 0.25
WIDTH = 0.25
CLEAR = 0.35
VIA = 0.65
NX, NY = 361, 321

def route(board, pcb, origin, back_cost=1, via_cost=18):
    occupied = [defaultdict(set), defaultdict(set)]
    layers = (pcb.F_Cu, pcb.B_Cu)
    groups = defaultdict(list)

    def xy(p):
        return (pcb.ToMM(p.x)-origin[0], pcb.ToMM(p.y)-origin[1])

    def pos(x, y):
        return pcb.VECTOR2I(pcb.FromMM(x+origin[0]), pcb.FromMM(y+origin[1]))

    def grid(x, y):
        return round(x/STEP), round(y/STEP)

    def rectangle(z, x0, y0, x1, y1, net):
        for x in range(max(0, ceil(x0/STEP)), min(NX, floor(x1/STEP)+1)):
            for y in range(max(0, ceil(y0/STEP)), min(NY, floor(y1/STEP)+1)):
                occupied[z][(x,y)].add(net)

    for fp in board.GetFootprints():
        for pad in fp.Pads():
            net = pad.GetNetCode()
            p = xy(pad.GetPosition())
            zs = [z for z, layer in enumerate(layers) if pad.IsOnLayer(layer)]
            if fp.GetReference().startswith("H"):
                zs = [0,1]
            box = pad.GetBoundingBox()
            x0,y0 = xy(box.GetOrigin())
            x1,y1 = xy(box.GetEnd())
            margin = CLEAR + WIDTH/2
            for z in zs:
                rectangle(z,x0-margin,y0-margin,x1+margin,y1+margin,net)
            if net > 0 and zs:
                groups[net].append((fp.GetReference(),pad.GetNumber(),p,zs))

    def allowed(x,y,z,net):
        if not (4 <= x < NX-4 and 4 <= y < NY-4):
            return False
        if 26 <= x <= 162 and y <= 14:
            return False
        return not (occupied[z].get((x,y),set())-{net})

    def via_ok(x,y,net):
        # Larger envelope than a track; conservative extra grid margin.
        return all(allowed(x+dx,y+dy,z,net)
                   for z in (0,1) for dx in range(-2,3) for dy in range(-2,3))

    def search(a,b,net):
        ax,ay=grid(*a[2]); bx,by=grid(*b[2])
        targets={(bx,by,z) for z in b[3]}
        def h(x,y,z):
            return abs(x-bx)+abs(y-by)
        heap=[]; dist={}; parent={}
        for z in a[3]:
            q=(ax,ay,z); dist[q]=0
            heappush(heap,(h(*q),0,q))
        while heap:
            _,cost,q=heappop(heap)
            if cost != dist[q]: continue
            if q in targets:
                path=[q]
                while q in parent:
                    q=parent[q]; path.append(q)
                return path[::-1]
            x,y,z=q
            step_cost = back_cost if z == 1 else 1
            moves=[(x+1,y,z,step_cost),(x-1,y,z,step_cost),(x,y+1,z,step_cost),(x,y-1,z,step_cost)]
            if via_ok(x,y,net): moves.append((x,y,1-z,via_cost))
            for u,v,w,delta in moves:
                if not allowed(u,v,w,net): continue
                nxt=(u,v,w); nc=cost+delta
                if nc < dist.get(nxt,10**9):
                    dist[nxt]=nc; parent[nxt]=q
                    heappush(heap,(nc+h(*nxt),nc,nxt))
        return None

    def track(a,b,z,net):
        if a==b:return
        t=pcb.PCB_TRACK(board);t.SetStart(pos(*a));t.SetEnd(pos(*b))
        t.SetLayer(layers[z]);t.SetWidth(pcb.FromMM(WIDTH));t.SetNetCode(net);board.Add(t)
        m=CLEAR+WIDTH
        rectangle(z,min(a[0],b[0])-m,min(a[1],b[1])-m,max(a[0],b[0])+m,max(a[1],b[1])+m,net)

    def add_path(a,b,path,net):
        coords=lambda q:(q[0]*STEP,q[1]*STEP)
        track(a[2],coords(path[0]),path[0][2],net)
        start=path[0]; prev=start; direction=None
        for q in path[1:]:
            d=tuple(q[i]-prev[i] for i in range(3))
            if q[2]!=prev[2]:
                track(coords(start),coords(prev),prev[2],net)
                v=pcb.PCB_VIA(board);v.SetPosition(pos(*coords(q)))
                v.SetViaType(pcb.VIATYPE_THROUGH);v.SetLayerPair(*layers)
                v.SetWidth(pcb.FromMM(VIA));v.SetDrill(pcb.FromMM(0.30))
                v.SetNetCode(net);board.Add(v)
                x,y=coords(q);m=CLEAR+VIA/2+WIDTH/2
                for z in (0,1):rectangle(z,x-m,y-m,x+m,y+m,net)
                start=q;direction=None
            elif direction is not None and d!=direction:
                track(coords(start),coords(prev),prev[2],net);start=prev;direction=d
            else:direction=d
            prev=q
        track(coords(start),coords(prev),prev[2],net)
        track(coords(prev),b[2],prev[2],net)

    # Reserve access to shared supply pads before routing individual signals.
    def priority(item):
        net,pads=item
        name=board.FindNet(net).GetNetname()
        return (0 if "DRY" in name else 1 if name in ("GND","VBUS","+3V3") else 2, -len(pads),net)

    successes=failures=0
    for net,pads in sorted(groups.items(),key=priority):
        if len(pads)<2:continue
        # Start from through-hole pads when available, rather than a trapped SMD pad.
        pads=sorted(pads,key=lambda p:(-len(p[3]),p[0],p[1],p[2]))
        connected=[pads[0]]; remaining=pads[1:]
        while remaining:
            pairs=sorted(((abs(a[2][0]-b[2][0])+abs(a[2][1]-b[2][1]),i,j)
                          for i,a in enumerate(connected) for j,b in enumerate(remaining)))
            found=False
            for _,i,j in pairs:
                a,b=connected[i],remaining[j]
                path=search(a,b,net)
                if path:
                    add_path(a,b,path,net);connected.append(remaining.pop(j));successes+=1;found=True;break
            if not found:
                failures+=len(remaining)
                print("Unrouted:",[(p[0],p[1]) for p in remaining])
                break
    print(f"Draft router: {successes} links routed, {failures} unresolved")
