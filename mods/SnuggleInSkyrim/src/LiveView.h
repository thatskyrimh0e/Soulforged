#pragma once
// Camera and hit-testing for the live skeleton view.
#include "Maths.h"

#include <utility>

namespace Snuggle
{
	struct Point { float x{}, y{}, depth{}; };

	struct ViewCamera
	{
		float yaw{ 35 }, pitch{ 35 };  // degrees; yaw 0 looks from the foot end, pitch 90 from straight above
		float zoom{ 1 };
		Vec3  focus{ 0, 5, 15 };

		Vec3 Right() const { return { std::cos(Rad(yaw)), std::sin(Rad(yaw)), 0 }; }
		Vec3 Toward() const  // from the scene to the eye
		{
			const float c = std::cos(Rad(pitch));
			return { std::sin(Rad(yaw)) * c, -std::cos(Rad(yaw)) * c, std::sin(Rad(pitch)) };
		}
		Vec3  Up() const { return Cross(Toward(), Right()); }
		float PixelsPerUnit(float height) const { return height / 150.0f * zoom; }

		Point Project(const Vec3& p, float x0, float y0, float w, float h) const
		{
			const Vec3  d = p - focus;
			const float s = PixelsPerUnit(h);
			return { x0 + w / 2 + Dot(d, Right()) * s, y0 + h / 2 - Dot(d, Up()) * s, Dot(d, Toward()) };
		}
		/// Mouse movement in pixels as a movement in the plane facing the viewer.
		Vec3 Drag(float dx, float dy, float h) const { return (Right() * dx - Up() * dy) * (1 / PixelsPerUnit(h)); }

		void Orbit(float dx, float dy)
		{
			yaw = std::remainder(yaw - dx * 0.5f, 360.0f);
			pitch = std::clamp(pitch + dy * 0.5f, -89.0f, 90.0f);
		}
	};
}
