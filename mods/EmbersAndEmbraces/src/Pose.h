#pragma once
// Pose files, the player's adjustments, and turning both into joint rotations.
// Nothing here touches the game, so it is covered by tests/test_core.cpp.
#include "Maths.h"

#include <array>
#include <filesystem>
#include <map>
#include <string>
#include <vector>

namespace Snuggle
{
	inline constexpr const char* kCom = "NPC COM [COM ]";

	struct Motion
	{
		int         actor{};
		std::string bone;
		Vec3        axis{ 1, 0, 0 };
		float       degrees{}, period{ 4 }, phase{};
		bool        pulse{};  // a brief movement once per period instead of a steady wave
		float       Angle(double time) const;  // radians
	};

	struct PoseActor
	{
		std::string                 role;
		bool                        eyesClosed{};
		Vec3                        pos;  // body centre, relative to the lying surface
		Quat                        rot;
		std::map<std::string, Quat> bones;  // parent-relative
	};

	struct Pose
	{
		std::string              id, name, note;
		std::string              surface{ "lying" };  // lying (bed, couch, bedroll), ground (sitting), seat (partner on a chair) or standing
		std::array<PoseActor, 2> actors;
		std::vector<Motion>      motion;
	};

	enum Limb : std::size_t { kLeftHand, kRightHand, kLeftFoot, kRightFoot, kLimbCount };
	struct LimbBones { const char *upper, *lower, *end, *label; };
	inline constexpr std::array<LimbBones, kLimbCount> kLimbs{ {
		{ "NPC L UpperArm [LUar]", "NPC L Forearm [LLar]", "NPC L Hand [LHnd]", "Left hand" },
		{ "NPC R UpperArm [RUar]", "NPC R Forearm [RLar]", "NPC R Hand [RHnd]", "Right hand" },
		{ "NPC L Thigh [LThg]", "NPC L Calf [LClf]", "NPC L Foot [Lft ]", "Left foot" },
		{ "NPC R Thigh [RThg]", "NPC R Calf [RClf]", "NPC R Foot [Rft ]", "Right foot" },
	} };

	/// Everything the player can change about one person in one pose.
	struct ActorAdjust
	{
		Vec3                         move;  // game units: x right of the bed, y toward the pillow, z up
		Vec3                         turn;  // degrees about those axes
		std::map<std::string, Vec3>  bones;  // degrees about the joint's own axes
		std::array<Vec3, kLimbCount> reach{};  // hand / foot offsets, game units
		std::array<float, 2>         grip{};  // extra finger curl in degrees, left and right
		int                          eyes{ -1 };  // -1 as the pose says, 0 open, 1 closed
		bool                         operator==(const ActorAdjust&) const = default;
	};
	struct PoseAdjust
	{
		std::array<ActorAdjust, 2> actors;
		bool                       operator==(const PoseAdjust&) const = default;
	};

	/// How one partner likes to lie, whichever animation plays.
	struct Habit
	{
		std::string pose;     // animation id; empty = the one in the settings
		int         side{};   // 0 where they already are, 1 left of the bed, 2 right (seen from its foot)
		Vec3        shift;    // x away from the other person, y toward the pillow, z up; game units
		float       turn{};   // degrees; mirrored along with the side
		bool        operator==(const Habit&) const = default;
	};
	/// Adds a partner's habit to the adjustments. Only lying down: elsewhere it would push them off their seat or feet.
	PoseAdjust WithHabit(const Pose& pose, PoseAdjust adjust, int partner, const Habit& habit);

	Pose       LoadPose(const std::filesystem::path& file);  // throws std::runtime_error with a readable reason
	void       SavePose(const std::filesystem::path& file, const Pose& pose);
	void       SaveAdjust(const std::filesystem::path& file, const PoseAdjust& adjust);
	PoseAdjust LoadAdjust(const std::filesystem::path& file);  // missing file -> no adjustments

	/// A skeleton as the game has it: real bone lengths, including bones other mods add.
	struct Skeleton
	{
		struct Bone
		{
			std::string name;
			int         parent{ -1 };  // always earlier in the list
			Xform       local;
		};
		std::vector<Bone>  bones;
		int                Find(std::string_view name) const;
		std::vector<Xform> World(const std::vector<Xform>& local, const Xform& com) const;
	};
	Skeleton LoadSkeleton(const std::filesystem::path& file);  // the vanilla one, for previews

	struct Solved
	{
		Xform              com;    // relative to the anchor (or to `space` if one was passed)
		std::vector<Xform> local;  // per skeleton bone; entry 0 is unused
		std::vector<Xform> world;
	};

	/// Poses one skeleton. `sizeScale` is the actor's height scale; `pairScale` the average of both.
	Solved Evaluate(const Skeleton& skel, const Pose& pose, const PoseAdjust& adjust, int actor, double time, float motionAmount,
		float sizeScale, float pairScale);

	/// Poses are drawn for two people of the same height. When they are not, this moves each hand that
	/// rests on the other person so that it still lands on the same part of them.
	PoseAdjust WithHeights(const std::array<const Skeleton*, 2>& skel, const Pose& pose, PoseAdjust adjust, const std::array<float, 2>& size);

	/// The pose with its adjustments folded in, ready to be saved as a new animation.
	Pose Bake(const std::array<const Skeleton*, 2>& skel, const Pose& pose, const PoseAdjust& adjust, std::string id, std::string name);

	/// The same pose with left and right exchanged, for when the partner lies on the other side.
	Pose Mirror(const Pose& pose, std::string id, std::string name);

	/// Blends two evaluations of the same skeleton (t = 0 gives a).
	Solved Blend(const Skeleton& skel, const Solved& a, const Solved& b, float t);

	/// Bends a two-bone limb so its end reaches `target`, keeping the end's orientation.
	void ReachTo(const Skeleton& skel, Solved& s, int upper, int lower, int end, const Vec3& target);
}
