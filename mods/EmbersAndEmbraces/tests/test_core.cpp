// Engine-independent checks. Build: see tests/run.sh
#include "Figure.h"
#include "skeleton.h"

#include <fstream>

#include <cstdio>

using namespace Snuggle;
static int failures = 0;
#define CHECK(c) do { if (!(c)) { ++failures; std::printf("FAIL %s:%d  %s\n", __FILE__, __LINE__, #c); } } while (0)
static bool Near(const Vec3& a, const Vec3& b, float e = 0.02f) { return Length(a - b) < e; }

int main(int argc, char** argv)
{
	const std::filesystem::path root = argc > 1 ? argv[1] : "..";
	const auto skel = LoadSkeleton((root / "tools/skeleton_measurements.json").string().c_str(), false);
	const auto xp = LoadSkeleton((root / "tools/skeleton_measurements.json").string().c_str(), true);

	{  // quaternion <-> matrix in all four branches
		for (auto d : { Vec3{ 10, 20, 30 }, Vec3{ 179, 0, 0 }, Vec3{ 0, 179, 0 }, Vec3{ 0, 0, 179 } }) {
			float m[3][3]; const auto q = FromDegrees(d); ToMatrix(q, m); const auto r = FromMatrix(m);
			CHECK(Near(q * Vec3{ 1, 2, 3 }, r * Vec3{ 1, 2, 3 }, 1e-3f));
			CHECK(Near(Vec3{ m[0][0] + 2 * m[0][1] + 3 * m[0][2], m[1][0] + 2 * m[1][1] + 3 * m[1][2], m[2][0] + 2 * m[2][1] + 3 * m[2][2] }, q * Vec3{ 1, 2, 3 }, 1e-3f));
		}
		const Xform x{ FromDegrees({ 30, 40, 50 }), { 4, 5, 6 }, 1.1f };
		CHECK(Near((x.Inverse() * x) * Vec3{ 7, 8, 9 }, { 7, 8, 9 }));
	}

	for (const auto* sex : { "male", "female" }) {  // the figures load, and stand where the skeleton stands
		const auto f = LoadFigure(root / "data/SKSE/Plugins/EmbersAndEmbraces/figures" / (sex + std::string(".fig")));
		const auto at = Skin(f, skel, skel.World([&] { std::vector<Xform> l; for (auto& b : skel.bones) l.push_back(b.local); return l; }(), { {}, { 0, 0, 68.9113f }, 1 }));
		for (std::size_t i = 0; i < at.size(); ++i) CHECK(Near(at[i], f.vertices[i].pos, 0.05f));
		Canvas c; ViewCamera cam; cam.focus = { 0, 0, 60 }; cam.pitch = 5; c.Begin(200, 300); const auto blank = c.pixels;
		c.Draw(f, at, cam, {}); CHECK(c.pixels != blank);
		for (float z : { 0.01f, 50.0f }) { cam.zoom = z; c.Begin(64, 64); c.Draw(f, at, cam, {}); c.Ground(cam); }  // must stay inside the buffers
	}

	int poses = 0;
	for (auto& f : std::filesystem::directory_iterator(root / "data/SKSE/Plugins/EmbersAndEmbraces/poses")) {
		const auto p = LoadPose(f.path()); ++poses;
		CHECK(f.path().stem().string() == p.id);
		for (auto& m : p.motion) CHECK(p.actors[m.actor].bones.contains(m.bone) && skel.Find(m.bone) >= 0);
		for (int a = 0; a < 2; ++a) {
			for (auto& [n, q] : p.actors[a].bones) CHECK(skel.Find(n) > 0);
			CHECK(p.actors[a].bones.size() == skel.bones.size() - 1);
			const PoseAdjust none;
			for (double t = 0; t < 12; t += 0.5) {
				const auto s = Evaluate(skel, p, none, a, t, 1, 1, 1);
				for (auto& w : s.world) CHECK(std::isfinite(w.pos.x) && w.pos.z > -1.5f && Length(w.pos) < 160);
			}
			const auto s = Evaluate(skel, p, none, a, 0, 0, 1, 1);
			const auto e = Evaluate(xp, p, none, a, 0, 0, 1, 1);  // helper bones must not change the result
			CHECK(Near(s.world[skel.Find("NPC L Foot [Lft ]")].pos, e.world[xp.Find("NPC L Foot [Lft ]")].pos));

			for (std::size_t k = 0; k < kLimbCount; ++k) {  // moving a hand or foot lands where asked and nothing else shifts
				const int end = skel.Find(kLimbs[k].end), low = skel.Find(kLimbs[k].lower), up = skel.Find(kLimbs[k].upper);
				const Vec3 in = Normalize(s.world[up].pos - s.world[end].pos) * 4;
				PoseAdjust r; r.actors[a].reach[k] = in;
				const auto q = Evaluate(skel, p, r, a, 0, 0, 1, 1);
				CHECK(Near(q.world[end].pos, s.world[end].pos + in, 0.1f));
				CHECK(Near(q.world[end].rot * Vec3{ 0, 0, 1 }, s.world[end].rot * Vec3{ 0, 0, 1 }));
				CHECK(std::abs(Length(q.world[low].pos - q.world[up].pos) - Length(s.world[low].pos - s.world[up].pos)) < 0.02f);
				CHECK(Near(q.world[skel.Find("NPC Head [Head]")].pos, s.world[skel.Find("NPC Head [Head]")].pos));
				r.actors[a].reach[k] = { 500, 0, 0 };  // out of range: stretched, not broken
				for (auto& w : Evaluate(skel, p, r, a, 0, 0, 1, 1).world) CHECK(std::isfinite(w.pos.x) && Length(w.pos) < 200);
			}

			// save/load round trip, then baking gives the same picture
			PoseAdjust r; auto& x = r.actors[a];
			x.move = { 1, 2, 3 }; x.turn = { 5, 0, 9 }; x.bones["NPC Head [Head]"] = { 4, 5, 6 }; x.bones["NPC L Hand [LHnd]"] = { 0, 0, 30 };
			x.reach[kRightHand] = { 1, -2, 1 }; x.grip = { 10, -5 }; x.eyes = 0;
			const auto tmp = std::filesystem::temp_directory_path() / "snuggle_test"; 
			SaveAdjust(tmp / "a.json", r); CHECK(LoadAdjust(tmp / "a.json") == r); CHECK(LoadAdjust(tmp / "none.json") == PoseAdjust{});
			const auto baked = Bake({ &skel, &skel }, p, r, "mine_1", "Mine"); SavePose(tmp / "mine_1.json", baked);
			const auto again = LoadPose(tmp / "mine_1.json");
			const auto s1 = Evaluate(skel, p, r, a, 0, 0, 1, 1), s2 = Evaluate(skel, again, none, a, 0, 0, 1, 1);
			for (std::size_t i = 0; i < s1.world.size(); ++i) CHECK(Near(s1.world[i].pos, s2.world[i].pos));
			CHECK(again.actors[a].eyesClosed == false && again.motion.size() == p.motion.size() && again.surface == p.surface);

			// mirrored: every joint lands on its opposite number, reflected across x; twice is the original
			const auto m = Mirror(p, "m", "m"), back = Mirror(m, p.id, p.name);
			for (double t : { 0.0, 1.3 }) {
				const auto o = Evaluate(skel, p, none, a, t, 1, 1, 1), f = Evaluate(skel, m, none, a, t, 1, 1, 1);
				for (std::size_t i = 0; i < skel.bones.size(); ++i) {
					auto n = skel.bones[i].name;
					for (auto at : { n.find(" L "), n.find(" R "), n.find("[L"), n.find("[R") }) if (at != std::string::npos) n[at + 1] = n[at + 1] == 'L' ? 'R' : 'L';
					const int k = skel.Find(n); if (k < 0) continue;
					const auto q = o.world[i].pos, w = f.world[k].pos; CHECK(Length(Vec3{ -q.x, q.y, q.z } - w) < 0.5f);
				}
			}
			for (const auto& [n, q] : p.actors[a].bones) { const auto& r = back.actors[a].bones.at(n); CHECK(std::abs(r.w * q.w + r.x * q.x + r.y * q.y + r.z * q.z) > 0.9999f && back.actors[a].bones.size() == p.actors[a].bones.size()); }

			// different heights: each hand keeps its place on the other person, and equal heights change nothing
			CHECK(WithHeights({ &skel, &skel }, p, none, { 1, 1 }) == none);
			const auto fit = WithHeights({ &skel, &skel }, p, none, { 1.06f, 0.93f });
			for (auto& w : Evaluate(skel, p, fit, a, 0, 0, a ? 0.93f : 1.06f, 0.995f).world) CHECK(std::isfinite(w.pos.x) && Length(w.pos) < 170);
			for (const auto& v : fit.actors[a].reach) CHECK(Length(v) < 15);

			// a partner's habit: same distance apart on either side, and only when lying down
			Habit h; h.shift = { 5, 2, 1 }; h.turn = 10;
			const auto w = WithHabit(p, none, 0, h).actors[0], wm = WithHabit(m, none, 0, h).actors[0];
			if (p.surface == "lying") {
				CHECK(w.move.x == -wm.move.x && w.turn.z == -wm.turn.z && w.move.y == 2 && w.move.z == 1);
				CHECK(std::abs(p.actors[0].pos.x + w.move.x - p.actors[1].pos.x) > std::abs(p.actors[0].pos.x - p.actors[1].pos.x));
			} else CHECK(w == ActorAdjust{});

			const auto b0 = Blend(skel, s, s1, 0), b1 = Blend(skel, s, s1, 1);
			CHECK(Near(b0.world.back().pos, s.world.back().pos) && Near(b1.world.back().pos, s1.world.back().pos));
		}
	}
	std::printf("%d poses\n", poses); CHECK(poses >= 8);

	{  // view: dragging by N pixels moves the joint N pixels on screen, from any angle
		for (float yaw : { 0.f, 90.f, 200.f }) for (float pitch : { 0.f, 35.f, 90.f }) {
			ViewCamera c; c.yaw = yaw; c.pitch = pitch; const Vec3 p{ 3, 4, 5 };
			const auto a = c.Project(p, 10, 20, 400, 300), b = c.Project(p + c.Drag(30, -12, 300), 10, 20, 400, 300);
			CHECK(std::abs(b.x - a.x - 30) < 0.05f && std::abs(b.y - a.y + 12) < 0.05f);
		}
		ViewCamera top; top.yaw = 0; top.pitch = 90; const auto o = top.Project(top.focus, 0, 0, 100, 100), pillow = top.Project(top.focus + Vec3{ 0, 50, 0 }, 0, 0, 100, 100);
		CHECK(pillow.y < o.y);  // pillow end at the top of the picture
	}
	{  // broken files are refused with a reason instead of crashing
		const auto f = std::filesystem::temp_directory_path() / "snuggle_bad.json";
		for (auto t : { "", "{", "{\"schema\":1}", "{\"schema\":2}", "{\"schema\":1,\"id\":\"../x\",\"actors\":[1,2]}" }) {
			std::ofstream(f) << t; bool threw = false;
			try { LoadPose(f); } catch (const std::runtime_error&) { threw = true; }
			CHECK(threw);
		}
	}
	std::puts(failures ? "FAILED" : "all checks passed");
	return failures != 0;
}
