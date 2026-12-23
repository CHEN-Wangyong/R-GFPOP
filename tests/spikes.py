"""Regression test for the standardized contamination design and mean refit."""
from simulate import work
import numpy as np
rows = work((373,'t(5)'))
r, = [s for s in rows if s['scenario']=='spikes' and s['method']=='R-GFPOP(3)']
assert r['path'].endswith(',140,146,149,150'),r
np.testing.assert_allclose(r['mse'],0.15902553947274323,rtol=0,atol=1e-12)
print('Contamination regression passed')
