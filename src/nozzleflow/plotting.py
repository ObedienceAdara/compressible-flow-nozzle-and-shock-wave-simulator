"""Publication-friendly diagnostic plots for the nozzle-flow solution."""
from __future__ import annotations
from pathlib import Path
from .solution import NozzleSolution


def plot_solution(
    solution: NozzleSolution,
    output_path: str | Path,
    show: bool = False,
    dpi: int = 180,
) -> Path:
    """Save a four-panel area, Mach, pressure and temperature profile figure.

    Matplotlib is an optional dependency. Duplicate shock coordinates are
    retained so the plotted line displays the state jump instead of smoothing it.
    """
    try:
        import matplotlib.pyplot as plt
    except ImportError as exc:
        raise ImportError("Plotting requires matplotlib; install nozzleflow with the plot extra.") from exc

    target=Path(output_path)
    target.parent.mkdir(parents=True,exist_ok=True)
    x=solution.x_m
    x_in=x/0.0254
    p0=float(solution.stagnation_pressure_pa[0])
    fig,axes=plt.subplots(2,2,figsize=(11,7),constrained_layout=True)
    ax=axes[0,0]
    ax.plot(x_in,solution.area_m2/(0.0254**2))
    ax.set(title="Nozzle geometry",xlabel="Axial coordinate (in)",ylabel="Area (in²)")
    ax.grid(True,alpha=0.25)
    ax=axes[0,1]
    ax.plot(x_in,solution.mach)
    ax.set(title="Mach number",xlabel="Axial coordinate (in)",ylabel="Mach number")
    ax.grid(True,alpha=0.25)
    ax=axes[1,0]
    ax.plot(x_in,solution.pressure_pa/p0)
    ax.axhline(solution.back_pressure_pa/p0,linestyle="--",label="Back-pressure ratio")
    ax.set(title="Static pressure",xlabel="Axial coordinate (in)",ylabel="p / p₀")
    ax.legend()
    ax.grid(True,alpha=0.25)
    ax=axes[1,1]
    ax.plot(x_in,solution.temperature_k)
    ax.set(title="Static temperature",xlabel="Axial coordinate (in)",ylabel="Temperature (K)")
    ax.grid(True,alpha=0.25)
    if solution.shock_position_m is not None:
        for ax in axes.flat:
            ax.axvline(solution.shock_position_m/0.0254,color="0.3",linestyle=":",linewidth=1)
    fig.suptitle(f"Quasi-1D nozzle solution: {solution.regime.value}")
    fig.savefig(target,dpi=dpi,bbox_inches="tight")
    if show:
        plt.show()
    plt.close(fig)
    return target
