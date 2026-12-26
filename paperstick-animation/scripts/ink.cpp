// Screen-space, oriented Gaussian splats. White knockouts are composited in draw order.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <vector>
using namespace std;
static constexpr double PI = 3.141592653589793;
static uint32_t *paper;
static int topClip, botClip, W;
static long long total;
static float G[8193];
// Tagged splats are ordered in path space. The B channel holds all ink and
// G holds the same drawing without tagged lines. Cairo masks update both.
// Adjustments therefore never cut holes in unrelated foreground ink.
struct Dot {
  float x, y, u, v, st, sn, power;
};
struct V2 {
  double x, y;
};
static vector<vector<Dot>> traces;
static vector<Dot> ends;
static bool tagged = false;
static int H;
extern "C" void markline(int mode) { tagged = mode != 0; }
static bool inside(const V2 *q, int n, double x, double y) {
  bool result = false;
  for (int i = 0, j = n - 1; i < n; j = i++) {
    if ((q[i].y > y) != (q[j].y > y) &&
        x < q[i].x + (q[j].x - q[i].x) * (y - q[i].y) / (q[j].y - q[i].y))
      result = !result;
  }
  return result;
}
static float opacity(const Dot &d) {
  int x = int(floor(d.x)), y = int(floor(d.y));
  int level = 0;
  for (int i = max(topClip, y - 1); i < min(botClip, y + 2); i++) {
    for (int j = max(0, x - 1); j < min(W, x + 2); j++) {
      unsigned z = paper[i * W + j];
      level = max(level, int((z >> 8) & 255) - int(z & 255));
    }
  }
  return min(1.f, level / 128.f);
}
static void lift(const Dot &d, float amount) {
  int reach = ceilf(2.0f + 2.7f * d.sn);
  for (int i = max(topClip, int(d.y) - reach); i <= min(botClip - 1, int(d.y) + reach); i++)
    for (int j = max(0, int(d.x) - reach); j <= min(W - 1, int(d.x) + reach); j++) {
      float x = j + .5f - d.x, y = i + .5f - d.y;
      if (fabs(x * d.u + y * d.v) > 1.18f * d.st + .4f ||
          fabs(-x * d.v + y * d.u) > 2.4f * d.sn + .55f)
        continue;
      auto &z = paper[i * W + j];
      int a = z & 255, g = (z >> 8) & 255;
      if (g > a)
        z += int(.5f + (g - a) * amount);
    }
}
static int edits;
extern "C" int joins() { return edits; }
// A signed length changes only a crossing of an eligible rear path.
// Arc length limits the incursion even at a nearly tangential crossing.
extern "C" void prepare(V2 *poly, int n, double enter, double leave) {
  ends.clear();
  if (n < 3)
    return;
  double left = W, right = 0, top = H, bottom = 0;
  for (int k = 0; k < n; k++) {
    left = min(left, poly[k].x);
    right = max(right, poly[k].x);
    top = min(top, poly[k].y);
    bottom = max(bottom, poly[k].y);
  }
  if (right < 0 || left > W || bottom < topClip || top > botClip)
    return;
  auto within = [&](const Dot &p) {
    return p.x >= left && p.x <= right && p.y >= top && p.y <= bottom &&
           inside(poly, n, p.x, p.y);
  };
  for (auto &path : traces) {
    int nD = path.size();
    if (nD < 8)
      continue;
    bool a = within(path.front());
    for (int i = 1; i < nD; i++) {
      bool b = within(path[i]);
      if (a == b)
        continue;
      a = b;
      int dir = b ? 1 : -1, out = b ? i - 1 : i;
      auto &d = path[out];
      float L = b ? enter : leave;
      if (fabs(L) < 1 || d.x < 0 || d.x >= W || d.y < topClip || d.y >= botClip)
        continue;
      // Ignore obscured or very short fragments. Fade near a second silhouette.
      float visible = 0, dist = 0;
      for (int k = out; k >= 0 && k < nD && dist < 11; k -= dir) {
        auto &e = path[k];
        dist = hypotf(e.x - d.x, e.y - d.y);
        if (within(e))
          break;
        visible += opacity(e) * min(2.f, e.st * 1.316f);
      }
      if (visible < 3)
        continue;
      float extent = fabs(L) * min(1.f, (visible - 3) / 5.f);
      if (extent < 2)
        continue;
      edits++;
      if (L > 0) {
        // Continue along the last visible tangent, even when the
        // hidden path turns or its source Bezier happens to end here.
        float step = clamp(d.st * 1.3158f, .72f, 1.55f);
        int samples = max(2, int(ceilf(extent / step)));
        for (int j = 1; j < samples; j++) {
          float r = float(j) / samples;
          Dot e = d;
          e.x += d.u * dir * extent * r;
          e.y += d.v * dir * extent * r;
          if (j > 1 && !within(e))
            break;
          e.st = .76f * extent / samples;
          e.sn = max(.34f, d.sn * (1.08f - .72f * r * r));
          e.power *= 1.06f - .79f * r * r * r * r;
          ends.push_back(e);
        }
      } else {
        for (int k = out; k >= 0 && k < nD; k -= dir) {
          auto &e = path[k];
          float r = hypotf(e.x - d.x, e.y - d.y) / extent;
          if (r >= 1 || within(e))
            break;
          lift(e, clamp((1.f - r) * 2.8f, 0.f, 1.f));
        }
      }
    }
  }
}

extern "C" void sheet(uint32_t *dst, int w, int h) {
  H = h;
  traces.clear();
  ends.clear();
  edits = 0;
  tagged = false;
  total = 0;
  paper = dst;
  W = w;
  topClip = 0;
  botClip = h;
  for (int i = 0; i <= 8192; i++)
    G[i] = exp(-.5 * i / 512);
}
extern "C" void clipping(int a, int b) {
  topClip = clamp(a, 0, H);
  botClip = clamp(b, topClip, H);
}
extern "C" long long stats() { return total; }
// A Gaussian with covariance R diag(su^2,sv^2) R^T. Black pigments absorb
// light by exp(-density * G); composing splats multiplies transmittances.
inline void dab(float x, float y, float u, float v, float su, float sv, float density) {
  float rx = 3.32f * sqrtf(u * u * su * su + v * v * sv * sv),
        ry = 3.32f * sqrtf(v * v * su * su + u * u * sv * sv);
  int x0 = max(0, (int)floorf(x - rx)), x1 = min(W, (int)ceilf(x + rx));
  int top = max(topClip, (int)floorf(y - ry)), bot = min(botClip, (int)ceilf(y + ry));
  if (x1 <= x0 || bot <= top)
    return;
  total++;
  float a = u / su, b = v / su, c = -v / sv, d = u / sv;
  for (int j = top; j < bot; j++) {
    float r = (x0 + .5f - x) * a + (j + .5f - y) * b,
          t = (x0 + .5f - x) * c + (j + .5f - y) * d;
    uint32_t *row = paper + j * W;
    for (int i = x0; i < x1; i++, r += a, t += c) {
      int k = int(512 * (r * r + t * t));
      if (k < 0 || k >= 5600)
        continue;
      int value = row[i] & 255;
      int g = (row[i] >> 8) & 255;
      if (!value && !g)
        continue;
      int z = int(.5f + value * G[min(8192, int(density * 1024 * G[k] + .5f))]);
      if (!tagged)
        g = int(.5f + g * G[min(8192, int(density * 1024 * G[k] + .5f))]);
      row[i] = 0xff000000u + (z << 16) + (g << 8) + z;
    }
  }
}
extern "C" void reink() {
  tagged = true;
  for (auto &e : ends)
    dab(e.x, e.y, e.u, e.v, e.st, e.sn, e.power);
  tagged = false;
  ends.clear();
}
extern "C" void stroke(double *M, double x, double y, int n, double *V, double w, double j,
                       double *R, int simple) {
  if (n != 2 && n != 4 && n != 6)
    return;
  double dx = V[n - 2] - x, dy = V[n - 1] - y, D = hypot(dx, dy);
  double scale = sqrt(abs(M[0] * M[3] - M[1] * M[2]));
  if (D < .001 || scale < .0001)
    return;
  double mx = dx, my = dy, bx = 0, by = 0, ax = 0, ay = 0;
  if (n == 4) {
    mx = 2 * (V[0] - x);
    my = 2 * (V[1] - y);
    bx = dx - mx;
    by = dy - my;
  } else if (n == 6) {
    mx = 3 * (V[0] - x);
    my = 3 * (V[1] - y);
    bx = 3 * (x - 2 * V[0] + V[2]);
    by = 3 * (y - 2 * V[1] + V[3]);
    ax = dx - bx - mx;
    ay = dy - by - my;
  }
  double drag = min({D * .17, w * .84 + 1.5, 9.}) * j;
  auto ext = [&](double p) {
    return simple ? 0.
                  : (D < 13 ? .23 * w
                            : drag * (p < -.71  ? -.79
                                      : p < .26 ? .23
                                                : 2.12 * p));
  };
  double start = ext(R[0]), stop = ext(R[1]), span = 1 + (start + stop) / D;
  double width = w * scale * (simple ? 1. : .99 + .155 * R[6]) * (w > 5 ? .93 : 1.);
  width *= 1 - .102 * clamp((width - 1.75) / 3., 0., 1.);
  double phase = R[7] * PI;
  double length = 0;
  for (int k = 0; k < 6; k++) {
    double t = (k + .5) * span / 6 - start / D;
    length += hypot(mx + t * (2 * bx + 3 * ax * t), my + t * (2 * by + 3 * ay * t)) * span *
              scale / 6;
  }
  if (tagged)
    traces.emplace_back();
  int N = clamp(int(ceil(length / clamp(width * .37, 1.05, 3.3))), 2, 6000);
  for (int k = 0; k < N; k++) {
    double r = (k + .5) / N, t = r * span - start / D;
    double vx = mx + t * (2 * bx + 3 * ax * t), vy = my + t * (2 * by + 3 * ay * t);
    double L = max(.001, hypot(vx, vy)), nx = -vy / L, ny = vx / L;
    double q = j * (.75 * R[2] * (1 - t) + .85 * R[3] * t +
                    4 * t * (1 - t) * R[4] * min(2.2, D * .021) + .16 * sin(8 * t + R[5] * PI));
    double px = x + t * (mx + t * (bx + t * ax)) + nx * q,
           py = y + t * (my + t * (by + t * ay)) + ny * q;
    double X = M[0] * px + M[2] * py + M[4], Y = M[1] * px + M[3] * py + M[5];
    double u = vx * M[0] + vy * M[2], v = vx * M[1] + vy * M[3];
    double l = hypot(u, v);
    if (l < .0001)
      continue;
    u /= l;
    v /= l;
    double step = l * span / N;
    double s = min(r, 1 - r) * length;
    double fade = simple ? 1. : min(1., .13 + .87 * s / min(length * .25, 1.35 * width + 3));
    double swell = simple ? 1.
                          : 1 + .29 * sin(5.7 * t + phase) + .094 * sin(14 * t + R[8] * 3) +
                                .041 * cos(42 * t + phase);
    double tilt = simple ? 1. : 1 + .15 * (2 * u * v);
    double radius = .5 * width * swell * tilt * fade;
    double sn = sqrt(.35 * radius * radius + .087);
    double st = max({.48, step * .76, sn * 1.07});
    double ink =
        2.62 * (simple ? 1. : 1 + .15 * sin(22 * t + phase) + .086 * sin(71 * t + R[2]));
    ink *= clamp(width * 1.24, .25, 1.);
    float power = ink * .39894228 * step / st;
    if (tagged)
      traces.back().push_back(
          {float(X), float(Y), float(u), float(v), float(st), float(sn), power});
    dab(X, Y, u, v, st, sn, power);
  }
}
