from pathlib import Path


def save_diagram(fig, target):
    """Render the PGF drawing using the article's Latin Modern math fonts."""
    import subprocess
    import tempfile
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp)
        fig.savefig(folder / 'plot.pgf')
        source = r"""\documentclass[border=0bp]{standalone}
\usepackage[T1]{fontenc}
\usepackage{lmodern,amsmath,pgf}
\def\mathdefault#1{#1}
\begin{document}%
\input{plot.pgf}%
\end{document}
"""
        (folder / 'plot.tex').write_text(source, encoding='utf-8')
        subprocess.run(['pdflatex', '-halt-on-error', '-interaction=nonstopmode',
                        'plot.tex'], cwd=folder, check=True)
        target.write_bytes((folder / 'plot.pdf').read_bytes())
