"""Matplotlib plotting helpers for radial plate results and schematics."""

from __future__ import annotations

import math

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure

from roark_plates.core.models import BoundaryKind


def _style_axis(ax: plt.Axes) -> None:
    ax.grid(True, alpha=0.25)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


def build_deflection_plot(r: np.ndarray, w: np.ndarray, title: str) -> Figure:
    """Builds the radial deflection plot."""

    fig, ax = plt.subplots(figsize=(7.0, 4.0))
    ax.plot(r, w, color="#0f6cbd", linewidth=2.2)
    ax.set_xlabel("r [m]")
    ax.set_ylabel("w(r) [m]")
    ax.set_title(title)
    _style_axis(ax)
    fig.tight_layout()
    return fig


def build_moment_stress_plot(
    r: np.ndarray,
    radial_moment: np.ndarray,
    circumferential_moment: np.ndarray,
    radial_stress: np.ndarray,
    circumferential_stress: np.ndarray,
    title: str,
) -> Figure:
    """Builds a combined moment and stress figure."""

    fig, axes = plt.subplots(2, 1, figsize=(7.0, 6.4), sharex=True)

    axes[0].plot(r, radial_moment, label="M_r", color="#c0392b", linewidth=2.0)
    axes[0].plot(r, circumferential_moment, label="M_theta", color="#f39c12", linewidth=2.0)
    axes[0].set_ylabel("Moment [N]")
    axes[0].set_title(title)
    axes[0].legend()
    _style_axis(axes[0])

    axes[1].plot(r, radial_stress, label="sigma_r", color="#1b5e20", linewidth=2.0)
    axes[1].plot(r, circumferential_stress, label="sigma_theta", color="#6a1b9a", linewidth=2.0)
    axes[1].set_xlabel("r [m]")
    axes[1].set_ylabel("Stress [Pa]")
    axes[1].legend()
    _style_axis(axes[1])

    fig.tight_layout()
    return fig


def build_case_schematic(boundary_kind: BoundaryKind, title: str) -> Figure:
    """Builds a simple case schematic for the current circular-plate cases."""

    fig, ax = plt.subplots(figsize=(5.0, 5.0))
    radius = 1.0
    plate = plt.Circle((0.0, 0.0), radius, fill=False, linewidth=2.0, color="#2c3e50")
    ax.add_patch(plate)

    if boundary_kind is BoundaryKind.CLAMPED:
        clamp_ring = plt.Circle((0.0, 0.0), radius + 0.05, fill=False, linewidth=6.0, color="#7f8c8d")
        ax.add_patch(clamp_ring)
        boundary_label = "Clamped edge"
    else:
        for angle in np.linspace(0.0, 2.0 * math.pi, 16, endpoint=False):
            x = (radius + 0.02) * math.cos(angle)
            y = (radius + 0.02) * math.sin(angle)
            dx = 0.12 * math.cos(angle)
            dy = 0.12 * math.sin(angle)
            ax.plot([x, x + dx], [y, y + dy], color="#7f8c8d", linewidth=1.2)
        boundary_label = "Simply supported edge"

    for xpos in (-0.55, 0.0, 0.55):
        ax.annotate(
            "",
            xy=(xpos, 0.20),
            xytext=(xpos, 0.72),
            arrowprops={"arrowstyle": "-|>", "color": "#2980b9", "linewidth": 1.8},
        )

    ax.annotate(
        "",
        xy=(0.78, 0.0),
        xytext=(0.0, 0.0),
        arrowprops={"arrowstyle": "<->", "color": "#16a085", "linewidth": 1.8},
    )
    ax.text(0.38, 0.08, "r", color="#16a085", fontsize=12)
    ax.text(0.0, -1.28, boundary_label, ha="center", fontsize=11)
    ax.text(0.0, 1.14, "Uniform pressure q", ha="center", fontsize=11, color="#2980b9")
    ax.set_title(title)
    ax.set_aspect("equal")
    ax.set_xlim(-1.4, 1.4)
    ax.set_ylim(-1.4, 1.4)
    ax.axis("off")
    fig.tight_layout()
    return fig


def build_text_summary_plot(title: str, lines: list[str]) -> Figure:
    """Builds a text-only figure for cases that expose maxima rather than radial fields."""

    fig, ax = plt.subplots(figsize=(7.0, 4.0))
    ax.axis("off")
    ax.set_title(title)
    ax.text(
        0.02,
        0.98,
        "\n".join(lines),
        va="top",
        ha="left",
        fontsize=10.5,
        family="monospace",
        transform=ax.transAxes,
    )
    fig.tight_layout()
    return fig
