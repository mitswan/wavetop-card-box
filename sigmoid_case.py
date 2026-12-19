"""CadQuery card case V5: interchangeable halves with blended wraparound sleeves (mm)."""
from dataclasses import dataclass
from pathlib import Path

import cadquery as cq


@dataclass(frozen=True)
class Spec:
    # Actual measured cards/stack, without any fit clearance.
    card_height: float = 88
    card_width: float = 63
    stack_depth: float = 34
    card_clearance_per_face: float = 1.0  # added twice to each card dimension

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
    spine_text_size: float = 10.0
    spine_text_depth: float = 0.60
    spine_font: str = 'DejaVu Sans'

    @property
    def cavity(self):
        return tuple(v+2*self.card_clearance_per_face for v in (self.card_width,self.stack_depth,self.card_height))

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
        t = self.blend_at
        u = 1-t
        weights = (u**3,3*u*u*t,3*u*t*t,t**3)
        return tuple(sum(k*v for k,v in zip(weights,coords)) for coords in zip(*self.seam_controls))

    @property
    def return_length(self):
        return self.cavity[0]/2-self.blend_point[0]

    @property
    def blend_slope(self):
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
    """U section with a roof tangent to the main seam at both return tips."""
    w,d,_ = p.cavity
    inner,outer = d/2-extra,d/2+p.return_wall+extra
    end = w/2  # narrow-end plane of the card cavity
    tip = end-p.return_length-extra
    back = end+(p.end_wall-p.side_gap)/2+extra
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
    a,b,c,e,f,g = [at(x,z) for x,z in [(tip-1,z0-1),
        (tip-1,z+(tip-1-x)*p.blend_slope),(x,z),(end,end_z),
        (back+1,end_z),(back+1,z0-1)]]
    edge = cq.Edge
    wire = cq.Wire.assembleEdges([edge.makeLine(a,b),edge.makeLine(b,c),
        edge.makeBezier([c,at(x+lead,z+lead*p.blend_slope),at(end-p.return_length*0.24,end_z),e]),
        edge.makeLine(e,f),edge.makeLine(f,g),edge.makeLine(g,a)])
    roof = cq.Solid.extrudeLinear(wire,[],cq.Vector(0,2*(outer+1),0))
    footprint = cq.Workplane('XY').workplane(offset=z0).polyline(points).close().extrude(p.height).val()
    return footprint.intersect(roof)


def build_half(p=Spec()):
    w,d,h = p.cavity
    if min(w,d,h,p.shell,p.side_wall,p.end_wall,p.seam_gap,p.radius,p.pocket_depth,
           p.sleeve_height,p.return_length,p.return_wall,p.side_gap,p.head_gap) <= 0 or p.card_clearance_per_face < 0:
        raise ValueError('Invalid dimensions or clearances')
    if not (0 < p.seam_low < 0.5 and 0 < p.curve_handle < 0.5):
        raise ValueError('Invalid seam shape')
    sleeve_end = (p.end_wall-p.side_gap)/2
    low = p.height*p.seam_low-p.seam_gap/2
    mid = low+p.sleeve_height/2
    if min(sleeve_end-p.pocket_depth,p.side_wall-p.return_wall-p.side_gap) < 0.7:
        raise ValueError('Too little backing behind a pocket or receiving sleeve')
    if p.sleeve_height/2-p.radius < 1 or d/2-p.radius < 1:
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
    half = half.fuse(protrusion).cut(receiver)
    male_face = w/2+sleeve_end
    female_face = -(male_face+p.side_gap)
    for x,z in ((male_face,mid),(female_face,p.height-mid)):
        bore = cq.Solid.makeCylinder(p.radius,p.pocket_depth+0.05,
                                     cq.Vector(x+0.05,0,z),cq.Vector(-1,0,0))
        half = half.cut(bore)
    if p.spine_text.strip():
        half = half.cut(spine_engraving(p,low))
    return half.clean()


def spine_engraving(p,low):
    """Cut into the long, flat narrow face without reaching the sleeve recess."""
    text = p.spine_text.strip()
    if '\n' in text or '\r' in text or p.spine_text_size <= 0:
        raise ValueError('Spine label must be one line with a positive size')
    if not 0 < p.spine_text_depth <= p.end_wall-1:
        raise ValueError('Spine label must leave at least 1 mm of wall behind it')
    w,d,_ = p.cavity
    z_min = p.bevel+2
    z_max = p.height-low-p.sleeve_height-p.head_gap-2
    # Local horizontal text advances along the case height, read bottom-to-top.
    outside = -w/2-p.end_wall
    plane = cq.Plane(origin=(outside-0.05,0,(z_min+z_max)/2),xDir=(0,0,1),normal=(-1,0,0))
    cutter = cq.Workplane(plane).text(text,p.spine_text_size,-p.spine_text_depth-0.05,
                    combine=False,font=p.spine_font,kind='bold').val()
    bb = cutter.BoundingBox()
    y_limit = d/2+p.side_wall-p.corner_radius-1
    if bb.zmin < z_min or bb.zmax > z_max or max(abs(bb.ymin),abs(bb.ymax)) > y_limit:
        raise ValueError('Spine label does not fit; shorten the text or reduce spine_text_size')
    return cutter


def export(dest: Path,p=Spec()):
    half = build_half(p)
    dest.mkdir(parents=True,exist_ok=True)
    span = p.radius+2
    thick = (p.end_wall-p.side_gap)/2
    gauge = block(0,thick,-span,span,0,2*span).cut(
        cq.Solid.makeCylinder(p.radius,p.pocket_depth+0.05,
                              cq.Vector(thick+0.05,0,span),cq.Vector(-1,0,0)))
    for name,shape in [('universal-half',half),('magnet-fit-gauge',gauge)]:
        cq.exporters.export(shape,str(dest/f'{name}.stl'),tolerance=0.02,angularTolerance=0.08)
    cq.exporters.export(cq.Compound.makeCompound([half,flip(half,p)]),str(dest/'assembled.step'))


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path)
    parser.add_argument('--spine-text',default='',help='Optional single-line deboss on the long spine')
    args = parser.parse_args()
    if args.spine_text.strip() and args.out is None:
        parser.error('--spine-text requires --out to keep the default export blank')
    export(args.out or Path(__file__).resolve().parent/'exports',Spec(spine_text=args.spine_text))
