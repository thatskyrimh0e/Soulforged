#pragma once
// The two dressed figures in the live view, and the small software renderer
// that draws them. Drawing into plain memory keeps it testable outside the game.
#include "LiveView.h"
#include "Pose.h"

#include <cstdint>

namespace Snuggle
{
	struct Figure
	{
		enum Part : std::uint8_t { kSkin, kTop, kLegs, kFeet, kHair, kEyes, kIris, kParts };
		struct Vertex
		{
			Vec3                        pos;
			std::array<std::uint8_t, 4> bone;
			std::array<float, 4>        weight;
		};
		struct Triangle
		{
			std::array<std::uint16_t, 3> v;
			std::uint8_t                 part;
		};
		std::vector<std::string> bones;
		std::vector<Xform>       unbind;  // inverse of the rest position, per bone
		std::vector<Vertex>      vertices;
		std::vector<Triangle>    triangles;
	};
	using Colours = std::array<Vec3, Figure::kParts>;  // 0-255

	Figure LoadFigure(const std::filesystem::path& file);  // throws std::runtime_error
	/// Vertex positions for a posed skeleton.
	std::vector<Vec3> Skin(const Figure& figure, const Skeleton& skel, const std::vector<Xform>& world);

	class Canvas
	{
	public:
		int                        width{}, height{};
		std::vector<std::uint32_t> pixels;  // RGBA, red in the low byte

		void Begin(int w, int h);
		void Draw(const Figure& figure, const std::vector<Vec3>& at, const ViewCamera& camera, const Colours& colours);
		void Ground(const ViewCamera& camera);  // after the figures: the surface they rest on, with a soft shadow

	private:
		std::vector<float> depth;
		std::vector<Vec3>  cast;  // everything drawn, for the shadow
	};
}
