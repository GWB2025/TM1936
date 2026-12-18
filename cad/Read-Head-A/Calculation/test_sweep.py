"""Cross-check the work and projected contact geometry."""
import unittest

import numpy as np
from sweep import Reader, trapezoid


class ReaderTest(unittest.TestCase):
    def test_axis(self):
        model = Reader()
        self.assertAlmostEqual(model.k, 8.59375)
        force = model.k * 0.30
        data = model.sweep([0, 15], .2)
        self.assertAlmostEqual(data['deflection'][0], .30)
        self.assertAlmostEqual(data['torque'][0], .2 * 20.2 * 2 * force)
        self.assertAlmostEqual(data['torque'][1], 0)
        self.assertAlmostEqual(data['deflection'][1], 0)

    def test_energy(self):
        model = Reader()
        a = np.linspace(0, 15, 15001)
        data = model.sweep(a, 0)
        self.assertAlmostEqual(trapezoid(data['torque'], np.radians(a)),
                               model.k * .30**2, places=3)

    def test_face(self):
        model = Reader()
        a = np.linspace(0, 6, 61)
        data = model.sweep(a, .2)
        np.testing.assert_allclose(data['deflection'],
                                   21.4/np.cos(np.radians(a)) - 21.1,
                                   atol=1e-9)


if __name__ == '__main__':
    unittest.main()
