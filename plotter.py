# =============================================================================
# plotter.py - Generación de gráficas con matplotlib
# Muestra f(x) y su resultado (derivada o antiderivada) lado a lado.
# =============================================================================
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import sympy as sp
import os


def _safe_eval(func_np, xs):
    """Evalúa con numpy; reemplaza valores muy grandes por NaN."""
    try:
        ys = func_np(xs)
        ys = np.where(np.isfinite(ys) & (np.abs(ys) < 1e6), ys, np.nan)
        return ys.astype(float)
    except Exception:
        return np.full_like(xs, np.nan)


def plot_both(orig_expr, result_expr, orig_label, result_label,
              title, var='x', xrange=(-5, 5), filename='grafica.png',
              fill_interval=None):
    """
    Genera una figura con dos subgráficas:
      izquierda  → orig_expr   (azul)
      derecha    → result_expr (rojo)
    Si fill_interval=(a, b), sombrea el área bajo la curva en [a, b].
    Guarda en `filename` y devuelve la ruta completa.
    """
    x   = sp.Symbol(var)

    # Expande el rango visible si el intervalo de sombreado queda fuera
    if fill_interval is not None:
        a_fill, b_fill = fill_interval
        lo = min(xrange[0], a_fill - 0.5)
        hi = max(xrange[1], b_fill + 0.5)
        xrange = (lo, hi)

    xs  = np.linspace(xrange[0], xrange[1], 800)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    fig.suptitle(title, fontsize=13, fontweight='bold')

    for ax, expr, label, color in [
        (ax1, orig_expr,   orig_label,   '#1f77b4'),
        (ax2, result_expr, result_label, '#d62728'),
    ]:
        try:
            fn_np = sp.lambdify(x, expr, modules=['numpy'])
            ys    = _safe_eval(fn_np, xs)
            ax.plot(xs, ys, color=color, linewidth=2.2)

            if fill_interval is not None:
                a_fill, b_fill = fill_interval
                mask = (xs >= a_fill) & (xs <= b_fill)
                ax.fill_between(xs, ys, 0, where=mask,
                                alpha=0.25, color=color, label=f'Área [{a_fill}, {b_fill}]')
                ax.axvline(a_fill, color='gray', linewidth=0.9, linestyle=':')
                ax.axvline(b_fill, color='gray', linewidth=0.9, linestyle=':')
                ax.legend(fontsize=8, loc='upper right')

        except Exception as e:
            ax.text(0.5, 0.5, f'No graficable:\n{e}',
                    ha='center', va='center', transform=ax.transAxes, fontsize=9)

        ax.axhline(0, color='black', linewidth=0.6, linestyle='--')
        ax.axvline(0, color='black', linewidth=0.6, linestyle='--')
        ax.set_title(label, fontsize=10, pad=8)
        ax.set_xlabel(var)
        ax.grid(True, alpha=0.25)
        ax.set_xlim(xrange)

    plt.tight_layout()
    plt.savefig(filename, dpi=150, bbox_inches='tight')
    plt.close()
    return os.path.abspath(filename)
