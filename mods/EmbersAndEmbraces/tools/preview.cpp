// Draws poses with the same code the in-game live view uses.
//   g++ -std=c++20 -O2 -Isrc -Itests -isystem extern tools/preview.cpp src/Pose.cpp src/Figure.cpp -o preview
//   ./preview <mod folder> <output folder>      (writes .ppm)
#include "Palette.h"
#include "skeleton.h"

#include <fstream>

#include <chrono>
#include <cstdio>
using namespace Snuggle;

int main(int, char** argv)
{
	const std::filesystem::path root = argv[1], data = root / "data/SKSE/Plugins/EmbersAndEmbraces";
	const auto   skel = LoadSkeleton((root / "tools/skeleton_measurements.json").string().c_str(), false);
	const Figure fig[2]{ LoadFigure(data / "figures/male.fig"), LoadFigure(data / "figures/female.fig") };
	constexpr int W = 720, AA = 2;
	for (const auto& f : std::filesystem::directory_iterator(data / "poses")) {
		const auto        pose = LoadPose(f.path());
		std::vector<Vec3> at[2];
		Vec3              lo{ 1e9f, 1e9f, 1e9f }, hi{ -1e9f, -1e9f, -1e9f };
		for (int a = 0; a < 2; ++a) {
			at[a] = Skin(fig[a], skel, Evaluate(skel, pose, {}, a, 0, 0, 1, 1).world);
			for (auto& v : at[a]) lo = { std::min(lo.x, v.x), std::min(lo.y, v.y), std::min(lo.z, v.z) }, hi = { std::max(hi.x, v.x), std::max(hi.y, v.y), std::max(hi.z, v.z) };
		}
		const float views[3][2]{ { 60, 35 }, { 0, 90 }, { -50, 30 } };
		std::vector<std::uint8_t> out(W * 3 * W * 3);
		for (int k = 0; k < 3; ++k) {
			ViewCamera cam; cam.yaw = views[k][0]; cam.pitch = views[k][1]; cam.focus = (lo + hi) * 0.5f; cam.zoom = 150 / (Length(hi - lo) * 0.95f);
			Canvas c; const auto t0 = std::chrono::steady_clock::now(); c.Begin(W * AA, W * AA);
			for (int a = 0; a < 2; ++a) c.Draw(fig[a], at[a], cam, WithEyes(a ? kPlayerColours : kPartnerColours, pose.actors[a].eyesClosed));
			c.Ground(cam);
			if (!k) std::printf("%s %.1f ms\n", pose.id.c_str(), std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - t0).count());
			for (int y = 0; y < W; ++y) for (int x = 0; x < W; ++x) for (int ch = 0; ch < 3; ++ch) {
				int s = 0; for (int i = 0; i < AA * AA; ++i) s += c.pixels[(y * AA + i / AA) * W * AA + x * AA + i % AA] >> (8 * ch) & 255;
				out[(y * W * 3 + k * W + x) * 3 + ch] = static_cast<std::uint8_t>(s / (AA * AA));
			}
		}
		std::ofstream o(std::filesystem::path(argv[2]) / (pose.id + ".ppm"), std::ios::binary);
		o << "P6\n" << W * 3 << ' ' << W << "\n255\n"; o.write(reinterpret_cast<char*>(out.data()), out.size());
	}
}
