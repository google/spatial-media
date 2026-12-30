"""
Unit tests for the spatialmedia CLI tool.

# Test inputs are generated with
ffmpeg -y -f lavfi -i testsrc -vf scale=320:240 -vcodec libx264 -t 0.05 data/testsrc_320x240_h264.mp4
ffmpeg -y -f lavfi -i testsrc -vf scale=320:240 -vcodec libvpx-vp9 -t 0.05 data/testsrc_320x240_vp9.mp4
ffmpeg -y -f lavfi -i testsrc -vf scale=32:24 -vcodec prores -t 0.05 data/testsrc_32x24_prores.mov

"""
import io
import struct
import unittest
import os

from spatialmedia.__main__ import main
from spatialmedia import metadata_utils

_OUTPUT_DIR = 'test_output'

def append_contents(contents):
    def append(x):
        contents = contents + x
    return append

class TestAdd(unittest.TestCase):

    def inject_metadata(self, args):
        self.assertIsNone(main(args))

        contents = []
        metadata_utils.parse_metadata(args[-1],
                                      lambda x: contents.append(x))
        try:
            os.remove(args[-1])
        except:
            return ''
        return '\n'.join(contents[2:])

    def test_inject_v1_equirect_mono(self):
        contents = self.inject_metadata(['-i',
                                         '--projection', 'equirectangular',
                                         'data/testsrc_320x240_h264.mp4',
                                         f'{_OUTPUT_DIR}/equirect_mono_v1.mp4'])

        self.assertFalse(contents.find('SV3D') >= 0)
        self.assertFalse(contents.find('PRHD') >= 0)
        self.assertFalse(contents.find('EQUI') >= 0)
        self.assertFalse(contents.find('ST3D') >= 0)
        self.assertTrue(contents.find("ProjectionType = equirectangular") > 0)

    def test_inject_v1_rectangular_left_right(self):
        contents = self.inject_metadata(['-i',
                                         '--stereo', 'left-right',
                                         '--projection', 'none',
                                         'data/testsrc_320x240_h264.mp4',
                                         f'{_OUTPUT_DIR}/rectangular_left_right_v1.mp4'])

        self.assertFalse(contents.find('SV3D') >= 0)
        self.assertFalse(contents.find('PRHD') >= 0)
        self.assertFalse(contents.find('EQUI') >= 0)
        self.assertFalse(contents.find('ST3D') >= 0)
        self.assertFalse(contents.find("ProjectionType = equirectangular") > 0)
        self.assertTrue(contents.find("ProjectionType = rectangular") > 0)
        self.assertTrue(contents.find("Spherical = false") > 0)

    def test_inject_v2_equirect_mono(self):
        contents = self.inject_metadata(['-i',
                                         '--v2', '--projection', 'equirectangular',
                                         'data/testsrc_320x240_h264.mp4',
                                         f'{_OUTPUT_DIR}/equirect_mono.mp4'])
        self.assertTrue(contents.find('SV3D') >= 0)
        self.assertTrue(contents.find('SVHD') >= 0)
        self.assertTrue(
            contents.find('Spherical Metadata Tool') >= 0)
        self.assertTrue(contents.find('PRHD') >= 0)
        self.assertTrue(contents.find('EQUI') >= 0)
        self.assertFalse(contents.find('ST3D') >= 0)
        self.assertTrue(contents.find('Bounds Top: 0') >= 0)
        self.assertTrue(contents.find('Bounds Bottom: 0') >= 0)
        self.assertTrue(contents.find('Bounds Left: 0') >= 0)
        self.assertTrue(contents.find('Bounds Right: 0') >= 0)

    def test_inject_v2_equirect_mono_with_bounds(self):
        contents = self.inject_metadata(['-i',
                                         '--v2',
                                         '--bounds', '0x1:-2:0x7FFFFFFF:32',
                                         '--projection', 'equirectangular',
                                         'data/testsrc_320x240_h264.mp4',
                                         f'{_OUTPUT_DIR}/equirect_mono.mp4'])
        self.assertTrue(contents.find('SV3D') >= 0)
        self.assertTrue(contents.find('SVHD') >= 0)
        self.assertTrue(
            contents.find('Spherical Metadata Tool') >= 0)
        self.assertTrue(contents.find('PRHD') >= 0)
        self.assertTrue(contents.find('EQUI') >= 0)
        self.assertFalse(contents.find('ST3D') >= 0)
        self.assertTrue(contents.find('Bounds Top: 1') >= 0)
        self.assertTrue(contents.find('Bounds Bottom: 0') >= 0)
        self.assertTrue(contents.find('Bounds Left: 2147483647') >= 0)
        self.assertTrue(contents.find('Bounds Right: 32') >= 0)

    def test_inject_v2_equirect_mono_vp9(self):
        contents = self.inject_metadata(['-i',
                                         '--v2', '--projection', 'equirectangular',
                                         'data/testsrc_320x240_vp9.mp4',
                                         f'{_OUTPUT_DIR}/equirect_mono_vp9.mp4'])

        self.assertTrue(contents.find('SV3D') >= 0)
        self.assertTrue(contents.find('SVHD') >= 0)
        self.assertTrue(
            contents.find('Spherical Metadata Tool') >= 0)
        self.assertTrue(contents.find('PRHD') >= 0)
        self.assertTrue(contents.find('EQUI') >= 0)
        self.assertFalse(contents.find('ST3D') >= 0)

    def test_inject_v2_equirect_mono_prores(self):
        contents = self.inject_metadata(['-i',
                                         '--v2', '--projection', 'equirectangular',
                                         'data/testsrc_32x24_prores.mov',
                                         f'{_OUTPUT_DIR}/equirect_mono_prores.mov'])
        self.assertTrue(contents.find('SV3D') >= 0)
        self.assertTrue(contents.find('SVHD') >= 0)
        self.assertTrue(
            contents.find('Spherical Metadata Tool') >= 0)
        self.assertTrue(contents.find('PRHD') >= 0)
        self.assertTrue(contents.find('EQUI') >= 0)
        self.assertFalse(contents.find('ST3D') >= 0)


    def test_inject_v2_rectangular_left_right(self):
        contents = self.inject_metadata(['-i',
                                         '--v2', '--stereo', 'left-right',
                                         '--projection', 'none',
                                         'data/testsrc_320x240_h264.mp4',
                                         f'{_OUTPUT_DIR}/rectangular_left_right.mp4'])
        self.assertFalse(contents.find('SV3D') >= 0)
        self.assertFalse(contents.find('PRHD') >= 0)
        self.assertFalse(contents.find('EQUI') >= 0)
        self.assertTrue(contents.find('ST3D') >= 0)
        self.assertTrue(contents.find('Stereo Mode: 2') >= 0)

    def test_inject_v2_rectangular_top_bottom(self):
        contents = self.inject_metadata(['-i',
                                         '--v2', '--stereo', 'top-bottom',
                                         '--projection', 'none',
                                         'data/testsrc_320x240_h264.mp4',
                                         f'{_OUTPUT_DIR}/rectangular_top_bottom.mp4'])

        self.assertFalse(contents.find('SV3D') >= 0)
        self.assertFalse(contents.find('PRHD') >= 0)
        self.assertFalse(contents.find('EQUI') >= 0)
        self.assertTrue(contents.find('ST3D') >= 0)
        self.assertTrue(contents.find('Stereo Mode: 1') >= 0)


class TestGenerateSphericalXml(unittest.TestCase):
    def test_default_projection_is_equirectangular(self):
        """Default projection must match the equirectangular comparison string."""
        xml = metadata_utils.generate_spherical_xml()
        self.assertIn('equirectangular', xml)
        self.assertIn('<GSpherical:Spherical>true</GSpherical:Spherical>', xml)

    def test_none_projection_is_not_spherical(self):
        xml = metadata_utils.generate_spherical_xml(projection='none')
        self.assertNotIn('equirectangular', xml)
        self.assertIn('<GSpherical:Spherical>false</GSpherical:Spherical>', xml)

class TestTruncatedBoxes(unittest.TestCase):
    """Regression tests for #328: truncated MP4s must not crash unpack."""

    def test_container_load_truncated_header(self):
        from spatialmedia.mpeg import container
        fh = io.BytesIO(b"\x00\x00")
        self.assertIsNone(container.load(fh, 0, 2))

    def test_box_load_truncated_header(self):
        from spatialmedia.mpeg import box
        fh = io.BytesIO(b"\x00\x00\x00")
        self.assertIsNone(box.load(fh, 0, 3))

    def test_box_load_truncated_largesize(self):
        from spatialmedia.mpeg import box
        data = struct.pack(">I", 1) + b"free" + b"\x00\x00\x00\x00"
        fh = io.BytesIO(data)
        self.assertIsNone(box.load(fh, 0, len(data)))

    def test_container_load_truncated_largesize(self):
        from spatialmedia.mpeg import container
        data = struct.pack(">I", 1) + b"moov" + b"\x00\x00\x00\x00"
        fh = io.BytesIO(data)
        self.assertIsNone(container.load(fh, 0, len(data)))

    def test_container_load_truncated_sound_sample_description(self):
        from spatialmedia.mpeg import container
        data = struct.pack(">I", 10) + b"mp4a" + b"\x00\x00"
        fh = io.BytesIO(data)
        self.assertIsNone(container.load(fh, 0, len(data)))

    def test_container_load_truncated_video_sample_description(self):
        from spatialmedia.mpeg import container
        data = struct.pack(">I", 10) + b"avc1" + b"\x00\x00"
        fh = io.BytesIO(data)
        self.assertIsNone(container.load(fh, 0, len(data)))

    def test_sa3d_load_truncated_header(self):
        from spatialmedia.mpeg import sa3d
        fh = io.BytesIO(b"\x00\x00")
        self.assertIsNone(sa3d.load(fh, 0, 2))

    def test_sv3d_load_truncated_header(self):
        from spatialmedia.mpeg import sv3d
        fh = io.BytesIO(b"\x00\x00")
        self.assertIsNone(sv3d.load(fh, 0, 2))

    def test_load_multiple_truncated_trailing_box(self):
        from spatialmedia.mpeg import container
        data = struct.pack(">I", 8) + b"free" + b"\x00\x00\x00\x00\x00"
        fh = io.BytesIO(data)
        loaded = container.load_multiple(fh, 0, len(data))
        self.assertEqual(len(loaded), 1)

    def test_load_multiple_exact_8_byte_boundary(self):
        from spatialmedia.mpeg import container
        data = struct.pack(">I", 8) + b"free"
        fh = io.BytesIO(data)
        loaded = container.load_multiple(fh, 0, len(data))
        self.assertEqual(len(loaded), 1)
        self.assertEqual(loaded[0].name, b"free")

    def test_box_load_valid_header(self):
        from spatialmedia.mpeg import box
        data = struct.pack(">I", 8) + b"free"
        fh = io.BytesIO(data)
        loaded = box.load(fh, 0, len(data))
        self.assertIsNotNone(loaded)
        self.assertEqual(loaded.name, b"free")


if __name__ == '__main__':
    try:
        os.mkdir('test_output')
    except:
        pass
    unittest.main()
