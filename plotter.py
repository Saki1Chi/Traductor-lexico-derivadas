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
              title, var='x', xrange=(-5, 5), filename='grafica.png'):
    """
    Genera una figura con dos subgráficas:
      izquierda  → orig_expr   (azul)
      derecha    → result_expr (rojo)
    Guarda en `filename` y devuelve la ruta completa.
    """
    x   = sp.Symbol(var)
    xs  = np.linspace(xrange[0], xrange[1], 600)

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
