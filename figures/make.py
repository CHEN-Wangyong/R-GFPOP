from pathlib import Path
import subprocess,sys
for i in map(int,sys.argv[1:]):
 f='fig'+str(i)
 src={6:'simulation_U',7:'simulation_T'}.get(i,f)
 if i>2:
  Path(f+'.tex').write_text(r'''\documentclass[border=0pt]{standalone}
\usepackage[T1]{fontenc}
\usepackage{lmodern,amsmath,pgf}
\begin{document}
\input{'''+src+r'''.pgf}
\end{document}''')
 with open(f+'.build','w') as b:
  subprocess.run(['pdflatex','-interaction=nonstopmode','-halt-on-error',f+'.tex'],stdout=b,check=True)
