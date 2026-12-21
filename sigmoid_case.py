"""Parametric Wavetop and Angletop card boxes with interchangeable halves (mm)."""
from dataclasses import dataclass, replace
from math import cos, pi, sin
from pathlib import Path

import cadquery as cq


@dataclass(frozen=True)
class Spec:
    # Finished internal dimensions. Include any desired clearance yourself.
    cavity_height: float = 90
    cavity_width: float = 65
    cavity_depth: float = 34

    # Shell geometry and fit between the printed halves, independent of card fit.
    shell: float = 2.4  # closed-end thickness
    side_wall: float = 3.3  # includes the sleeve locally
    end_wall: float = 7.0
    corner_radius: float = 3.2
    bevel: float = 0.8
    seam_low: float = 0.25  # seam_high is 1 - seam_low for interchangeable halves
    curve_handle: float = 0.42
    seam_gap: float = 0.42
    sleeve_height: float = 14.2  # above the low point of the S seam
    blend_at: float = 0.52  # Bezier parameter from the high end toward the low end
    return_wall: float = 1.5
    side_gap: float = 0.40  # between nested sleeve and receiver
    head_gap: float = 0.44  # sleeve-to-receiver clearance along opening axis
    magnet_diameter: float = 10
    magnet_thickness: float = 2
    magnet_diameter_extra: float = 0.25
    magnet_depth_extra: float = 0.15
    spine_text: str = ''  # empty leaves the long spine blank
    spine_text_size: float = 14.197573656845753  # shared bold DejaVu Sans size for all closures
    spine_text_depth: float = 0.60
    spine_font: str = 'DejaVu Sans'
    closure: str = 'magnetic'
    snap_width: float = 8.0
    snap_arm: float = 1.45
    snap_engagement: float = 0.28
    sleeve_end_override: float | None = None
    magnet_lead_in: float = 0.45
    magnet_grip: float = 0.08  # effective diametral interference at three glue-fit ribs
    rail_grip: float = 0.28  # local interference of the pill detent only
    split: str = 'wave'

    @property
    def sleeve_end(self):
        if self.sleeve_end_override is not None:
            return self.sleeve_end_override
        return (self.end_wall-self.side_gap)/2

    @property
    def cavity(self):
        return self.cavity_width,self.cavity_depth,self.cavity_height

    @property
    def height(self):
        return self.cavity[2]+2*self.shell

    @property
    def radius(self):
        return (self.magnet_diameter+self.magnet_diameter_extra)/2

    @property
    def pocket_depth(self):
        return self.magnet_thickness+self.magnet_depth_extra

    @property
    def seam_controls(self):
        w = self.cavity[0]
        k = w*self.curve_handle
        high = self.height*(1-self.seam_low)-self.seam_gap/2
        low = self.height*self.seam_low-self.seam_gap/2
        return ((-w/2,high),(-w/2+k,high),(w/2-k,low),(w/2,low))

    @property
    def blend_point(self):
        if self.split == 'angle':
            high,low = self.seam_controls[0][1],self.seam_controls[-1][1]
            tip = 1.25  # Keep both sleeve tips on their own side of the midpoint.
            return tip,(high+low)/2-tip
        t = self.blend_at
        u = 1-t
        weights = (u**3,3*u*u*t,3*u*t*t,t**3)
        return tuple(sum(k*v for k,v in zip(weights,coords)) for coords in zip(*self.seam_controls))

    @property
    def return_length(self):
        return self.cavity[0]/2-self.blend_point[0]

    @property
    def blend_slope(self):
        if self.split == 'angle':
            return -1.0
        t = self.blend_at
        weights = (3*(1-t)**2,6*(1-t)*t,3*t**2)
        dx,dz = (sum(k*(b-a) for k,a,b in zip(weights,coords,coords[1:]))
                 for coords in zip(*self.seam_controls))
        return dz/dx

def block(x0,x1,y0,y1,z0,z1):
    return cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,cq.Vector(x0,y0,z0))


def lower_tool(p):
    w,d,_ = p.cavity
    limit = w/2+p.end_wall+2
    depth = d+2*p.side_wall+4
    cpos,handle1,handle2,epos = p.seam_controls
    high,low = cpos[1],epos[1]
    def at(x,z):
        return cq.Vector(x,-depth/2,z)
    if p.split == 'angle':
        run = (high-low)/2
        wire = cq.Wire.makePolygon([at(x,z) for x,z in
            [(-limit,-2),(-limit,high),(-run,high),(run,low),(limit,low),(limit,-2)]],close=True)
        return cq.Solid.extrudeLinear(wire,[],cq.Vector(0,depth,0))
    a,b,c,e,f,g = [at(x,z) for x,z in [(-limit,-2),(-limit,high),cpos,
                                     epos,(limit,low),(limit,-2)]]
    edge = cq.Edge
    wire = cq.Wire.assembleEdges([
        edge.makeLine(a,b),edge.makeLine(b,c),
        edge.makeBezier([c,at(*handle1),at(*handle2),e]),
        edge.makeLine(e,f),edge.makeLine(f,g),edge.makeLine(g,a),
    ])
    return cq.Solid.extrudeLinear(wire,[],cq.Vector(0,depth,0))


def flip(shape,p):
    return shape.rotate((0,0,0),(0,1,0),180).translate((0,0,p.height))


def wrap_tool(p,z0,extra=0,head_gap=0):
    """U section with a roof matching the seam slope at both return tips."""
    w,d,_ = p.cavity
    inner,outer = d/2-extra,d/2+p.return_wall+extra
    end = w/2  # narrow-end plane of the card cavity
    tip = end-p.return_length-extra
    back = end+p.sleeve_end+extra
    points = [(end-extra,-inner),(end-extra,inner),(tip,inner),
              (tip,outer),(back,outer),(back,-outer),(tip,-outer),(tip,-inner)]
    x,z = p.blend_point
    z += head_gap
    end_z = p.seam_controls[-1][1]+p.sleeve_height+head_gap
    lead = min(p.return_length*0.22,(z-end_z)*0.82/-p.blend_slope)
    # The first handle shares the enclosure seam's tangent. The second is
    # horizontal, leaving the sleeve level across the magnetic end wall.
    def at(x,z):
        return cq.Vector(x,-outer-1,z)
    if p.split == 'angle':
        knee = x+z-end_z  # A 45° drop reaches the raised, flat sleeve landing sooner.
        wire = cq.Wire.makePolygon([at(px,pz) for px,pz in [
            (tip-1,z0-1),(tip-1,z+x-tip+1),(knee,end_z),(back+1,end_z),
            (back+1,z0-1)]],close=True)
        roof = cq.Solid.extrudeLinear(wire,[],cq.Vector(0,2*(outer+1),0))
        footprint = cq.Workplane('XY').workplane(offset=z0).polyline(points).close().extrude(p.height).val()
        return footprint.intersect(roof)
    a,b,c,e,f,g = [at(x,z) for x,z in [(tip-1,z0-1),
        (tip-1,z+(tip-1-x)*p.blend_slope),(x,z),(end,end_z),
        (back+1,end_z),(back+1,z0-1)]]
    edge = cq.Edge
    handles = [at(x+lead,z+lead*p.blend_slope),at(end-p.return_length*0.24,end_z)]
    if p.closure in ('ledge','friction'):
        # Relax the approach to the back while retaining a horizontal tangent.
        lead = min(p.return_length*.23,(z-end_z)*.92/-p.blend_slope)
        h1,h2 = at(x+lead,z+lead*p.blend_slope),at(end-p.return_length*.36,end_z)
        # Retain the entry handles and start the approach to the flat end
        # earlier; the last three points share a height for a smooth join.
        h3 = h1*.3+h2*.6+e*.1
        h4 = h2*.6+e*.4
        handles = [c*.4+h1*.6,c*.1+h1*.6+h2*.3,
                   at(h3.x-p.return_length*.045,end_z),at(h4.x-p.return_length*.03,end_z)]
    wire = cq.Wire.assembleEdges([edge.makeLine(a,b),edge.makeLine(b,c),
        edge.makeBezier([c,*handles,e]),
        edge.makeLine(e,f),edge.makeLine(f,g),edge.makeLine(g,a)])
    roof = cq.Solid.extrudeLinear(wire,[],cq.Vector(0,2*(outer+1),0))
    footprint = cq.Workplane('XY').workplane(offset=z0).polyline(points).close().extrude(p.height).val()
    return footprint.intersect(roof)


def build_half(p=Spec()):
    w,d,h = p.cavity
    if p.split not in ('wave','angle'):
        raise ValueError('Split must be wave or angle')
    if min(w,d,h,p.shell,p.side_wall,p.end_wall,p.seam_gap,p.radius,p.pocket_depth,
           p.sleeve_height,p.return_length,p.return_wall,p.side_gap,p.head_gap) <= 0:
        raise ValueError('Invalid dimensions or clearances')
    if not (0 < p.seam_low < 0.5 and 0 < p.curve_handle < 0.5):
        raise ValueError('Invalid seam shape')
    if p.split == 'angle' and p.height*(1-2*p.seam_low) >= w:
        raise ValueError('Angletop needs room for flat lands at both ends of its 45° ramp')
    sleeve_end = p.sleeve_end
    low = p.height*p.seam_low-p.seam_gap/2
    mid = low+p.sleeve_height/2
    if p.closure not in ('magnetic','snap','ledge','friction'):
        raise ValueError('Closure must be magnetic, snap, ledge or friction')
    if p.side_wall-p.return_wall-p.side_gap < 0.7 or (p.closure == 'magnetic' and sleeve_end-p.pocket_depth < 0.7):
        raise ValueError('Too little backing behind a pocket or receiving sleeve')
    if p.closure == 'magnetic' and (p.sleeve_height/2-p.radius < 1 or d/2-p.radius < 1):
        raise ValueError('Increase sleeve height/depth or reduce the magnet diameter')
    if not (0.5 < p.blend_at < 1 and p.blend_point[1] > low+p.sleeve_height
            and p.return_length+p.side_gap < w/2):
        raise ValueError('Blend point must sit above the sleeve and stay on the low side of the seam')
    outside = (cq.Workplane('XY').box(w+2*p.end_wall,d+2*p.side_wall,p.height,centered=(True,True,False))
               .edges('|Z').fillet(p.corner_radius).edges('not |Z').chamfer(p.bevel).val())
    cavity = block(-w/2,w/2,-d/2,d/2,p.shell,p.height-p.shell)
    shell = outside.cut(cavity)
    half = shell.intersect(lower_tool(p))
    protrusion = wrap_tool(p,low-0.25)
    receiver = flip(wrap_tool(p,low-2,extra=p.side_gap,head_gap=p.head_gap),p)
    if p.closure in ('ledge','friction'):
        half = half.fuse(protrusion,tol=1e-6).cut(receiver,tol=1e-6)
    else:
        half = half.fuse(protrusion).cut(receiver)
    male_face = w/2+sleeve_end
    female_face = -(male_face+p.side_gap)
    if p.closure == 'snap':
        half = snap_closure(half,p,male_face,low)
    elif p.closure == 'friction':
        half = pill_detent(half,p,low)
    elif p.closure == 'ledge':
        x = ledge_center(p)
        high = p.seam_controls[0][1]
        half = half.cut(ledge_bore(p,x,low),ledge_bore(p,-x,high))
    else:
        for x,z in ((male_face,mid),(female_face,p.height-mid)):
            bore = cq.Solid.makeCylinder(p.radius,p.pocket_depth+0.05,
                                         cq.Vector(x+0.05,0,z),cq.Vector(-1,0,0))
            half = half.cut(bore)
    if p.spine_text.strip():
        cutter = spine_engraving(p)
        bb = cutter.BoundingBox()
        # Check for a full millimetre of backing, including near the receiver.
        backing = block(bb.xmin+.05001,bb.xmax+1,bb.ymin,bb.ymax,bb.zmin,bb.zmax)
        if backing.cut(half).Volume() > 1e-5:
            raise ValueError('Spine label must leave at least 1 mm of continuous wall behind it')
        half = half.cut(cutter)
    return half.clean()


def ledge_spec(*,spine_text='',cavity_height=89,cavity_width=64,cavity_depth=33):
    return Spec(closure='ledge',end_wall=10.9,sleeve_end_override=1.45,
                cavity_height=cavity_height,cavity_width=cavity_width,cavity_depth=cavity_depth,
                magnet_diameter=6.0,magnet_thickness=2.7,
                magnet_diameter_extra=0.12,magnet_depth_extra=0.05,spine_text=spine_text)


def friction_spec(*,spine_text='',cavity_height=89,cavity_width=64,cavity_depth=33):
    return replace(ledge_spec(spine_text=spine_text,cavity_height=cavity_height,
                             cavity_width=cavity_width,cavity_depth=cavity_depth),closure='friction',end_wall=3.8)


def pill_detent(half,p,low):
    """A long pill on each side rail, with corresponding sockets."""
    w,d,_ = p.cavity
    radius = 1.05
    half_length = 2.7
    socket_clearance = 0.12
    x,z = w/2-10,low+8
    y = d/2+p.return_wall+p.side_gap+p.rail_grip-radius
    if not (0 < p.rail_grip <= 0.35 and 0.22 < p.side_gap+p.rail_grip < radius
            and p.return_length > 14 and p.side_wall-p.return_wall-p.side_gap-p.rail_grip-socket_clearance >= 0.8):
        raise ValueError('Insufficient rail space or backing for the pill detent')

    def capsule(r):
        a,b = cq.Vector(x-half_length,y,z),cq.Vector(x+half_length,y,z)
        middle = cq.Solid.makeCylinder(r,2*half_length,a,cq.Vector(1,0,0))
        ends = [cq.Solid.makeSphere(r,v,angleDegrees1=-90) for v in (a,b)]
        return middle.fuse(*ends).clean()

    nub = capsule(radius)
    socket = capsule(radius+socket_clearance)
    return half.fuse(nub,nub.mirror('XZ')).cut(flip(socket,p),flip(socket.mirror('XZ'),p))


def ledge_center(p):
    strip = p.end_wall-p.sleeve_end-p.side_gap
    if strip/2-p.radius-p.magnet_lead_in < .95 or p.cavity[1]/2 < p.radius+p.magnet_lead_in+1:
        raise ValueError('Insufficient wall around the ledge magnet pocket mouth')
    return p.cavity[0]/2+p.end_wall-strip/2


def ledge_bore(p,x,z):
    """Vertical glue pocket with a 45° lead-in and three small crush ribs."""
    r,lead,depth = p.radius,p.magnet_lead_in,p.pocket_depth
    if not (0.2 <= lead < depth/2 and 0 < p.magnet_grip < 0.25 and p.magnet_diameter_extra > 0):
        raise ValueError('Invalid fit for ledge magnet')
    axis = cq.Vector(0,0,1)
    pocket = cq.Solid.makeCylinder(r,depth+0.02,cq.Vector(x,0,z-depth),axis)
    entry = cq.Solid.makeCone(r,r+lead+0.02,lead+0.02,cq.Vector(x,0,z-lead),axis)
    pocket = pocket.fuse(entry)
    rib_radius = 0.26
    rib_center = (p.magnet_diameter-p.magnet_grip)/2+rib_radius
    for i in range(3):
        angle = i*2*pi/3
        rx,ry = x+rib_center*cos(angle),rib_center*sin(angle)
        rib = cq.Solid.makeCylinder(rib_radius,depth-lead-0.25,cq.Vector(rx,ry,z-depth),axis)
        ramp = cq.Solid.makeCone(rib_radius,0,0.25,cq.Vector(rx,ry,z-lead-0.25),axis)
        pocket = pocket.cut(rib.fuse(ramp))
    return pocket


def snap_closure(half,p,x,low):
    """Twin identical halves: each has a flexible hook and an opposing detent."""
    w,d,_ = p.cavity
    a = p.snap_width/2
    slot = 1.4
    throw = p.side_gap+p.snap_engagement
    if not (a > 1 and a+slot+1 < d/2 and 0.8 < p.snap_arm < (p.end_wall-p.side_gap)/2-0.6
            and 0 < p.snap_engagement < 0.6 and p.sleeve_height > 12 and low > 8):
        raise ValueError('Snap dimensions leave insufficient space for the cantilever')

    def relief(x0,x1,y0,y1,z0):
        return (cq.Workplane(obj=block(x0,x1,y0,y1,z0,low+p.sleeve_height+1))
                .edges('|X').fillet(0.6).val())

    # Two through slots and an open back relieve the arm; the inside of the
    # finished case remains flush with the original card-clearance envelope.
    for y0,y1 in [(-a-slot,-a),(a,a+slot)]:
        half = half.cut(relief(w/2-0.1,x+throw+0.2,y0,y1,low-1.3))
    half = half.cut(relief(w/2-0.1,x-p.snap_arm,-a-slot/2,a+slot/2,low-0.6))

    def profile(points,width):
        ring = cq.Wire.makePolygon([cq.Vector(px,-width/2,z+low) for px,z in points],close=True)
        return cq.Solid.extrudeLinear(ring,[],(0,width,0))

    hook = profile([(x-0.1,6.8),(x,6.8),(x+throw,8.5),(x+throw,9.4),(x,12),(x-0.1,12)],p.snap_width-0.4)
    # Register the detent against the fully assembled hook, with lead-outs so
    # the halves can release by pulling rather than needing a separate button.
    detent = profile([(x+p.side_gap-0.1,6.0),(x+throw+0.25,8.0),(x+throw+0.25,10.1),
                      (x+p.side_gap-0.1,12.6)],p.snap_width+0.3)
    return half.fuse(hook).cut(flip(detent,p))


def spine_engraving(p):
    """Cut into the long, flat narrow face without reaching the sleeve recess."""
    text = p.spine_text.strip()
    if '\n' in text or '\r' in text or p.spine_text_size <= 0:
        raise ValueError('Spine label must be one line with a positive size')
    if not 0 < p.spine_text_depth <= p.end_wall-1:
        raise ValueError('Spine label must leave at least 1 mm of wall behind it')
    w,d,_ = p.cavity
    high = p.seam_controls[0][1]
    center = (p.bevel+high)/2
    # Local horizontal text advances along the case height, read bottom-to-top.
    outside = -w/2-p.end_wall
    plane = cq.Plane(origin=(outside-0.05,0,center),xDir=(0,0,1),normal=(-1,0,0))
    cutter = cq.Workplane(plane).text(text,p.spine_text_size,-p.spine_text_depth-0.05,
                    combine=False,font=p.spine_font,kind='bold').val()
    bb = cutter.BoundingBox()
    cutter = cutter.translate((0,-(bb.ymin+bb.ymax)/2,center-(bb.zmin+bb.zmax)/2))
    bb = cutter.BoundingBox()
    y_limit = d/2+p.side_wall-p.corner_radius-1
    if bb.zmin < p.bevel+1 or bb.zmax > high-1 or max(abs(bb.ymin),abs(bb.ymax)) > y_limit:
        raise ValueError('Spine label does not fit; shorten the text or reduce spine_text_size')
    return cutter


def export(dest: Path,p=Spec()):
    half = build_half(p)
    dest.mkdir(parents=True,exist_ok=True)
    names = {'snap':'snap-fit-half','magnetic':'universal-half','ledge':'ledge-magnet-half','friction':'friction-fit-half'}
    parts = [(names[p.closure],half)]
    if p.closure == 'magnetic':
        span = p.radius+2
        thick = (p.end_wall-p.side_gap)/2
        gauge = block(0,thick,-span,span,0,2*span).cut(
            cq.Solid.makeCylinder(p.radius,p.pocket_depth+0.05,
                                  cq.Vector(thick+0.05,0,span),cq.Vector(-1,0,0)))
        parts.append(('magnet-fit-gauge',gauge))
    elif p.closure == 'ledge':
        z = p.pocket_depth+1.8
        gauge = block(-5,5,-6,6,0,z).cut(ledge_bore(p,0,z))
        parts.append(('ledge-fit-gauge',gauge))
    for name,shape in parts:
        cq.exporters.export(shape,str(dest/f'{name}.stl'),tolerance=0.02,angularTolerance=0.08)
    cq.exporters.export(cq.Compound.makeCompound([half,flip(half,p)]),str(dest/'assembled.step'))


PRINT_VARIANTS = {
    'snap-fit': friction_spec,
    'vertical-magnet': Spec,
    'horizontal-magnet': ledge_spec,
}

# Finished cavity dimensions in millimetres (height, width, stack depth).
DECK_PRESETS = {
    'tcg-40-card': (94,69,28),
    'tcg-60-card': (94,69,40),
    'tcg-80-card': (94,69,54),
    'tcg-100-card': (94,69,66),
    'tcg-100-card-xl': (95,69,78),
}


def print_spec(variant, deck_size=None, *, spine_text='', split='wave'):
    spec = replace(PRINT_VARIANTS[variant](spine_text=spine_text),split=split)
    if deck_size is None:
        return spec  # Existing personal and render geometry.
    height,width,depth = DECK_PRESETS[deck_size]
    return replace(spec,cavity_height=height,cavity_width=width,cavity_depth=depth)


def export_print_stls(dest: Path, variant=None, *, deck_size=None, spine_text='', split='wave'):
    """Export only the printable halves, with no assembly or fit-gauge files."""
    import re

    label = spine_text.strip()
    slug = re.sub(r'[^\w-]+','-',label).strip('-_')
    if label and not slug:
        raise ValueError('Spine label needs a letter or number for the file suffix')
    suffix = f'-{slug}' if slug else ''
    sizes = (deck_size,) if deck_size is not None or label else DECK_PRESETS
    variants = PRINT_VARIANTS if variant is None else (variant,)
    tolerance, angle = (.006,.035) if label else (.02,.08)
    for size in sizes:
        folder = dest/size if size else dest
        folder.mkdir(parents=True,exist_ok=True)
        prefix = ('angletop-' if split == 'angle' else '')+(f'{size}-' if size else '')
        for name in variants:
            p = print_spec(name,size,spine_text=spine_text,split=split)
            cq.exporters.export(build_half(p),str(folder/f'{prefix}universal-half-{name}{suffix}.stl'),
                                tolerance=tolerance,angularTolerance=angle)


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path)
    parser.add_argument('--spine-text',default='',help='Optional single-line deboss on the long spine')
    parser.add_argument('--closure',choices=PRINT_VARIANTS,help='Export just one closure variant')
    parser.add_argument('--split',choices=('wave','angle'),default='wave',help='Choose the Wavetop or Angletop seam')
    parser.add_argument('--deck-size',choices=DECK_PRESETS,
                        help='Export just one public cavity preset (omitting it uses original personal dimensions for labelled exports)')
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    public_dir = 'stls-angletop' if args.split == 'angle' else 'stls'
    dest = args.out or root/('stls-personal' if args.spine_text.strip() else public_dir)
    if args.spine_text.strip() and any(dest.resolve().is_relative_to(root/name) for name in ('stls','stls-angletop')):
        parser.error('put labelled halves outside the public STL folders')
    export_print_stls(dest,args.closure,deck_size=args.deck_size,spine_text=args.spine_text,split=args.split)
