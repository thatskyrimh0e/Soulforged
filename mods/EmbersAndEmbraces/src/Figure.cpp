#include "Figure.h"

#include <cstring>
#include <fstream>
#include <stdexcept>

namespace Snuggle
{
	namespace
	{
		std::uint32_t Pack(const Vec3& c)
		{
			const auto b = [](float v) { return static_cast<std::uint32_t>(std::clamp(v, 0.0f, 255.0f)); };
			return b(c.x) | b(c.y) << 8 | b(c.z) << 16 | 0xFF000000u;
		}
	}

	Figure LoadFigure(const std::filesystem::path& file)
	{
		std::ifstream in(file, std::ios::binary);
		const auto    fail = [&](const char* why) { throw std::runtime_error(file.filename().string() + ": " + why); };
		if (!in) {
			fail("file not found");
		}
		const auto read = [&](void* to, std::size_t n) {
			if (!in.read(static_cast<char*>(to), static_cast<std::streamsize>(n))) {
				fail("file is cut short");
			}
		};
		char          magic[8];
		std::uint32_t count[3];
		read(magic, 8);
		if (std::memcmp(magic, "SNFIG1\0", 8) != 0) {
			fail("not a figure file");
		}
		read(count, sizeof(count));
		if (count[0] > 255 || count[1] > 65535 || count[2] > 200000) {
			fail("sizes out of range");
		}
		Figure f;
		for (std::uint32_t i = 0; i < count[0]; ++i) {
			char  name[33]{};
			float m[3][3], t[3];
			read(name, 32);
			read(m, sizeof(m));
			read(t, sizeof(t));
			f.bones.emplace_back(name);
			f.unbind.push_back(Xform{ FromMatrix(m), { t[0], t[1], t[2] }, 1 }.Inverse());
		}
		f.vertices.resize(count[1]);
		for (auto& v : f.vertices) {
			read(&v.pos, 12);
			read(v.bone.data(), 4);
			read(v.weight.data(), 16);
			for (const auto b : v.bone) {
				if (b >= count[0]) {
					fail("bad bone number");
				}
			}
		}
		f.triangles.resize(count[2]);
		for (auto& t : f.triangles) {
			std::uint8_t part[2];
			read(t.v.data(), 6);
			read(part, 2);
			t.part = part[0];
			if (t.part >= Figure::kParts || std::ranges::any_of(t.v, [&](auto i) { return i >= count[1]; })) {
				fail("bad triangle");
			}
		}
		return f;
	}

	std::vector<Vec3> Skin(const Figure& figure, const Skeleton& skel, const std::vector<Xform>& world)
	{
		std::vector<Xform> bone(figure.bones.size());
		for (std::size_t i = 0; i < bone.size(); ++i) {
			const int k = skel.Find(figure.bones[i]);
			if (k >= 0 && k < static_cast<int>(world.size())) {
				bone[i] = world[k] * figure.unbind[i];
			} else if (i) {  // a skeleton without, say, twist bones: follow the joint listed just before
				bone[i] = bone[i - 1];
			}
		}
		std::vector<Vec3> out;
		out.reserve(figure.vertices.size());
		for (const auto& v : figure.vertices) {
			Vec3 p;
			for (int k = 0; k < 4; ++k) {
				if (v.weight[k] > 0) {
					p += (bone[v.bone[k]] * v.pos) * v.weight[k];
				}
			}
			out.push_back(p);
		}
		return out;
	}

	void Canvas::Begin(int w, int h)
	{
		width = w;
		height = h;
		pixels.assign(static_cast<std::size_t>(w) * h, 0xFF26211E);
		depth.assign(pixels.size(), -1e9f);
		cast.clear();
	}

	void Canvas::Draw(const Figure& figure, const std::vector<Vec3>& at, const ViewCamera& camera, const Colours& colours)
	{
		if (at.size() != figure.vertices.size() || width < 1 || height < 1) {
			return;
		}
		cast.insert(cast.end(), at.begin(), at.end());
		std::vector<Vec3> normal(at.size());
		for (const auto& t : figure.triangles) {
			const auto n = Cross(at[t.v[1]] - at[t.v[0]], at[t.v[2]] - at[t.v[0]]);
			for (const auto i : t.v) {
				normal[i] += n;
			}
		}
		const Vec3          eye = camera.Toward();
		const Vec3          sun = Normalize(camera.Right() * -0.35f + camera.Up() * 0.6f + eye * 0.75f);
		std::vector<Point>  p(at.size());
		std::vector<float>  light(at.size());
		for (std::size_t i = 0; i < at.size(); ++i) {
			const auto n = Normalize(normal[i]);
			p[i] = camera.Project(at[i], 0, 0, static_cast<float>(width), static_cast<float>(height));
			light[i] = 0.36f + 0.66f * std::max(0.0f, Dot(n, sun)) + 0.10f * (1 - std::abs(Dot(n, eye)));
		}
		for (const auto& t : figure.triangles) {
			const auto &a = p[t.v[0]], &b = p[t.v[1]], &c = p[t.v[2]];
			const float area = (b.y - c.y) * (a.x - c.x) + (c.x - b.x) * (a.y - c.y);
			if (!(std::abs(area) > 1e-6f)) {
				continue;
			}
			const int x0 = std::max(0, static_cast<int>(std::max(0.0f, std::min({ a.x, b.x, c.x }))));
			const int y0 = std::max(0, static_cast<int>(std::max(0.0f, std::min({ a.y, b.y, c.y }))));
			const int x1 = static_cast<int>(std::min(width - 1.0f, std::max({ a.x, b.x, c.x })));
			const int y1 = static_cast<int>(std::min(height - 1.0f, std::max({ a.y, b.y, c.y })));
			for (int y = y0; y <= y1; ++y) {
				for (int x = x0; x <= x1; ++x) {
					const float fx = x + 0.5f - c.x, fy = y + 0.5f - c.y;
					const float u = ((b.y - c.y) * fx + (c.x - b.x) * fy) / area;
					const float v = ((c.y - a.y) * fx + (a.x - c.x) * fy) / area;
					const float w = 1 - u - v;
					if (u < 0 || v < 0 || w < 0) {
						continue;
					}
					const float d = u * a.depth + v * b.depth + w * c.depth;
					const auto  i = static_cast<std::size_t>(y) * width + x;
					if (d > depth[i]) {
						depth[i] = d;
						pixels[i] = Pack(colours[t.part] * (u * light[t.v[0]] + v * light[t.v[1]] + w * light[t.v[2]]));
					}
				}
			}
		}
	}

	void Canvas::Ground(const ViewCamera& camera)
	{
		const Vec3 eye = camera.Toward(), right = camera.Right(), up = camera.Up();
		if (eye.z < 0.02f || width < 1 || height < 1) {
			return;
		}
		// Darken the surface under anything close to it.
		constexpr int      n = 96;
		constexpr float    half = 110;
		std::vector<float> shade(n * n), blur(n * n);
		for (const auto& v : cast) {
			const int   x = static_cast<int>((v.x + half) / (2 * half) * n), y = static_cast<int>((v.y + half) / (2 * half) * n);
			const float s = std::clamp(1 - v.z / 30, 0.0f, 1.0f);
			if (x >= 0 && x < n && y >= 0 && y < n) {
				shade[y * n + x] = std::max(shade[y * n + x], s);
			}
		}
		for (int pass = 0; pass < 3; ++pass) {
			for (int y = 1; y < n - 1; ++y) {
				for (int x = 1; x < n - 1; ++x) {
					float s = 0;
					for (int k = 0; k < 9; ++k) {
						s += shade[(y + k / 3 - 1) * n + x + k % 3 - 1];
					}
					blur[y * n + x] = s / 9;
				}
			}
			shade.swap(blur);
		}
		const float scale = 1 / camera.PixelsPerUnit(static_cast<float>(height));
		for (int y = 0; y < height; ++y) {
			for (int x = 0; x < width; ++x) {
				const Vec3  on = camera.focus + right * ((x + 0.5f - width / 2.0f) * scale) + up * ((height / 2.0f - y - 0.5f) * scale);
				const float back = on.z / eye.z;  // step along the view direction to reach z = 0
				const Vec3  hit = on - eye * back;
				const auto  i = static_cast<std::size_t>(y) * width + x;
				const float fade = 1 - std::sqrt(hit.x * hit.x + hit.y * hit.y) / half;
				if (fade <= 0 || -back <= depth[i]) {
					continue;
				}
				const float gx = (hit.x + half) / (2 * half) * n - 0.5f, gy = (hit.y + half) / (2 * half) * n - 0.5f;
				const int   ix = std::clamp(static_cast<int>(gx), 0, n - 2), iy = std::clamp(static_cast<int>(gy), 0, n - 2);
				const float tx = gx - ix, ty = gy - iy;
				const float s = (shade[iy * n + ix] * (1 - tx) + shade[iy * n + ix + 1] * tx) * (1 - ty) +
				                (shade[(iy + 1) * n + ix] * (1 - tx) + shade[(iy + 1) * n + ix + 1] * tx) * ty;
				const auto line = [&](float v) { return std::abs(std::remainder(v, 20.0f)) < 0.25f ? 1.0f : 0.0f; };
				const float a = std::min(1.0f, fade * 2);
				const Vec3  base{ 30, 33, 38 };
				const Vec3  cloth = Vec3{ 84, 80, 78 } * (1 - 0.6f * s) + Vec3{ 14, 14, 14 } * std::max(line(hit.x), line(hit.y));
				pixels[i] = Pack(Lerp(base, cloth, a));
				depth[i] = -back;
			}
		}
	}
}
