#include "Pose.h"

#include <fstream>
#include <nlohmann/json.hpp>
#include <stdexcept>

namespace Snuggle
{
	using nlohmann::json;

	namespace
	{
		float Finite(const json& j)
		{
			const float f = j.get<float>();
			if (!std::isfinite(f)) {
				throw std::runtime_error("a number is not finite");
			}
			return f;
		}
		Vec3 ToVec(const json& j) { return { Finite(j.at(0)), Finite(j.at(1)), Finite(j.at(2)) }; }
		Quat ToQuat(const json& j) { return Quat{ Finite(j.at(0)), Finite(j.at(1)), Finite(j.at(2)), Finite(j.at(3)) }.Normalized(); }
		json FromVec(const Vec3& v) { return json::array({ v.x, v.y, v.z }); }

		json Read(const std::filesystem::path& file)
		{
			std::ifstream in(file, std::ios::binary);
			if (!in) {
				throw std::runtime_error("cannot open the file");
			}
			return json::parse(in);
		}

		/// Spread a wrist turn over the forearm twist bones so sleeves do not pinch.
		float TwistShare(const std::string& bone, std::string& hand)
		{
			for (const char* side : { "L", "R" }) {
				const std::string s = side;
				hand = "NPC " + s + " Hand [" + s + "Hnd]";
				if (bone == "NPC " + s + " ForearmTwist1 [" + s + "Lt1]") {
					return 0.65f;
				}
				if (bone == "NPC " + s + " ForearmTwist2 [" + s + "Lt2]") {
					return 0.3f;
				}
			}
			return 0;
		}

		/// 0 left, 1 right, -1 not one of the four long fingers.
		int FingerSide(const std::string& b)
		{
			if (b.size() > 13 && b.compare(5, 7, " Finger") == 0 && b[12] >= '1' && b[12] <= '4') {
				return b[4] == 'L' ? 0 : b[4] == 'R' ? 1 : -1;
			}
			return -1;
		}
	}

	float Motion::Angle(double time) const
	{
		const double cycles = time / std::max(period, 0.1f) + phase;
		const double f = cycles - std::floor(cycles);
		double       v;
		if (pulse) {  // one smooth there-and-back in the first 40% of the period
			v = f < 0.4 ? 0.5 - 0.5 * std::cos(f / 0.4 * 2 * kPi) : 0;
		} else {
			v = std::sin(f * 2 * kPi);
		}
		return static_cast<float>(v) * Rad(degrees);
	}

	Skeleton LoadSkeleton(const std::filesystem::path& file)
	{
		std::ifstream in(file);
		if (!in) {
			throw std::runtime_error(file.filename().string() + ": file not found");
		}
		Skeleton out;
		const auto doc = json::parse(in);
		for (const auto& b : doc.at("bones")) {
			Skeleton::Bone bone;
			bone.name = b.at("name");
			bone.parent = b.at("parent").is_null() ? -1 : out.Find(b.at("parent").get<std::string>());
			float m[3][3];
			for (int i = 0; i < 9; ++i) {
				m[i / 3][i % 3] = b.at("r").at(i);
			}
			bone.local = { FromMatrix(m), { b.at("t").at(0), b.at("t").at(1), b.at("t").at(2) }, 1 };
			out.bones.push_back(std::move(bone));
		}
		return out;
	}

	Pose LoadPose(const std::filesystem::path& file)
	{
		try {
			const json j = Read(file);
			if (j.value("schema", 0) != 1) {
				throw std::runtime_error("unsupported schema version");
			}
			Pose p;
			p.id = j.at("id");
			if (p.id.empty() || p.id.find_first_not_of("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-") != std::string::npos) {
				throw std::runtime_error("id may only use letters, digits, _ and -");
			}
			p.name = j.value("name", p.id);
			p.note = j.value("note", "");
			p.surface = j.value("surface", "lying");
			const auto& actors = j.at("actors");
			if (actors.size() != 2) {
				throw std::runtime_error("a pose needs exactly two actors");
			}
			for (std::size_t i = 0; i < 2; ++i) {
				const auto& a = actors[i];
				auto&       out = p.actors[i];
				out.role = a.value("role", i ? "Second" : "First");
				out.eyesClosed = a.value("eyesClosed", 0.0f) >= 0.5f;
				out.pos = ToVec(a.at("root").at("pos"));
				out.rot = ToQuat(a.at("root").at("rot"));
				for (const auto& [name, q] : a.at("bones").items()) {
					out.bones[name] = ToQuat(q);
				}
			}
			for (const auto& m : j.value("motion", json::array())) {
				Motion n;
				n.actor = m.at("actor");
				n.bone = m.at("bone");
				n.axis = ToVec(m.at("axis"));
				n.degrees = Finite(m.at("degrees"));
				n.period = Finite(m.at("period"));
				n.phase = m.value("phase", 0.0f);
				n.pulse = m.value("curve", "sine") == "pulse";
				if (n.actor < 0 || n.actor > 1) {
					throw std::runtime_error("motion actor must be 0 or 1");
				}
				p.motion.push_back(std::move(n));
			}
			return p;
		} catch (const std::exception& e) {
			throw std::runtime_error(file.filename().string() + ": " + e.what());
		}
	}

	namespace
	{
		// Write beside the target and swap, so a crash cannot leave half a file.
		void Write(const std::filesystem::path& file, const json& j)
		{
			std::filesystem::create_directories(file.parent_path());
			auto tmp = file;
			tmp += ".tmp";
			{
				std::ofstream o(tmp, std::ios::binary | std::ios::trunc);
				o << j.dump(1, '\t');
				o.flush();
				if (!o) {
					throw std::runtime_error("could not write " + tmp.string());
				}
			}
			std::filesystem::rename(tmp, file);
		}
		json FromQuat(const Quat& q) { return json::array({ q.w, q.x, q.y, q.z }); }
	}

	void SavePose(const std::filesystem::path& file, const Pose& pose)
	{
		json out{ { "schema", 1 }, { "id", pose.id }, { "name", pose.name }, { "note", pose.note }, { "surface", pose.surface },
			{ "actors", json::array() }, { "motion", json::array() } };
		for (const auto& a : pose.actors) {
			json bones = json::object();
			for (const auto& [n, q] : a.bones) {
				bones[n] = FromQuat(q);
			}
			out["actors"].push_back({ { "role", a.role }, { "eyesClosed", a.eyesClosed ? 1 : 0 },
				{ "root", { { "pos", FromVec(a.pos) }, { "rot", FromQuat(a.rot) } } }, { "bones", bones } });
		}
		for (const auto& m : pose.motion) {
			out["motion"].push_back({ { "actor", m.actor }, { "bone", m.bone }, { "axis", FromVec(m.axis) }, { "degrees", m.degrees },
				{ "period", m.period }, { "phase", m.phase }, { "curve", m.pulse ? "pulse" : "sine" } });
		}
		Write(file, out);
	}

	void SaveAdjust(const std::filesystem::path& file, const PoseAdjust& adjust)
	{
		json out{ { "schema", 1 }, { "actors", json::array() } };
		for (const auto& a : adjust.actors) {
			json bones = json::object(), reach = json::array();
			for (const auto& [n, v] : a.bones) {
				if (!(v == Vec3{})) {
					bones[n] = FromVec(v);
				}
			}
			for (const auto& r : a.reach) {
				reach.push_back(FromVec(r));
			}
			out["actors"].push_back({ { "move", FromVec(a.move) }, { "turn", FromVec(a.turn) }, { "bones", bones }, { "reach", reach },
				{ "grip", a.grip }, { "eyes", a.eyes } });
		}
		Write(file, out);
	}

	PoseAdjust LoadAdjust(const std::filesystem::path& file)
	{
		PoseAdjust r;
		if (!std::filesystem::exists(file)) {
			return r;
		}
		const json j = Read(file);
		for (std::size_t i = 0; i < 2; ++i) {
			const auto& a = j.at("actors").at(i);
			auto&       o = r.actors[i];
			o.move = ToVec(a.at("move"));
			o.turn = ToVec(a.at("turn"));
			for (const auto& [n, v] : a.at("bones").items()) {
				o.bones[n] = ToVec(v);
			}
			for (std::size_t k = 0; k < kLimbCount; ++k) {
				o.reach[k] = ToVec(a.at("reach").at(k));
			}
			o.grip = a.at("grip").get<std::array<float, 2>>();
			o.eyes = std::clamp(a.value("eyes", -1), -1, 1);
		}
		return r;
	}

	int Skeleton::Find(std::string_view name) const
	{
		for (std::size_t i = 0; i < bones.size(); ++i) {
			if (bones[i].name == name) {
				return static_cast<int>(i);
			}
		}
		return -1;
	}

	std::vector<Xform> Skeleton::World(const std::vector<Xform>& local, const Xform& com) const
	{
		std::vector<Xform> w(bones.size());
		for (std::size_t i = 0; i < bones.size(); ++i) {
			w[i] = bones[i].parent < 0 ? com : w[bones[i].parent] * local[i];
		}
		return w;
	}

	void ReachTo(const Skeleton& skel, Solved& s, int upper, int lower, int end, const Vec3& wanted)
	{
		if (upper < 0 || lower < 0 || end < 0) {
			return;
		}
		const auto  parentRot = [&](int b) { return s.world[skel.bones[b].parent].rot; };
		const Vec3  a = s.world[upper].pos, b = s.world[lower].pos, c = s.world[end].pos;
		const Quat  endRot = s.world[end].rot;
		const float l1 = Length(b - a), l2 = Length(c - b);
		if (l1 < 1e-3f || l2 < 1e-3f) {
			return;
		}
		const float d = std::clamp(Length(wanted - a), std::abs(l1 - l2) + 0.5f, (l1 + l2) * 0.998f);
		const Vec3  dir = Normalize(wanted - a);
		const Vec3  target = a + dir * d;
		// Keep the elbow or knee on the side it is already bent toward.
		const Quat swing = FromTo(c - a, target - a);
		Vec3       pole = swing * (b - a);
		pole = pole - dir * Dot(pole, dir);
		if (Length(pole) < 1e-3f) {
			pole = swing * (s.world[upper].rot * Vec3{ 0, 1, 0 });
			pole = pole - dir * Dot(pole, dir);
		}
		const float cosA = std::clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1.0f, 1.0f);
		const Vec3  mid = a + dir * (l1 * cosA) + Normalize(pole) * (l1 * std::sqrt(1 - cosA * cosA));

		const Quat up1 = swing * s.world[upper].rot;
		const Vec3 b1 = swing * (b - a);
		const Quat upRot = FromTo(b1, mid - a) * up1;
		s.local[upper].rot = (parentRot(upper).Inverse() * upRot).Normalized();
		s.world = skel.World(s.local, s.com);

		const Vec3 b2 = s.world[lower].pos;
		const Quat lowRot = FromTo(s.world[end].pos - b2, target - b2) * s.world[lower].rot;
		s.local[lower].rot = (parentRot(lower).Inverse() * lowRot).Normalized();
		s.world = skel.World(s.local, s.com);

		s.local[end].rot = (parentRot(end).Inverse() * endRot).Normalized();
		s.world = skel.World(s.local, s.com);
	}

	PoseAdjust WithHabit(const Pose& pose, PoseAdjust adjust, int partner, const Habit& habit)
	{
		if (pose.surface == "lying") {
			const float side = pose.actors[partner].pos.x < pose.actors[1 - partner].pos.x ? -1.0f : 1.0f;
			auto&       a = adjust.actors[partner];
			a.move += Vec3{ habit.shift.x * side, habit.shift.y, habit.shift.z };
			a.turn.z += habit.turn * side;
		}
		return adjust;
	}

	Solved Evaluate(const Skeleton& skel, const Pose& pose, const PoseAdjust& adjust, int actor, double time, float motionAmount,
		float sizeScale, float pairScale)
	{
		const auto& pa = pose.actors[actor];
		const auto& ad = adjust.actors[actor];
		Solved      s;
		s.com.rot = (FromDegrees(ad.turn) * pa.rot).Normalized();
		s.com.pos = Vec3{ pa.pos.x * pairScale, pa.pos.y * pairScale, pa.pos.z * sizeScale } + ad.move;
		s.com.scale = sizeScale;

		s.local.resize(skel.bones.size());
		for (std::size_t i = 0; i < skel.bones.size(); ++i) {
			const auto& b = skel.bones[i];
			s.local[i] = b.local;
			const auto it = pa.bones.find(b.name);
			if (it == pa.bones.end()) {
				continue;
			}
			Quat q = it->second;
			for (const auto& m : pose.motion) {
				if (m.actor == actor && m.bone == b.name) {
					q = q * AxisAngle(m.axis, m.Angle(time) * motionAmount);
				}
			}
			if (const auto t = ad.bones.find(b.name); t != ad.bones.end()) {
				q = q * FromDegrees(t->second);
			}
			std::string hand;
			if (const float share = TwistShare(b.name, hand); share > 0) {
				if (const auto t = ad.bones.find(hand); t != ad.bones.end()) {
					q = AxisAngle({ 0, 0, 1 }, Rad(t->second.z) * share) * q;
				}
			}
			if (const int side = FingerSide(b.name); side >= 0) {
				q = q * AxisAngle({ 1, 0, 0 }, Rad(ad.grip[side]));
			}
			s.local[i].rot = q.Normalized();
		}
		s.world = skel.World(s.local, s.com);

		for (std::size_t k = 0; k < kLimbCount; ++k) {
			if (!(ad.reach[k] == Vec3{})) {
				const int end = skel.Find(kLimbs[k].end);
				if (end >= 0) {
					ReachTo(skel, s, skel.Find(kLimbs[k].upper), skel.Find(kLimbs[k].lower), end, s.world[end].pos + ad.reach[k]);
				}
			}
		}
		return s;
	}

	PoseAdjust WithHeights(const std::array<const Skeleton*, 2>& skel, const Pose& pose, PoseAdjust adjust, const std::array<float, 2>& size)
	{
		if (std::abs(size[0] - size[1]) < 0.005f) {
			return adjust;
		}
		const float           mean = (size[0] + size[1]) / 2;
		std::array<Solved, 2> even, real;
		for (int i = 0; i < 2; ++i) {
			even[i] = Evaluate(*skel[i], pose, {}, i, 0, 0, mean, mean);
			real[i] = Evaluate(*skel[i], pose, {}, i, 0, 0, size[i], mean);
		}
		for (int i = 0; i < 2; ++i) {
			for (const auto limb : { kLeftHand, kRightHand }) {
				const int hand = skel[i]->Find(kLimbs[limb].end);
				if (hand < 0) {
					continue;
				}
				const auto& other = even[1 - i].world;
				const Vec3  at = even[i].world[hand].pos, now = real[i].world[hand].pos;
				float       closest = 18;  // from the middle of a chest to a hand lying on it
				int         bone = -1;
				for (std::size_t b = 1; b < other.size(); ++b) {
					if (const float d = Length(other[b].pos - at); d < closest) {
						closest = d;
						bone = static_cast<int>(b);
					}
				}
				if (bone >= 0) {
					const auto& to = real[1 - i].world[bone];
					Vec3        by = to.pos + to.rot * (other[bone].rot.Inverse() * (at - other[bone].pos)) * (size[1 - i] / mean) - now;
					if (pose.surface != "standing" && now.z < 5) {
						by.z = std::max(by.z, 0.0f);  // a hand on the mattress stays on it
					}
					adjust.actors[i].reach[limb] += by;
				}
			}
		}
		return adjust;
	}

	Pose Bake(const std::array<const Skeleton*, 2>& skel, const Pose& pose, const PoseAdjust& adjust, std::string id, std::string name)
	{
		Pose out = pose;
		out.id = std::move(id);
		out.name = std::move(name);
		for (int a = 0; a < 2; ++a) {
			const auto s = Evaluate(*skel[a], pose, adjust, a, 0, 0, 1, 1);
			auto&      o = out.actors[a];
			o.pos = s.com.pos;
			o.rot = s.com.rot;
			if (adjust.actors[a].eyes >= 0) {
				o.eyesClosed = adjust.actors[a].eyes == 1;
			}
			for (std::size_t i = 0; i < skel[a]->bones.size(); ++i) {
				if (const auto it = o.bones.find(skel[a]->bones[i].name); it != o.bones.end()) {
					it->second = s.local[i].rot;
				}
			}
		}
		return out;
	}

	Pose Mirror(const Pose& pose, std::string id, std::string name)
	{
		// Both halves of the skeleton are built as mirror images, so reflecting across x maps one onto the other.
		const auto other = [](std::string n) {
			for (const auto at : { n.find(" L "), n.find(" R "), n.find("[L"), n.find("[R") }) {
				if (at != std::string::npos) {
					n[at + 1] = n[at + 1] == 'L' ? 'R' : 'L';
				}
			}
			return n;
		};
		const auto flip = [](const Quat& q) { return Quat{ q.w, q.x, -q.y, -q.z }; };
		Pose       out = pose;
		out.id = std::move(id);
		out.name = std::move(name);
		for (std::size_t i = 0; i < out.actors.size(); ++i) {
			auto& a = out.actors[i];
			a.pos.x = -a.pos.x;
			a.rot = flip(a.rot);
			a.bones.clear();
			for (const auto& [n, q] : pose.actors[i].bones) {
				// The twist helpers are the exception: their frames are turned half way round on one side.
				constexpr Quat half{ 0, 0, 0, 1 };
				auto           m = flip(q);
				if (n.find("UpperarmTwist2") != std::string::npos) {  // hangs off the first twist helper
					m = half.Inverse() * m * half;
				} else if (n.find("Twist") != std::string::npos) {
					m = m * half;
				}
				a.bones[other(n)] = m;
			}
		}
		for (auto& m : out.motion) {
			m.bone = other(m.bone);
			m.axis = { m.axis.x, -m.axis.y, -m.axis.z };
		}
		return out;
	}

	Solved Blend(const Skeleton& skel, const Solved& a, const Solved& b, float t)
	{
		Solved r = b;
		r.com.rot = Slerp(a.com.rot, b.com.rot, t);
		r.com.pos = Lerp(a.com.pos, b.com.pos, t);
		for (std::size_t i = 0; i < r.local.size(); ++i) {
			r.local[i].rot = Slerp(a.local[i].rot, b.local[i].rot, t);
			r.local[i].pos = Lerp(a.local[i].pos, b.local[i].pos, t);
		}
		r.world = skel.World(r.local, r.com);
		return r;
	}
}
