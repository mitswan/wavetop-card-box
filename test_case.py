import unittest
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

import cadquery as cq
import trimesh
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
import sigmoid_case as m


def common(a,b):
    return sum(s.Volume() for s in a.intersect(b).Solids())


class CaseTest(unittest.TestCase):
    def test_angletop_has_flat_lands_and_45_degree_faces(self):
        p = m.print_spec('horizontal-magnet','tcg-60-card',split='angle')
        w,d,_ = p.cavity
        low = p.height*p.seam_low-p.seam_gap/2
        drop = p.height*(1-2*p.seam_low)
        seam = m.lower_tool(p)
        sleeve = m.wrap_tool(p,low-.25)

        def at_roof(solid,x,y,z):
            self.assertTrue(solid.isInside(cq.Vector(x,y,z-.01)))
            self.assertFalse(solid.isInside(cq.Vector(x,y,z+.01)))

        for x in (-w/2,-12,0,12,w/2):
            at_roof(seam,x,0,low+min(drop,max(0,drop/2-x)))
        for x in (4,8,16,22):
            for side in (-1,1):
                at_roof(sleeve,x,side*(d/2+.6),low+max(p.sleeve_height,drop/2-x))

    def test_angletop_public_matrix_exports_and_mates(self):
        with TemporaryDirectory() as tmp:
            dest = Path(tmp)
            m.export_print_stls(dest,split='angle')
            expected = set()
            for size,(h,w,d) in m.DECK_PRESETS.items():
                for variant in m.PRINT_VARIANTS:
                    with self.subTest(size=size,variant=variant):
                        p = m.print_spec(variant,size,split='angle')
                        filename = dest/size/f'angletop-{size}-universal-half-{variant}.stl'
                        expected.add(filename)
                        part = m.build_half(p)
                        other = m.flip(part,p)
                        self.assertTrue(part.isValid())
                        self.assertEqual(len(part.Solids()),1)
                        deck = m.block(-w/2,w/2,-d/2,d/2,p.shell,p.shell+h)
                        self.assertAlmostEqual(common(part,deck)+common(other,deck),0,places=5)
                        self.assertAlmostEqual(common(part,other),0,places=5)
                        for lift in (3,12):
                            contacts = part.intersect(other.translate((0,0,lift))).Solids()
                            if variant == 'snap-fit' and lift == 3:
                                self.assertEqual({1 if s.Center().y>0 else -1 for s in contacts},{-1,1})
                                self.assertTrue(all(abs(s.Center().y)>d/2 for s in contacts))
                            else:
                                self.assertAlmostEqual(sum(s.Volume() for s in contacts),0,places=5)
                        mesh = trimesh.load_mesh(filename)
                        self.assertTrue(mesh.is_volume)
                        self.assertEqual(len(mesh.split()),1)
                        self.assertAlmostEqual(mesh.bounds[0,2],0,places=5)
            self.assertEqual(set(dest.rglob('*.stl')),expected)

    def test_snap_pills_reach_beyond_the_receiver_face(self):
        for size in (None,*m.DECK_PRESETS):
            with self.subTest(size=size):
                p = m.print_spec('snap-fit',size)
                part = m.build_half(p)
                w,d,_ = p.cavity
                z = p.seam_controls[-1][1]+8
                y = d/2+p.return_wall+p.side_gap+.24
                for side in (-1,1):
                    for offset in (-2.6,2.6):
                        self.assertTrue(part.isInside(cq.Vector(w/2-10+offset,side*y,z)))
                self.assertAlmostEqual(common(part,m.flip(part,p)),0,places=5)

    def test_public_presets_fit_and_export_all_three_universal_halves(self):
        with TemporaryDirectory() as tmp:
            dest = Path(tmp)
            m.export_print_stls(dest)
            sizes = {'tcg-40-card':(94,69,28),'tcg-60-card':(94,69,40),'tcg-80-card':(94,69,54),
                     'tcg-100-card':(94,69,66),'tcg-100-card-xl':(95,69,78)}
            self.assertEqual({p.name for p in dest.iterdir()},set(sizes))
            variants = ('snap-fit','vertical-magnet','horizontal-magnet')
            for size,(h,w,d) in sizes.items():
                self.assertEqual({p.name for p in (dest/size).iterdir()},
                                 {f'{size}-universal-half-{v}.stl' for v in variants})
                for variant in variants:
                    with self.subTest(size=size,variant=variant):
                        p = m.print_spec(variant,size)
                        self.assertEqual(p.cavity,(w,d,h))
                        part = m.build_half(p)
                        self.assertTrue(part.isValid())
                        self.assertEqual(len(part.Solids()),1)
                        other = m.flip(part,p)
                        deck = m.block(-w/2,w/2,-d/2,d/2,p.shell,p.shell+h)
                        self.assertAlmostEqual(common(part,deck)+common(other,deck),0,places=5)
                        self.assertAlmostEqual(common(part,other),0,places=5)
                        for lift in (3,12):
                            overlap = part.intersect(other.translate((0,0,lift))).Solids()
                            if variant == 'snap-fit' and lift == 3:
                                self.assertTrue(any(s.Center().y>d/2 for s in overlap))
                                self.assertTrue(any(s.Center().y < -d/2 for s in overlap))
                                self.assertTrue(all(abs(s.Center().y)>d/2 for s in overlap))
                            else:
                                self.assertAlmostEqual(sum(s.Volume() for s in overlap),0,places=5)
                        mesh = trimesh.load_mesh(dest/size/f'{size}-universal-half-{variant}.stl')
                        self.assertTrue(mesh.is_volume)
                        self.assertEqual(len(mesh.split()),1)
                        self.assertAlmostEqual(mesh.bounds[0,2],0,places=5)
                        self.assertAlmostEqual(mesh.extents[0],w+2*p.end_wall,places=4)
                        self.assertAlmostEqual(mesh.extents[1],d+2*p.side_wall,places=4)

    def test_side_click_and_magnet_share_a_thin_continuous_sleeve(self):
        p = m.friction_spec()
        part = m.build_half(p)
        self.assertTrue(part.isValid())
        self.assertEqual(len(part.Solids()),1)
        w,d,h = p.cavity
        self.assertEqual((w,d,h),(64,33,89))
        magnet = m.ledge_spec()
        self.assertLess(p.end_wall,4)
        self.assertLess(magnet.end_wall,11.3)
        self.assertEqual(p.sleeve_end,magnet.sleeve_end)
        self.assertAlmostEqual(part.BoundingBox().xlen,w+2*p.end_wall,places=5)
        self.assertAlmostEqual(common(part,m.block(-w/2,w/2,-d/2,d/2,p.shell,p.shell+h)),0,places=5)
        other = m.flip(part,p)
        self.assertAlmostEqual(common(part,other),0,places=5)
        for lift in (2,3,4):
            contact = part.intersect(other.translate((0,0,lift))).Solids()
            self.assertTrue(contact)
            self.assertTrue(any(s.Center().y>d/2 for s in contact))
            self.assertTrue(any(s.Center().y < -d/2 for s in contact))
            self.assertTrue(all(abs(s.Center().y)>d/2 for s in contact))
            face = d/2+p.return_wall+p.side_gap
            for overlap in contact:
                bb = overlap.BoundingBox()
                self.assertLessEqual(max(abs(bb.ymin),abs(bb.ymax))-face,p.rail_grip+1e-5)
        low = p.seam_controls[-1][1]
        axial = m.build_half(magnet)
        high = magnet.seam_controls[0][1]
        # No extra relief beside the pocket; the rear shelf is continuous.
        for y in (-9,9):
            self.assertTrue(axial.isInside(cq.Vector(-w/2-4,y,high-1)))
            self.assertTrue(axial.isInside(cq.Vector(-w/2-8,y,high-5)))
        self.assertTrue(axial.isInside(cq.Vector(-w/2-magnet.end_wall+.8,9,high-1)))
        for half in (part,axial):
            for y in (-d/2+1,0,d/2-1):
                self.assertTrue(half.isInside(cq.Vector(w/2+.65,y,low+2)))
                self.assertFalse(half.isInside(cq.Vector(w/2+2,y,low+2)))
        # Less than 0.002 mm of height change in the last 1 mm at the back.
        top = low+p.sleeve_height
        for spec in (p,magnet):
            lip = m.wrap_tool(spec,low-.25)
            section = lip.intersect(m.block(w/2-1.001,w/2-1,d/2+.6,d/2+.7,low-.5,top+1))
            self.assertLess(abs(section.BoundingBox().zmax-top),.002)
        self.assertAlmostEqual(common(part,other.translate((0,0,21))),0,places=5)

    def test_ledge_discs_face_each_other_in_line_with_opening(self):
        p = m.ledge_spec()
        self.assertEqual((p.magnet_diameter,p.magnet_thickness),(6.0,2.7))
        self.assertEqual(p.cavity,(64,33,89))
        a = m.build_half(p)
        b = m.flip(a,p)
        self.assertTrue(a.isValid())
        self.assertEqual(len(a.Solids()),1)
        for lift in (0,.3,2,10,30):
            self.assertAlmostEqual(common(a,b.translate((0,0,lift))),0,places=5)
        w,d,h = p.cavity
        self.assertAlmostEqual(common(a,m.block(-w/2,w/2,-d/2,d/2,p.shell,p.shell+h)),0,places=5)
        x = m.ledge_center(p)
        low = p.seam_controls[-1][1]
        self.assertFalse(a.isInside(cq.Vector(x,0,low-2.74)))
        self.assertTrue(a.isInside(cq.Vector(x,0,low-2.76)))
        # Lead-in clears the disc; the discrete rib just below grips it.
        self.assertFalse(a.isInside(cq.Vector(x+3.2,0,low-.06)))
        self.assertTrue(a.isInside(cq.Vector(x+2.98,0,low-1.30)))
        self.assertFalse(a.isInside(cq.Vector(x-2.98,0,low-1.30)))
        self.assertFalse(b.isInside(cq.Vector(x,0,low+p.seam_gap+2.74)))

    def test_snap_variant_seats_and_engages_without_magnets(self):
        p = replace(m.Spec(),closure='snap')
        a = m.build_half(p)
        b = m.flip(a,p)
        self.assertTrue(a.isValid())
        self.assertEqual(len(a.Solids()),1)
        self.assertAlmostEqual(common(a,b),0,places=5)
        self.assertGreater(common(a,b.translate((0,0,4))),0.05)
        self.assertAlmostEqual(common(a,b.translate((0,0,18))),0,places=5)
        w,d,h = p.cavity
        deck = m.block(-w/2,w/2,-d/2,d/2,p.shell,p.shell+h)
        self.assertAlmostEqual(common(a,deck),0,places=5)
        with TemporaryDirectory() as tmp:
            dest = Path(tmp)
            m.export(dest,p)
            mesh = trimesh.load_mesh(dest/'snap-fit-half.stl')
            self.assertTrue(mesh.is_volume)
            self.assertEqual(len(mesh.split()),1)
            self.assertFalse((dest/'magnet-fit-gauge.stl').exists())

    def test_spine_label_is_an_optional_blind_recess(self):
        p = m.Spec()
        plain = m.build_half(p)
        for text in ('TEXT', 'CARDS'):
            labeled = m.build_half(replace(p,spine_text=text))
            self.assertTrue(labeled.isValid())
            self.assertEqual(len(labeled.Solids()),1)
            removed = plain.cut(labeled)
            self.assertGreater(removed.Volume(),1)
            box = removed.BoundingBox()
            self.assertAlmostEqual(box.xmin,-p.cavity[0]/2-p.end_wall,places=5)
            self.assertAlmostEqual(box.xlen,0.6,places=5)
            self.assertAlmostEqual(common(labeled,m.flip(labeled,p)),0,places=5)
        with self.assertRaisesRegex(ValueError,'Spine label'):
            m.build_half(replace(p,spine_text='A label that is much too long to fit'))

    def test_spine_labels_share_size_and_visible_center(self):
        widths = {}
        for variant, spec in m.PRINT_VARIANTS.items():
            p = spec()
            blank = m.build_half(p)
            center = (p.bevel+p.seam_controls[0][1])/2
            for label in ('CARDS', 'DECK'):
                with self.subTest(variant=variant,label=label):
                    part = m.build_half(replace(p,spine_text=label))
                    self.assertTrue(part.isValid())
                    self.assertEqual(len(part.Solids()),1)
                    removed = blank.cut(part)
                    self.assertEqual(len(removed.Solids()),len(label))
                    bb = removed.BoundingBox()
                    self.assertAlmostEqual(bb.zlen,widths.setdefault(label,bb.zlen),places=5)
                    self.assertAlmostEqual((bb.zmin+bb.zmax)/2,center,places=5)
                    self.assertAlmostEqual((bb.ymin+bb.ymax)/2,0,places=5)
                    self.assertAlmostEqual(bb.xlen,p.spine_text_depth,places=5)
        self.assertGreater(widths['CARDS'],widths['DECK'])

    def test_cavity_dimensions_are_used_directly(self):
        p = m.Spec()
        self.assertEqual(p.cavity,(65,34,90))
        self.assertEqual(replace(p,cavity_height=89,cavity_width=64,cavity_depth=33).cavity,(64,33,89))
        self.assertEqual(replace(p,seam_gap=0.32,side_gap=0.30,head_gap=0.34).cavity,p.cavity)

    def test_looser_closed_fit(self):
        p = m.Spec()
        a = m.build_half(p)
        b = m.flip(a,p)
        distance = BRepExtrema_DistShapeShape(a.wrapped,b.wrapped).Value()
        self.assertGreaterEqual(distance,0.25)

    def test_interchangeable_halves_clear_deck_and_motion(self):
        p = m.Spec()
        half = m.build_half(p)
        other = m.flip(half,p)
        self.assertEqual(p.cavity,(65,34,90))
        w,d,h = p.cavity
        deck_space = cq.Solid.makeBox(w,d,h,cq.Vector(-w/2,-d/2,p.shell))
        for part in (half,other):
            self.assertTrue(part.isValid())
            self.assertEqual(len(part.Solids()),1)
            self.assertAlmostEqual(common(part,deck_space),0,places=5)
        for lift in (0,0.1,0.5,2,4,6,9,12,14,15,25,45,65):
            self.assertAlmostEqual(common(half,other.translate((0,0,lift))),0,places=5,msg=str(lift))

    def test_sleeve_wraps_both_corners(self):
        p = m.Spec()
        half = m.build_half(p)
        w,d,_ = p.cavity
        low = p.height*p.seam_low-p.seam_gap/2
        for y in (-d/2+1,0,d/2-1):
            # Take a section behind the vertical magnet pocket.
            self.assertTrue(half.isInside(cq.Vector(w/2+0.5,y,low+7)))
        for y in (-d/2-p.return_wall/2,d/2+p.return_wall/2):
            self.assertTrue(half.isInside(cq.Vector(w/2-p.return_length*0.8,y,low+8)))
        self.assertFalse(half.isInside(cq.Vector(w/2+2.2,d/2+2.2,low+7)))

    def test_sleeve_blends_tangentially_into_seam(self):
        p = m.Spec()
        half = m.build_half(p)
        w,d,_ = p.cavity
        self.assertGreater(p.return_length,25)
        x = p.blend_point[0]
        def top(pos,offset):
            return half.intersect(m.block(pos-0.0005,pos+0.0005,d/2+offset-0.04,d/2+offset+0.04,0,p.height)).BoundingBox().zmax
        def rise(delta):
            return top(x+delta,0.65)-top(x+delta,2.6)
        self.assertAlmostEqual(rise(-0.1),0,places=4)
        self.assertLess(abs(rise(0.1)),0.005)
        self.assertGreater(rise(5),0.25)
        self.assertGreater(rise(20),5.0)

    def test_vertical_magnets_face_and_align(self):
        p = m.Spec()
        half = m.build_half(p)
        def get_bores(shape):
            return sorted([f for f in shape.Faces() if f.geomType() == 'CYLINDER'
                           and abs(f._geomAdaptor().Cylinder().Radius()-5.125)<1e-5],key=lambda f:f.Center().x)
        a,b = get_bores(half),get_bores(m.flip(half,p))
        self.assertEqual((len(a),len(b)),(2,2))
        for f,g in zip(a,b):
            bb = f.BoundingBox()
            self.assertAlmostEqual(bb.xlen,2.15,places=5)
            self.assertAlmostEqual(bb.ylen,10.25,places=5)
            self.assertAlmostEqual(bb.zlen,10.25,places=5)
            self.assertAlmostEqual(f.Center().z,g.Center().z,places=5)
            self.assertAlmostEqual(f.Center().y,g.Center().y,places=5)
            self.assertAlmostEqual(max(bb.xmin,g.BoundingBox().xmin)-min(bb.xmax,g.BoundingBox().xmax),
                                   p.side_gap,places=5)

    def test_edit_and_export(self):
        p = replace(m.Spec(),cavity_height=98,cavity_width=71,cavity_depth=42,magnet_diameter=8)
        half = m.build_half(p)
        self.assertTrue(half.isValid())
        self.assertAlmostEqual(common(half,m.flip(half,p)),0,places=5)
        with TemporaryDirectory() as tmp:
            dest = Path(tmp)
            m.export(dest)
            for name in ('universal-half','magnet-fit-gauge'):
                mesh = trimesh.load_mesh(dest/f'{name}.stl')
                self.assertTrue(mesh.is_watertight and mesh.is_winding_consistent)
                self.assertGreater(mesh.volume,0)
                self.assertEqual(len(mesh.split()),1)
                self.assertAlmostEqual(mesh.bounds[0,2],0,places=5)
            result = cq.importers.importStep(str(dest/'assembled.step')).solids().vals()
            self.assertEqual(len(result),2)
            self.assertTrue(all(s.isValid() for s in result))
            self.assertAlmostEqual(result[0].Volume(),result[1].Volume(),places=3)
