#include <algorithm>
#include <cmath>
#include <limits>
#include <vector>
using namespace std;
// Quadratic on an interval. Ordered pieces form the cost function.
struct P {
  double l, r, a, b, c;
  double operator()(double x) const { return (a * x + b) * x + c; }
  double arg(double u, double v) const {
    return a > 0 ? clamp(-b / (2 * a), u, v) : u;
  }
};
using F = vector<P>;
void add(F &f, double l, double r, P p) {
  if (r <= l)
    return;
  if (f.size() && f.back().a == p.a && f.back().b == p.b && f.back().c == p.c) {
    f.back().r = r;
    return;
  }
  p.l = l;
  p.r = r;
  f.push_back(p);
}
void flip(F &f) {
  reverse(f.begin(), f.end());
  for (auto &p : f) {
    swap(p.l, p.r);
    p.l = -p.l;
    p.r = -p.r;
    p.b = -p.b;
  }
}
// Constrained running minimum with a transition penalty.
F prefix(F f, bool down, double pen) {
  if (down)
    flip(f);
  F g;
  double best = INFINITY;
  for (P p : f) {
    p.c += pen;
    double m = p.arg(p.l, p.r);
    if (p(m) < best) {
      double a = p.l;
      if (p(a) > best) {
        double u = -p.b / (2 * p.a);
        a = clamp(u - sqrt(max(0., (best - p(u)) / p.a)), p.l, m);
      }
      add(g, p.l, a, {0, 0, 0, 0, best});
      add(g, a, m, p);
      best = p(m);
      add(g, m, p.r, {0, 0, 0, 0, best});
    } else
      add(g, p.l, p.r, {0, 0, 0, 0, best});
  }
  if (down)
    flip(g);
  return g;
}
// Pointwise minimum of the two candidate cost functions.
F lower(const F &f, const F &g) {
  if (f.empty())
    return g;
  if (g.empty())
    return f;
  F h;
  size_t i = 0, j = 0;
  while (i < f.size() && j < g.size()) {
    P p = f[i], q = g[j];
    double l = max(p.l, q.l), r = min(p.r, q.r);
    double a = p.a - q.a, b = p.b - q.b, c = p.c - q.c;
    long double d = (long double)b * b - 4.L * a * c;
    auto cut = [&](double u) {
      u = clamp(u, l, r);
      long double x = ((long double)l + u) / 2;
      auto val = [&](long double t) { return (a * t + b) * t + c; };
      if (fabsl(val(x)) < 1e-13L)
        x = (2 * x + u) / 3;
      add(h, l, u, val(x) <= 0 ? p : q);
      l = u;
    };
    if (a && d >= 0) {
      cut(-b / (2 * a) - sqrt(d) / (2 * abs(a)));
      cut(-b / (2 * a) + sqrt(d) / (2 * abs(a)));
    } else if (!a && b)
      cut(-c / b);
    cut(r);
    if (p.r <= q.r)
      i++;
    if (q.r <= p.r)
      j++;
  }
  return h;
}
// Add the capped squared residual, skipping missing observations.
F plusloss(const F &f, double y, double H) {
  if (isnan(y))
    return f;
  F h;
  for (auto p : f) {
    double a = clamp(y - H, p.l, p.r), b = clamp(y + H, p.l, p.r);
    P cap = {0, 0, p.a, p.b, p.c + H * H};
    add(h, p.l, a, cap);
    add(h, a, b, {0, 0, p.a + 1, p.b - 2 * y, p.c + y * y});
    add(h, b, p.r, cap);
  }
  return h;
}
pair<double, double> mini(const F &f, double l, double r) {
  pair<double, double> a = {INFINITY, 0};
  for (auto p : f) {
    double u = max(l, p.l), v = min(r, p.r);
    if (u <= v) {
      double x = p.arg(u, v);
      a = min(a, make_pair(p(x), x));
    }
  }
  return a;
}
extern "C" double solve(int n, double *y, double beta, double h, int *state,
                        double *mu, int *fixed) {
  double l = INFINITY, r = -INFINITY;
  for (int i = 0; i < n; i++)
    if (isfinite(y[i])) {
      l = min(l, y[i]);
      r = max(r, y[i]);
    }
  l -= 1;
  r += 1;
  vector<F> A[2];
  for (auto &v : A)
    v.resize(n);
  A[0][0] = plusloss({{l, r, 0, 0, 0}}, y[0], h);
  for (int i = 1; i < n; i++)
    for (int j = 0; j < 2; j++) {
      if (fixed && fixed[i] != j)
        continue;
      F z = prefix(A[1 - j][i - 1], j == 0, j ? beta : 0);
      A[j][i] = plusloss(lower(A[j][i - 1], z), y[i], h);
    }
  if (fixed == nullptr && state == nullptr) {
    for (int i = 1; i < n; i++) {
      double x = mini(A[1][i], l, r).second;
      int t = i;
      while (t > 0 && mini(A[0][t - 1], l, x).first + beta + 1e-10 >=
                          mini(A[1][t - 1], x, x).first)
        --t;
      mu[i] = t;
    }
    return 0;
  }
  auto [cost, x] = mini(A[0][n - 1], l, r);
  int s = 0;
  for (int i = n - 1; i >= 0; i--) {
    state[i] = s;
    mu[i] = x;
    if (i == 0)
      break;
    auto [v, w] = mini(A[1 - s][i - 1], s ? l : x, s ? x : r);
    if (v + (s ? beta : 0) + 1e-10 < mini(A[s][i - 1], x, x).first) {
      s = 1 - s;
      x = w;
    }
  }
  return cost;
}
extern "C" double freefit(int n, double *y, double b, double h, int *s,
                          double *m, int *) {
  double l = *min_element(y, y + n) - 1, r = *max_element(y, y + n) + 1;
  vector<F> a(n);
  a[0] = plusloss({{l, r, 0, 0, 0}}, y[0], h);
  for (int i = 1; i < n; i++)
    a[i] = plusloss(
        lower(a[i - 1], {{l, r, 0, 0, mini(a[i - 1], l, r).first + b}}), y[i],
        h);
  auto [cost, x] = mini(a.back(), l, r);
  int j = 0;
  for (int i = n - 1; i >= 0; i--) {
    s[i] = j;
    m[i] = x;
    if (!i)
      break;
    auto [v, w] = mini(a[i - 1], l, r);
    if (v + b + 1e-10 < mini(a[i - 1], x, x).first) {
      j = 1 - j;
      x = w;
    }
  }
  return cost;
}
