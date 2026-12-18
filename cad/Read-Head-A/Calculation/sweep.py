"""Two axial springs against cylindrical flag ends. Units mm, mN, µN m."""
from dataclasses import dataclass

import numpy as np

try:
    from numpy import trapezoid
except ImportError:  # NumPy 1.26
    from numpy import trapz as trapezoid


@dataclass
class Reader:
    x0: float = 21.10
    r: float = 1.20
    z: float = 1.50
    w: float = 2.50
    t: float = .080
    length: float = 16.0
    e: float = 110000.

    @property
    def k(self):
        return 1e3 * self.e * self.w * self.t**3 / (4 * self.length**3)

    def surface(self, x, s, c, length, radius):
        """Nearest displacement from the circular face to the probe centre."""
        ac = x * c - length
        assert np.min(ac) >= 0
        d = np.hypot(x * s, self.z)
        outside = np.maximum(0., (d - radius) / d)
        lateral = -x * s * outside
        dx = ac * c - lateral * s
        dy = ac * s + lateral * c
        dz = self.z * outside
        return np.array([dx, dy, dz])

    def sweep(self, degrees, mu):
        a = np.radians(degrees)
        s, c = np.sin(a), np.cos(a)

        def get_normal(x):
            bush = self.surface(x, s, c, 20, 3.6)
            pad = self.surface(x, s, c, 20.2, 3)
            on_pad = (pad**2).sum(0) < (bush**2).sum(0)
            return np.where(on_pad, pad, bush), on_pad

        lo, hi = np.full_like(a, self.x0), np.full_like(a, 23.)
        for _ in range(48):
            mid = .5 * (lo + hi)
            vector, _ = get_normal(mid)
            clash = (vector**2).sum(0) < self.r**2
            lo = np.where(clash, mid, lo)
            hi = np.where(clash, hi, mid)
        x = lo
        displacement = x - self.x0
        vector, on_pad = get_normal(x)
        nx, ny, nz = vector / np.linalg.norm(vector, axis=0)
        px, py = x - nx*self.r, -ny*self.r
        vx = -x * ny / nx
        speed = np.hypot(py-vx, px)
        tx, ty = (py-vx) / speed, -px / speed
        normal = displacement * self.k / (nx + mu * tx)
        torque = 2 * normal * (py * (nx + mu * tx) - px * (ny + mu * ty))
        np.testing.assert_allclose(torque, 2*(
            displacement*self.k*vx + mu*normal*speed), atol=1e-9)
        return dict(deflection=displacement, force=displacement*self.k,
                    torque=torque, normal=normal, pad=on_pad, nx=nx)


if __name__ == '__main__':
    a = np.linspace(0, 15, 150001)
    for x0 in [21.1, 21., 21.2]:
        model = Reader(x0=x0)
        print('x0', x0, 'k', model.k)
        for mu in (0., .2, .4):
            d = model.sweep(a, mu)
            t = d['torque']
            print('mu', mu, 'initial angle', a[d['deflection']>0].max(),
                  'pad', a[d['pad'] & (d['deflection']>0)].max(),
                  'torque peak', t.max(), 'at', a[t.argmax()],
                  'peak deflection', d['deflection'].max(),
                  'at', a[d['deflection'].argmax()],
                  'seated torque', t[0],
                  'µJ', trapezoid(t, np.radians(a)),
                  'max force', d['force'].max(),
                  'peak normal', d['normal'].max())
            corners = np.where(np.diff(d['pad']))[0]
            for j in corners:
                print('corner', a[j], 'torque', t[j], t[j+1])
