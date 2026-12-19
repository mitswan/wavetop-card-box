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

    def test_card_clearance_is_independent_of_case_joint_clearance(self):
        p = m.Spec()
        self.assertEqual((p.card_height,p.card_width,p.stack_depth),(88,63,34))
        self.assertEqual(p.card_clearance_per_face,1.0)
        self.assertEqual(p.cavity,(65,36,90))
        self.assertEqual(replace(p,card_clearance_per_face=0.5).cavity,(64,35,89))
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
        self.assertEqual(p.cavity,(65,36,90))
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
        p = replace(m.Spec(),card_height=96,card_width=69,stack_depth=40,magnet_diameter=8)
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
