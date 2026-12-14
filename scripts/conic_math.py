"""Exact conic-section geometry for a right double cone cut by a plane.

MATH-001 support module. Pure mathematics: no CAD, no files, no printer.

Conventions
-----------
* Millimetres, right-handed, cone axis = +Z, apex at the origin.
* Cone half-angle ``alpha`` measured between the axis and the cone surface.
* Cutting plane written ``n . p = d`` with ``|n| = 1`` and ``d > 0`` so the
  plane never contains the apex (a degenerate "point" section).
* ``beta`` is the angle between the cutting plane and the cone axis, so the
  plane normal makes ``90 - beta`` with the axis: ``n = (cos beta, 0, sin beta)``.
* Classification then follows the textbook rule: ``beta = 90`` circle,
  ``alpha < beta < 90`` ellipse, ``beta = alpha`` parabola, ``beta < alpha``
  hyperbola. Eccentricity is ``e = cos(beta) / cos(alpha)``.

The quadratic form in plane coordinates ``(u, v)`` is

    q(u, v) = A u^2 + 2 B u v + C v^2 + 2 D u + 2 E v + F = 0

where ``q(p) = p_x^2 + p_y^2 - tan(alpha)^2 p_z^2`` evaluated at
``p = d n + u e1 + v e2``. Every derived parameter below comes from that
matrix, not from a hard-coded table.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Literal, Sequence

import numpy as np

ConicKind = Literal["circle", "ellipse", "parabola", "hyperbola"]

CLASS_TOL = 1e-9
GEOM_TOL = 1e-7


# --------------------------------------------------------------------------- #
# Parameters
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class DoubleCone:
    """Right circular double cone, apex at origin, axis +Z."""

    half_angle_deg: float = 30.0
    nappe_height_mm: float = 60.0

    def __post_init__(self) -> None:
        if not 1.0 <= self.half_angle_deg <= 60.0:
            raise ValueError("half_angle_deg must be within [1, 60]")
        if not 1.0 <= self.nappe_height_mm <= 500.0:
            raise ValueError("nappe_height_mm must be within [1, 500]")

    @property
    def alpha(self) -> float:
        return math.radians(self.half_angle_deg)

    @property
    def slope(self) -> float:
        """tan(alpha): radius per unit height."""
        return math.tan(self.alpha)

    @property
    def base_radius_mm(self) -> float:
        return self.nappe_height_mm * self.slope

    def residual(self, p: Sequence[float]) -> float:
        """0 on the cone surface; positive outside, negative inside (radius side)."""
        x, y, z = p
        return x * x + y * y - (self.slope * z) ** 2

    def radius_at(self, z: float) -> float:
        return abs(z) * self.slope

    def inside_height(self, p: Sequence[float], tol: float = 1e-9) -> bool:
        return abs(float(p[2])) <= self.nappe_height_mm + tol


@dataclass(frozen=True)
class CuttingPlane:
    """Plane ``n . p = d``; ``beta`` is the angle to the cone axis in degrees."""

    beta_deg: float
    offset_mm: float

    def __post_init__(self) -> None:
        if not 0.0 < self.beta_deg <= 90.0:
            raise ValueError("beta_deg must be within (0, 90]")
        if not (math.isfinite(self.offset_mm) and self.offset_mm > 0.0):
            raise ValueError("offset_mm must be a positive finite distance")

    @property
    def beta(self) -> float:
        return math.radians(self.beta_deg)

    @property
    def normal(self) -> np.ndarray:
        return np.array([math.cos(self.beta), 0.0, math.sin(self.beta)])

    @property
    def label(self) -> str:
        """Human label used on the printed card, e.g. '60'."""
        return f"{self.beta_deg:.0f}"

    def residual(self, p: Sequence[float]) -> float:
        return float(np.dot(self.normal, p) - self.offset_mm)


# --------------------------------------------------------------------------- #
# Analytic conic
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class ConicSection:
    """Quadratic form of the section expressed in the plane's own coordinates."""

    cone: DoubleCone
    plane: CuttingPlane
    e1: np.ndarray
    e2: np.ndarray
    coeffs: tuple[float, float, float, float, float, float]
    kind: ConicKind
    eccentricity: float
    center_uv: np.ndarray
    semi_axes_uv: tuple[float, float]
    axis_direction_uv: np.ndarray
    axes_rotation_rad: float
    focal_parameter_p: float  # parabola only, else 0.0
    vertex_uv: np.ndarray  # parabola vertex, else center
    degenerate: bool = False

    # -- construction ------------------------------------------------------- #
    @classmethod
    def build(cls, cone: DoubleCone, plane: CuttingPlane) -> "ConicSection":
        n = plane.normal
        # Any vector orthogonal to the axis-normal plane; +X unless n is +X.
        helper = np.array([0.0, 1.0, 0.0]) if abs(n[1]) < 0.5 else np.array([1.0, 0.0, 0.0])
        e1 = np.cross(helper, n)
        if np.linalg.norm(e1) < 1e-12:
            e1 = np.cross(np.array([0.0, 0.0, 1.0]), n)
        e1 = e1 / np.linalg.norm(e1)
        e2 = np.cross(n, e1)
        e2 = e2 / np.linalg.norm(e2)

        k = cone.slope
        M = np.diag([1.0, 1.0, -k * k])
        p0 = plane.offset_mm * n
        A = float(e1 @ M @ e1)
        B = float(e1 @ M @ e2)
        C = float(e2 @ M @ e2)
        D = float(p0 @ M @ e1)
        E = float(p0 @ M @ e2)
        F = float(p0 @ M @ p0)

        scale = max(abs(A), abs(B), abs(C), abs(F), 1.0)
        det = A * C - B * B

        # Physics-first classification from plane/axis angle, then a numeric
        # cross-check: the matrix discriminant must agree with it.
        expected = cls._kind_from_angles(cone.half_angle_deg, plane.beta_deg)
        numeric_kind = cls._kind_from_matrix(A, B, C, det, scale)
        if expected != numeric_kind:
            raise ValueError(
                f"classification disagreement for beta={plane.beta_deg:.3f}: "
                f"angles say {expected}, quadratic form says {numeric_kind}"
            )

        eccentricity = math.cos(plane.beta) / math.cos(cone.alpha)

        if expected in ("circle", "ellipse", "hyperbola"):
            center = np.linalg.solve(np.array([[A, B], [B, C]]), np.array([-D, -E]))
            F0 = float(np.array([D, E]) @ center + F)
            lam, vecs = np.linalg.eigh(np.array([[A, B], [B, C]]))
            # lambda_i * X_i^2 = -F0 in the eigenbasis
            quad = -F0 / lam
            if expected == "hyperbola":
                if quad[0] * quad[1] >= 0:
                    raise ValueError("degenerate hyperbola: both quadratic axes share a sign")
                transverse = int(np.argmax(quad))
                other = 1 - transverse
                semi = (float(np.sqrt(quad[transverse])), float(np.sqrt(-quad[other])))
                vecs = vecs[:, [transverse, other]]
            else:
                if np.any(quad <= 0):
                    raise ValueError("section is empty or imaginary for these parameters")
                semi = np.sqrt(quad)
                order = np.argsort(-semi)
                semi = (float(semi[order[0]]), float(semi[order[1]]))
                vecs = vecs[:, order]
            theta = math.atan2(vecs[1, 0], vecs[0, 0])
            return cls(
                cone=cone,
                plane=plane,
                e1=e1,
                e2=e2,
                coeffs=(A, B, C, D, E, F),
                kind=expected,
                eccentricity=eccentricity,
                center_uv=center,
                semi_axes_uv=semi,
                axis_direction_uv=np.array([math.cos(theta), math.sin(theta)]),
                axes_rotation_rad=theta,
                focal_parameter_p=0.0,
                vertex_uv=center,
            )

        # Parabola: rotate to remove the cross term, then complete the square.
        theta = 0.5 * math.atan2(2 * B, A - C)
        c, s = math.cos(theta), math.sin(theta)
        Ap = A * c * c + 2 * B * c * s + C * s * s
        Cp = A * s * s - 2 * B * s * c + C * c * c
        Dp = D * c + E * s
        Ep = -D * s + E * c
        zero_on_x = abs(Cp) <= abs(Ap)  # surviving square is A'X^2 -> axis along Y
        if zero_on_x:
            major, linear = Ap, Ep
        else:
            major, linear = Cp, -Dp
        if abs(major) < 1e-12 or abs(linear) < 1e-12:
            raise ValueError("degenerate parabola: plane passes through the apex")
        # canonical (X, Y) frame: major * s^2 + 2 * linear * t + (F - D'^2/A') = 0
        constant = F - (Dp * Dp / Ap if zero_on_x else Ep * Ep / Cp)
        if zero_on_x:  # A'X^2 + 2E'Y + (F - D'^2/A') = 0 -> axis along Y
            x_v = -Dp / Ap
            y_v = -constant / (2 * Ep)
            p = -Ep / (2 * Ap)
            axis_canonical = np.array([0.0, 1.0])
        else:  # C'Y^2 + 2D'X + (F - E'^2/C') = 0 -> axis along X
            y_v = -Ep / Cp
            x_v = -constant / (2 * Dp)
            p = -Dp / (2 * Cp)
            axis_canonical = np.array([1.0, 0.0])
        rot = np.array([[c, -s], [s, c]])
        return cls(
            cone=cone,
            plane=plane,
            e1=e1,
            e2=e2,
            coeffs=(A, B, C, D, E, F),
            kind="parabola",
            eccentricity=eccentricity,
            center_uv=np.zeros(2),
            semi_axes_uv=(0.0, 0.0),
            axis_direction_uv=rot @ axis_canonical,
            axes_rotation_rad=theta,
            focal_parameter_p=float(abs(p)),
            vertex_uv=rot @ np.array([x_v, y_v]),
        )

    @staticmethod
    def _kind_from_angles(half_angle_deg: float, beta_deg: float) -> ConicKind:
        if abs(beta_deg - 90.0) < 1e-9:
            return "circle"
        if abs(beta_deg - half_angle_deg) < 1e-9:
            return "parabola"
        return "ellipse" if beta_deg > half_angle_deg else "hyperbola"

    @staticmethod
    def _kind_from_matrix(A: float, B: float, C: float, det: float, scale: float) -> ConicKind:
        if abs(det) <= CLASS_TOL * scale:
            return "parabola"
        if det < 0:
            return "hyperbola"
        # det > 0: ellipse or circle (equal quadratic axes, no cross term)
        if abs(A - C) <= CLASS_TOL * scale and abs(B) <= CLASS_TOL * scale:
            return "circle"
        return "ellipse"

    # -- coordinates -------------------------------------------------------- #
    def to_3d(self, u: float, v: float) -> np.ndarray:
        return self.plane.offset_mm * self.plane.normal + u * self.e1 + v * self.e2

    def to_plane_coords(self, p: Sequence[float]) -> np.ndarray:
        rel = np.asarray(p, dtype=float) - self.plane.offset_mm * self.plane.normal
        return np.array([rel @ self.e1, rel @ self.e2])

    def residual(self, u: float, v: float) -> float:
        A, B, C, D, E, F = self.coeffs
        return A * u * u + 2 * B * u * v + C * v * v + 2 * D * u + 2 * E * v + F

    # -- canonical parameters ----------------------------------------------- #
    @property
    def semi_major_mm(self) -> float:
        return self.semi_axes_uv[0]

    @property
    def semi_minor_mm(self) -> float:
        return self.semi_axes_uv[1]

    @property
    def focal_distance_mm(self) -> float:
        if self.kind == "circle":
            return 0.0
        if self.kind == "ellipse":
            a, b = self.semi_axes_uv
            return math.sqrt(max(a * a - b * b, 0.0))
        if self.kind == "hyperbola":
            a, b = self.semi_axes_uv
            return math.sqrt(a * a + b * b)
        raise ValueError("a parabola has one focus; use focus_uv")

    def focus_uv(self) -> np.ndarray:
        """Single focus for a parabola, in plane coordinates."""
        if self.kind != "parabola":
            raise ValueError("use foci_uv() for central conics")
        d = self.axis_direction_uv
        return self.vertex_uv + self.focal_parameter_p * d

    def directrix_point_uv(self) -> np.ndarray:
        if self.kind != "parabola":
            raise ValueError("directrix only defined for a parabola")
        d = self.axis_direction_uv
        return self.vertex_uv - self.focal_parameter_p * d

    def foci_uv(self) -> tuple[np.ndarray, np.ndarray]:
        if self.kind not in ("ellipse", "hyperbola", "circle"):
            raise ValueError("a parabola has one focus")
        c = self.focal_distance_mm * self.axis_direction_uv
        return self.center_uv + c, self.center_uv - c

    # -- sampling ----------------------------------------------------------- #
    def points_uv(self, samples: int = 256, span: float | None = None) -> list[np.ndarray]:
        """Evenly parameterised points on the curve in plane coordinates.

        ``span`` limits the parameter range (used to clip to a finite cone);
        ``None`` returns the full analytic curve.
        """
        if samples < 8:
            raise ValueError("samples must be >= 8")
        if self.kind in ("circle", "ellipse"):
            t = np.linspace(0.0, 2 * math.pi, samples, endpoint=False)
            a, b = self.semi_axes_uv
            X = a * np.cos(t)
            Y = b * np.sin(t)
        elif self.kind == "hyperbola":
            a, b = self.semi_axes_uv
            limit = span if span is not None else _asinh(4.0)
            t = np.linspace(-limit, limit, samples)
            X = a * np.cosh(t)
            Y = b * np.sinh(t)
            return [
                self._rotate_back(np.column_stack([X, Y])),
                self._rotate_back(np.column_stack([-X, Y])),
            ]
        else:  # parabola: sample around the vertex in the canonical frame
            p = self.focal_parameter_p
            limit = span if span is not None else 4.0 * abs(p)
            s_par = np.linspace(-limit, limit, samples)
            c, s = math.cos(self.axes_rotation_rad), math.sin(self.axes_rotation_rad)
            x_v, y_v = np.array([[c, s], [-s, c]]) @ self.vertex_uv  # canonical vertex
            X = x_v + s_par
            Y = y_v + s_par * s_par / (4.0 * p)
            return [self._rotate_back(np.column_stack([X, Y]))]
        return [self._rotate_back(np.column_stack([X, Y]))]

    def _rotate_back(self, XY: np.ndarray) -> np.ndarray:
        c, s = math.cos(self.axes_rotation_rad), math.sin(self.axes_rotation_rad)
        if self.kind == "parabola":
            # rotation chosen so that the quadratic axes are the X/Y axes of XY
            return np.column_stack([XY[:, 0] * c - XY[:, 1] * s, XY[:, 0] * s + XY[:, 1] * c]) + self.center_uv
        return np.column_stack([XY[:, 0] * c - XY[:, 1] * s, XY[:, 0] * s + XY[:, 1] * c]) + self.center_uv


def _asinh(x: float) -> float:
    return math.log(x + math.sqrt(x * x + 1.0))


# --------------------------------------------------------------------------- #
# Clipping to the finite cone
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class Branch:
    """One connected piece of the section lying inside the finite cone.

    ``uv`` points are ordered along the curve. ``closed`` is True when the
    curve returns to its start inside the cone (circle/ellipse). ``ends_on_face``
    marks which ends are cut off by a nappe end face at ``|z| = nappe_height``.
    """

    uv: np.ndarray
    closed: bool
    ends_on_face: tuple[bool, bool]

    def __len__(self) -> int:
        return len(self.uv)


def clip_to_cone(conic: ConicSection, samples: int = 1440) -> list[Branch]:
    """Clip the analytic section to the finite cone, sampling the curve densely.

    Points are computed analytically, then retained where the cone physically
    exists. A hyperbola therefore yields one branch per nappe, and a parabola
    is cut off at the nappe end face.
    """
    cone = conic.cone
    limit = None
    if conic.kind == "hyperbola":
        limit = _asinh(7.0)
    elif conic.kind == "parabola":
        limit = 10.0 * abs(conic.focal_parameter_p)

    branches: list[Branch] = []
    for curve in conic.points_uv(samples=samples, span=limit):
        inside = np.array([cone.inside_height(conic.to_3d(u, v)) for u, v in curve])
        for run in _contiguous_runs(inside, closed=conic.kind in ("circle", "ellipse")):
            if len(run) < 8:
                continue
            pts = curve[run]
            closed = conic.kind in ("circle", "ellipse") and len(run) == len(curve)
            # A run bounded by an out-of-cone sample is cut off by a nappe end
            # face; a run bounded by the sample array end is the analytic limit
            # of the sampling window, not a physical edge.
            on_face = (False, False) if closed else (run[0] > 0, run[-1] < len(curve) - 1)
            branches.append(Branch(uv=pts, closed=closed, ends_on_face=on_face))
    branches.sort(key=lambda b: -len(b.uv))
    return branches


def _contiguous_runs(mask: np.ndarray, closed: bool) -> list[np.ndarray]:
    if mask.all():
        return [np.arange(len(mask))]
    if not mask.any():
        return []
    indices = np.arange(len(mask))
    if closed:
        shift = int(np.argmax(~mask))
        mask = np.roll(mask, -shift)
        indices = np.roll(indices, -shift)
    runs: list[np.ndarray] = []
    current: list[int] = []
    for i, keep in zip(indices, mask):
        if keep:
            current.append(int(i))
        elif current:
            runs.append(np.array(current))
            current = []
    if current:
        runs.append(np.array(current))
    return runs


# --------------------------------------------------------------------------- #
# Offset selection
# --------------------------------------------------------------------------- #
def max_offset_for_cone(cone: DoubleCone, beta_deg: float) -> float:
    """Largest plane offset that still touches the finite cone.

    ``n . p`` is linear, so its maximum over the cone is attained on a rim
    circle: ``d_max = H * (tan(alpha) * cos(beta) + |sin(beta)|)``.
    """
    beta = math.radians(beta_deg)
    return cone.nappe_height_mm * (cone.slope * math.cos(beta) + abs(math.sin(beta)))


def section_for_card(
    cone: DoubleCone,
    beta_deg: float,
    z_fraction: float = 0.92,
) -> ConicSection:
    """Place the cutting plane so the section is complete and readable.

    Closed sections (circle/ellipse) are bisected onto the largest offset that
    keeps the whole curve inside ``z_fraction * nappe_height`` so no end-face
    truncation surprises the learner. A hyperbola is bisected onto the largest
    offset that still shows a real piece of *both* branches, which is what the
    double cone exists to demonstrate. A parabola always runs out of the nappe,
    so a fixed fraction of the reachable offset is used.
    """
    if not 0.5 <= z_fraction < 1.0:
        raise ValueError("z_fraction must be within [0.5, 1.0)")
    d_max = max_offset_for_cone(cone, beta_deg)
    if d_max <= 0:
        raise ValueError("no cutting plane touches this cone for the given angle")
    kind = ConicSection._kind_from_angles(cone.half_angle_deg, beta_deg)
    limit = z_fraction * cone.nappe_height_mm

    def branches_at(offset: float) -> tuple[ConicSection, list[Branch]]:
        section = ConicSection.build(cone, CuttingPlane(beta_deg, offset))
        return section, clip_to_cone(section, samples=720)

    # A parabola must run out of the nappe end face; 40 % of the reachable
    # offset puts the vertex low enough to show a wide, open arc.
    if kind == "parabola":
        section, branches = branches_at(0.40 * d_max)
        if len(branches) != 1 or branches[0].closed:
            raise ValueError("parabola did not leave the nappe; check cone parameters")
        return section

    if kind in ("circle", "ellipse"):
        def closed_and_inside(offset: float) -> bool:
            section, branches = branches_at(offset)
            if len(branches) != 1 or not branches[0].closed:
                return False
            return bool(
                np.abs([section.to_3d(u, v)[2] for u, v in branches[0].uv]).max() <= limit
            )

        low, high = 0.02 * d_max, 0.98 * d_max
        if closed_and_inside(low):
            if closed_and_inside(high):
                return ConicSection.build(cone, CuttingPlane(beta_deg, high))
            for _ in range(50):
                mid = 0.5 * (low + high)
                if closed_and_inside(mid):
                    low = mid
                else:
                    high = mid
            return ConicSection.build(cone, CuttingPlane(beta_deg, low))
        # Near-parabolic ellipses are too elongated to close inside a finite
        # nappe. Accept a truncated section rather than returning nothing, but
        # only after the closed search has genuinely failed.
        for fraction in np.linspace(0.02, 0.9, 89):
            section, branches = branches_at(float(fraction) * d_max)
            if branches and len(branches[0]) >= 24:
                return section
        raise ValueError("no readable section inside this cone for the requested angle")

    # Hyperbola: walk outwards and keep the offset that maximises the shorter
    # branch. Too near the apex both branches are slivers; too far away the far
    # branch leaves the nappe entirely.
    best_offset, best_score = None, -1.0
    for fraction in np.linspace(0.05, 0.95, 91):
        offset = float(fraction) * d_max
        section, branches = branches_at(offset)
        if len(branches) != 2:
            continue
        if not all(b.ends_on_face[0] and b.ends_on_face[1] for b in branches):
            continue
        score = min(_span(b.uv) for b in branches)
        if score > best_score:
            best_offset, best_score = offset, score
    if best_offset is None:
        # Some shallow angles put the far branch beyond the nappe for every
        # offset; fall back to the largest single piece instead of failing.
        fallback: tuple[ConicSection, list[Branch]] | None = None
        for fraction in np.linspace(0.95, 0.05, 91):
            section, branches = branches_at(float(fraction) * d_max)
            if branches and (fallback is None or len(branches[0]) > len(fallback[1][0])):
                fallback = (section, branches)
        if fallback is None:
            raise ValueError("no section of this cone exists for the requested angle")
        return fallback[0]
    return ConicSection.build(cone, CuttingPlane(beta_deg, best_offset))


def _span(uv: np.ndarray) -> float:
    return float(np.ptp(uv, axis=0).max())


# --------------------------------------------------------------------------- #
# Verification
# --------------------------------------------------------------------------- #
def verify_section(conic: ConicSection, samples: int = 1440) -> dict:
    """Check the analytic curve against the cone and plane it came from.

    Returns measured residuals so callers can log numbers rather than a bare
    boolean. Raises when any residual exceeds ``GEOM_TOL * scale``.
    """
    cone, plane = conic.cone, conic.plane
    branches = clip_to_cone(conic, samples=samples)
    if not branches:
        raise ValueError("no part of the section lies inside the finite cone")
    uv = np.vstack([b.uv for b in branches])
    pts = np.array([conic.to_3d(u, v) for u, v in uv])
    cone_res = np.array([abs(cone.residual(p)) for p in pts])
    plane_res = np.array([abs(plane.residual(p)) for p in pts])
    quad_res = np.array([abs(conic.residual(u, v)) for u, v in uv])
    scale = max(1.0, float(np.abs(pts).max()))
    report = {
        "kind": conic.kind,
        "beta_deg": conic.plane.beta_deg,
        "offset_mm": round(conic.plane.offset_mm, 6),
        "eccentricity": round(conic.eccentricity, 12),
        "branches": len(branches),
        "closed": [b.closed for b in branches],
        "points": int(len(pts)),
        "max_cone_residual": float(cone_res.max()),
        "max_plane_residual": float(plane_res.max()),
        "max_quadratic_residual": float(quad_res.max()),
        "residual_scale": scale,
    }
    for key in ("max_cone_residual", "max_plane_residual", "max_quadratic_residual"):
        if report[key] > GEOM_TOL * scale:
            raise ValueError(f"{key} too large: {report[key]:.3e} (scale {scale:.1f})")
    return report
