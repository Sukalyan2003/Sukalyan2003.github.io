"""Small line drawings for project entries, one per case study.

Each drawing has a resting state and a "played" state. The page animates one
registered custom property, --sketch, from 0 to 1 on hover or keyboard focus.
Every moving part derives its position from that number in CSS, which keeps
the vector crisp on each frame.

The drawings are decorative and schematic. They retell what the case study
reports; none of them is a measurement, so they carry aria-hidden="true".
"""
from __future__ import annotations

import math

VIEW = 'viewBox="0 0 180 100" width="180" height="100"'


def _trace(x0: float, x1: float, mid: float, amp: float, step: float = 3) -> str:
    points = []
    x = x0
    while x <= x1 + 0.01:
        y = mid + amp * math.sin(x * 0.21) + amp * 0.45 * math.sin(x * 0.83)
        points.append(f'{x:.1f},{y:.1f}')
        x += step
    return ' '.join(points)


def _eeg_platform() -> str:
    chunks = ''.join(f'<rect class="sk-chunk sk-chunk--{i}" x="{70 + i * 13}" y="70" width="11" height="10"/>'
                     for i in range(4))
    return ('<rect class="sk-window" x="70" y="6" width="52" height="54"/>'
            f'<polyline class="sk-faint" points="{_trace(4, 176, 33, 9)}"/>'
            f'<polyline class="sk-draw sk-accent" pathLength="100" points="{_trace(70, 121, 33, 9)}"/>'
            f'<path class="sk-faint" d="M96 60 V66"/>{chunks}'
            '<text class="sk-label" x="96" y="96" text-anchor="middle">request a window</text>')


def _medipredict() -> str:
    return ('<text class="sk-label" x="4" y="16">R²</text>'
            '<rect class="sk-track" x="20" y="24" width="150" height="14"/>'
            '<rect class="sk-bar sk-r2" x="20" y="24" width="138.75" height="14"/>'
            '<path class="sk-accent-dash" d="M42.5 18 V44"/>'
            '<rect class="sk-chip" x="20" y="60" width="38" height="14"/><text class="sk-label" x="26" y="70">age</text>'
            '<rect class="sk-chip" x="64" y="60" width="38" height="14"/><text class="sk-label" x="70" y="70">bmi</text>'
            '<rect class="sk-chip sk-chip--leak" x="108" y="60" width="50" height="14"/><text class="sk-label" x="113" y="70">cost</text>'
            '<path class="sk-draw sk-accent" pathLength="100" d="M104 80 L162 54"/>'
            '<text class="sk-label" x="20" y="94">not known at quote time</text>')


def _eeg_benchmark() -> str:
    return ('<rect class="sk-context" x="70" y="18" width="18" height="54"/>'
            '<rect class="sk-context" x="92" y="18" width="18" height="54"/>'
            '<rect class="sk-track" x="8" y="18" width="80" height="54"/>'
            '<rect class="sk-track" x="92" y="18" width="80" height="54"/>'
            f'<polyline class="sk-ink" points="{_trace(10, 86, 45, 7)}"/>'
            f'<polyline class="sk-ink" points="{_trace(94, 170, 45, 7)}"/>'
            '<polyline class="sk-seam" points="84,45 88,21 90,68 92,27 96,45"/>'
            '<text class="sk-label sk-accent-text" x="80" y="12">seam</text>'
            '<text class="sk-label sk-fade-in" x="64" y="88">+2 s context</text>')


def _local_retrieval() -> str:
    left = ''.join(f'<rect class="sk-row" x="6" y="{22 + i * 16}" width="40" height="9"/>' for i in range(3))
    right = ''.join(f'<rect class="sk-row" x="134" y="{22 + i * 16}" width="40" height="9"/>' for i in range(3))
    fused = ''.join(f'<rect class="sk-row sk-fused{" sk-fused--top" if i == 0 else ""}" x="70" y="{22 + i * 16}" width="40" height="9"/>'
                    for i in range(3))
    # Exact-term rank 2 and semantic rank 1 agree on the top fused result.
    links = ('<path class="sk-draw sk-faint-line" pathLength="100" d="M46 42 C58 42 58 26 70 26"/>'
             '<path class="sk-draw sk-faint-line" pathLength="100" d="M134 26 C122 26 122 26 110 26"/>'
             '<path class="sk-draw sk-faint-line" pathLength="100" d="M46 26 C58 26 58 42 70 42"/>'
             '<path class="sk-draw sk-faint-line" pathLength="100" d="M134 58 C122 58 122 58 110 58"/>')
    return (f'{left}{right}{links}{fused}'
            '<text class="sk-label" x="6" y="14">exact</text><text class="sk-label" x="134" y="14">meaning</text>'
            '<text class="sk-label sk-fade-in" x="74" y="14">fused</text>'
            '<text class="sk-label" x="6" y="94">two rankings, one list</text>')


def _tempo() -> str:
    cells = ''.join(f'<rect class="sk-cell" x="{70 + c * 20}" y="{18 + r * 20}" width="20" height="20"/>'
                    for r in range(3) for c in range(5))
    return (f'{cells}'
            '<g class="sk-card"><rect class="sk-card__draft" x="8" y="38" width="20" height="20"/>'
            '<rect class="sk-card__fixed" x="8" y="38" width="20" height="20"/></g>'
            '<text class="sk-label" x="4" y="32">model</text>'
            '<text class="sk-label" x="70" y="94">code places it</text>')


def _nand2tetris() -> str:
    flips = (0, 1, 0, 0, 1, 1)
    switches = ''.join(
        f'<rect class="sk-track" x="{8 + i * 14}" y="30" width="8" height="34"/>'
        f'<rect class="sk-knob{" sk-knob--flip" if flip else ""}" x="{8 + i * 14}" y="52" width="8" height="12"/>'
        for i, flip in enumerate(flips))
    return (f'{switches}'
            '<path class="sk-faint" d="M92 47 H112"/>'
            '<path class="sk-ink" d="M112 22 L150 36 V58 L112 72 Z"/>'
            '<text class="sk-label" x="120" y="50">ALU</text>'
            '<path class="sk-faint" d="M150 47 H160"/>'
            '<circle class="sk-out" cx="166" cy="47" r="5"/>'
            '<text class="sk-label" x="8" y="20">6 control bits</text>'
            '<text class="sk-label" x="8" y="88">one of 18 operations</text>')


def _this_website() -> str:
    def page(cls: str) -> str:
        return (f'<g class="sk-page {cls}"><rect x="64" y="14" width="52" height="66"/>'
                '<path d="M71 26 H101 M71 34 H109 M71 42 H97 M71 56 H109 M71 64 H103"/></g>')
    return (page('sk-page--classic') + page('sk-page--press') + page('sk-page--paper')
            + '<text class="sk-label" x="4" y="94">one source, three themes</text>')


SKETCHES = {
    'eeg-platform': _eeg_platform,
    'medipredict': _medipredict,
    'eeg-benchmark': _eeg_benchmark,
    'local-retrieval': _local_retrieval,
    'tempo': _tempo,
    'nand2tetris': _nand2tetris,
    'this-website': _this_website,
}


def sketch(slug: str) -> str:
    """Return the drawing for a project, or '' when it has none."""
    draw = SKETCHES.get(slug)
    if not draw:
        return ''
    return (f'<svg class="sketch sketch--{slug}" {VIEW} aria-hidden="true" focusable="false">'
            f'{draw()}</svg>')
