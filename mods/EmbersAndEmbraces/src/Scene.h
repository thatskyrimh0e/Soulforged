#pragma once
// Everything that touches the running game: who is snuggling, where, and
// writing the pose onto their skeletons each frame.
#include "Pose.h"

#include <optional>

namespace Snuggle::Scene
{
	struct Settings
	{
		std::string   partners;                 // names, with commas: partners in every save without casting the spell
		bool          anyFollower{ false };     // every follower counts as a partner
		std::uint32_t hotkey{ 0x25 };           // DirectInput scan code, K
		float         fade{ 1.2f };             // seconds to settle into a pose
		float         motion{ 1.0f };           // strength of breathing and small movements
		bool          hideWeapons{ true };
		bool          perPartner{ true };  // keep separate adjustments for each partner
		bool          takeOverSpoon{ true };     // play ours when a bedroll menu's "spoon" is chosen
		std::string   spoonWord{ "spoon" };      // what to look for on that button
		std::string   spoonPose{ "couch_spoon" };  // which animation then plays; empty = a different one each time
		bool          onLyingDown{ true };       // start by itself whenever the two of you lie down, in any bed or bedroll
		bool          joinMe{ true };            // and if they are only standing nearby, they come and lie down too
	};

	/// Where the pose sits: on a bed, a couch, or the ground.
	struct Placement
	{
		Vec3  offset;  // x right, y toward the pillow, z up
		float turn{};  // degrees
		bool  operator==(const Placement&) const = default;
	};

	enum class Spot { kAuto, kHere, kLookedAt };

	/// How a snuggle began decides who is in charge of the two people.
	enum class Mode
	{
		kOwn,    // started here: controls are held until it ends
		kBed,    // laid over another mod's bedroll animation, which stays in charge; ends when you get up
		kSeat,   // the partner was already sitting and stays in their seat
	};

	struct Candidate
	{
		RE::ActorHandle handle;
		std::string     name;
		bool            female{};
		float           size{ 1 };  // height; 1 is the game's default
	};

	struct Known : Candidate
	{
		RE::FormID  id{};      // 0 if they are only known by name so far
		std::string key;       // what their habits are filed under
		bool        chosen{};  // by the spell or the menu, in this save
		bool        always{};  // named in the settings
		bool        close{};   // near enough, and free, to start with
	};

	/// A copy of what the menu needs to draw, taken under the lock.
	struct View
	{
		bool                               active{}, ending{};
		int                                poseIndex{ -1 };
		std::string                        poseId, partnerName, spotName;
		std::array<std::string, 2>         actorName, role;
		std::array<Skeleton, 2>            skeleton;
		std::array<std::vector<Xform>, 2>  world;  // relative to the surface the couple is on
		std::array<bool, 2>                eyesClosed{}, female{};
		PoseAdjust                         adjust;
		Placement                          placement;
		bool                               swapped{}, unsaved{};
		std::string                        habitKey;
		bool                               playerFemale{};  // these two are filled in even when nothing is active
		float                              playerSize{ 1 };
	};

	void Install();  // hooks; call once after data is loaded
	void LoadFiles();
	void ResetAll(bool touchGame);  // drop the scene at once

	std::vector<Pose>      Poses();
	std::vector<Candidate> Nearby();  // partners who are close enough to start with
	std::vector<Known>     Partners();
	std::vector<Known>     PossiblePartners();  // others close by
	Settings               GetSettings();
	Habit                  GetHabit(const std::string& key);
	void                   SetHabit(const std::string& key, const Habit& h);  // takes effect at once; SaveHabits keeps it
	void                   SaveHabits();
	int                    UsualPose(const std::string& key);  // index, already on that partner's side
	void                   SetSettings(const Settings& s);
	std::string            Status();  // last thing worth telling the player
	View                   GetView();

	// All of these may be called from the menu; the work happens on the game's own thread.
	void GiveSpell();  // once a game is loaded
	void SetPartner(RE::FormID id, bool on);
	void Start(int pose, std::optional<RE::ActorHandle> partner, Spot spot);
	void AskForRoom();  // "Is there room for me?" - the partner is already sitting
	bool PartnerIsSitting();
	void ChangePose(int pose);
	void Stop();
	void SwapRoles();
	void SetAdjust(const PoseAdjust& a);
	void SetPlacement(const Placement& p);
	void Save();
	void Revert();
	void SaveAsNew(std::string name);
	void Rescue();  // give everyone their controls back, whatever state things are in
	void KeepAlive();  // called while the menu draws, so edits show even if the game is paused

	void RegisterSerialization();
}
