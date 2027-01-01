#pragma once
// Small engine-independent maths kit. Column vectors; world = parent * local,
// the same convention as the game's NiTransform.
#include <algorithm>
#include <cmath>

namespace Snuggle
{
	inline constexpr float kPi = 3.14159265358979f;
	inline constexpr float Rad(float deg) { return deg * kPi / 180.0f; }

	struct Vec3
	{
		float x{}, y{}, z{};
		Vec3  operator+(const Vec3& o) const { return { x + o.x, y + o.y, z + o.z }; }
		Vec3  operator-(const Vec3& o) const { return { x - o.x, y - o.y, z - o.z }; }
		Vec3  operator*(float s) const { return { x * s, y * s, z * s }; }
		Vec3& operator+=(const Vec3& o) { return *this = *this + o; }
		bool  operator==(const Vec3&) const = default;
	};
	inline float Dot(const Vec3& a, const Vec3& b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
	inline Vec3  Cross(const Vec3& a, const Vec3& b) { return { a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x }; }
	inline float Length(const Vec3& a) { return std::sqrt(Dot(a, a)); }
	inline Vec3  Normalize(const Vec3& a)
	{
		const float l = Length(a);
		return l > 1e-6f ? a * (1.0f / l) : Vec3{ 0, 0, 1 };
	}
	inline Vec3 Lerp(const Vec3& a, const Vec3& b, float t) { return a + (b - a) * t; }

	struct Quat
	{
		float w{ 1 }, x{}, y{}, z{};
		Quat  operator*(const Quat& o) const
		{
			return { w * o.w - x * o.x - y * o.y - z * o.z, w * o.x + x * o.w + y * o.z - z * o.y,
				w * o.y - x * o.z + y * o.w + z * o.x, w * o.z + x * o.y - y * o.x + z * o.w };
		}
		Vec3 operator*(const Vec3& v) const
		{
			const Vec3 u{ x, y, z };
			const Vec3 t = Cross(u, v) * 2.0f;
			return v + t * w + Cross(u, t);
		}
		Quat Inverse() const { return { w, -x, -y, -z }; }
		Quat Normalized() const
		{
			const float n = std::sqrt(w * w + x * x + y * y + z * z);
			return n > 1e-6f ? Quat{ w / n, x / n, y / n, z / n } : Quat{};
		}
	};
	inline Quat AxisAngle(const Vec3& axis, float radians)
	{
		const Vec3  a = Normalize(axis);
		const float s = std::sin(radians * 0.5f);
		return { std::cos(radians * 0.5f), a.x * s, a.y * s, a.z * s };
	}
	/// Rotation applied about X, then Y, then Z of the fixed frame (degrees).
	inline Quat FromDegrees(const Vec3& d)
	{
		return AxisAngle({ 0, 0, 1 }, Rad(d.z)) * AxisAngle({ 0, 1, 0 }, Rad(d.y)) * AxisAngle({ 1, 0, 0 }, Rad(d.x));
	}
	inline Quat Slerp(const Quat& a, Quat b, float t)
	{
		float d = a.w * b.w + a.x * b.x + a.y * b.y + a.z * b.z;
		if (d < 0) {
			b = { -b.w, -b.x, -b.y, -b.z };
			d = -d;
		}
		float ka = 1 - t, kb = t;
		if (d < 0.9995f) {
			const float th = std::acos(d), s = std::sin(th);
			ka = std::sin((1 - t) * th) / s;
			kb = std::sin(t * th) / s;
		}
		return Quat{ ka * a.w + kb * b.w, ka * a.x + kb * b.x, ka * a.y + kb * b.y, ka * a.z + kb * b.z }.Normalized();
	}
	/// Shortest rotation taking direction a onto direction b.
	inline Quat FromTo(const Vec3& a, const Vec3& b)
	{
		const Vec3  u = Normalize(a), v = Normalize(b);
		const float d = Dot(u, v);
		if (d < -0.9999f) {
			return AxisAngle(std::abs(u.x) < 0.8f ? Cross(u, { 1, 0, 0 }) : Cross(u, { 0, 1, 0 }), kPi);
		}
		const Vec3 c = Cross(u, v);
		return Quat{ 1 + d, c.x, c.y, c.z }.Normalized();
	}
	/// m is row-major, multiplying column vectors (NiMatrix3::entry).
	inline Quat FromMatrix(const float (&m)[3][3])
	{
		Quat        q;
		const float t = m[0][0] + m[1][1] + m[2][2];
		if (t > 0) {
			const float s = std::sqrt(t + 1) * 2;
			q = { s / 4, (m[2][1] - m[1][2]) / s, (m[0][2] - m[2][0]) / s, (m[1][0] - m[0][1]) / s };
		} else if (m[0][0] > m[1][1] && m[0][0] > m[2][2]) {
			const float s = std::sqrt(1 + m[0][0] - m[1][1] - m[2][2]) * 2;
			q = { (m[2][1] - m[1][2]) / s, s / 4, (m[0][1] + m[1][0]) / s, (m[0][2] + m[2][0]) / s };
		} else if (m[1][1] > m[2][2]) {
			const float s = std::sqrt(1 + m[1][1] - m[0][0] - m[2][2]) * 2;
			q = { (m[0][2] - m[2][0]) / s, (m[0][1] + m[1][0]) / s, s / 4, (m[1][2] + m[2][1]) / s };
		} else {
			const float s = std::sqrt(1 + m[2][2] - m[0][0] - m[1][1]) * 2;
			q = { (m[1][0] - m[0][1]) / s, (m[0][2] + m[2][0]) / s, (m[1][2] + m[2][1]) / s, s / 4 };
		}
		return q.Normalized();
	}
	inline void ToMatrix(const Quat& q, float (&m)[3][3])
	{
		const Vec3 c[3]{ q * Vec3{ 1, 0, 0 }, q * Vec3{ 0, 1, 0 }, q * Vec3{ 0, 0, 1 } };
		for (int k = 0; k < 3; ++k) {
			m[0][k] = c[k].x;
			m[1][k] = c[k].y;
			m[2][k] = c[k].z;
		}
	}

	struct Xform
	{
		Quat  rot;
		Vec3  pos;
		float scale{ 1 };
		Vec3  operator*(const Vec3& v) const { return pos + rot * (v * scale); }
		Xform operator*(const Xform& o) const { return { (rot * o.rot).Normalized(), *this * o.pos, scale * o.scale }; }
		Xform Inverse() const
		{
			const Quat  r = rot.Inverse();
			const float s = scale != 0 ? 1 / scale : 1;
			return { r, (r * pos) * -s, s };
		}
	};
}
