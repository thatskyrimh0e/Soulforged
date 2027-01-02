#include "Scene.h"

#include <chrono>
#include <fstream>
#include <mutex>
#include <nlohmann/json.hpp>
#include <sstream>
#include <unordered_set>

namespace Snuggle::Scene
{
	namespace
	{
		using Clock = std::chrono::steady_clock;
		using Lock = std::lock_guard<std::recursive_mutex>;
		const std::filesystem::path kDir{ "Data/SKSE/Plugins/EmbersAndEmbraces" };
		constexpr float             kReach = 2000.0f;

		// ---- conversions ------------------------------------------------------
		Vec3         From(const RE::NiPoint3& p) { return { p.x, p.y, p.z }; }
		RE::NiPoint3 To(const Vec3& v) { return { v.x, v.y, v.z }; }
		Xform        From(const RE::NiTransform& t) { return { FromMatrix(t.rotate.entry), From(t.translate), t.scale }; }
		void         Put(RE::NiTransform& t, const Xform& x)  // scale is left to whoever owns it
		{
			ToMatrix(x.rot, t.rotate.entry);
			t.translate = To(x.pos);
		}

		/// One joint of a live skeleton. Some skeletons keep their joints in a flat table, with or without a node.
		struct Joint
		{
			RE::NiAVObject*                    node{};
			RE::BSFlattenedBoneTree::BoneEntry* entry{};
			bool                               posed{};

			Xform Local() const { return From(entry ? entry->local : node->local); }
			Xform World() const { return From(entry ? entry->world : node->world); }
			void  Set(const Xform& x) const
			{
				if (entry) {
					Put(entry->local, x);
				}
				if (node) {
					Put(node->local, x);
				}
			}
		};

		struct Person
		{
			RE::ActorHandle                           handle;
			std::string                               name;
			RE::NiPointer<RE::NiAVObject>             root;  // keeps the 3D alive while we hold joints into it
			Joint                                     comParent;
			Skeleton                                  skel;
			std::vector<Joint>                        joints;
			std::vector<Xform>                        original;  // to put back afterwards
			std::vector<Xform>                        live;      // what the game's own animation is doing underneath
			std::vector<RE::NiPointer<RE::NiAVObject>> hidden;
			Solved                                    from, now;
			std::optional<Xform>                      comLocal;  // last COM written, for the animation hook
			int                                       eyes{ -1 };
		};

		struct State
		{
			bool                  active{}, ending{}, swapped{}, unsaved{};
			Mode                  mode{ Mode::kOwn };
			bool                  rooted{};  // the partner was told to stay put
			bool                  inFurniture{};  // kBed: the player really is in a bed, so getting up can be seen
			RE::NiPoint3          startedAt;
			int                   pose{ -1 };
			std::array<Person, 2> people;  // index = role in the pose file
			Xform                 base;    // surface before the player's placement changes
			std::string           spotKey, spotName, habitKey;
			Placement             placement;
			PoseAdjust            adjust, saved;
			Placement             savedPlacement;
			double                time{};
			float                 blend{};
			Clock::time_point     last;
		};

		std::recursive_mutex           lock;
		std::vector<Pose>              poses;
		Settings                       settings;
		std::vector<RE::FormID>        chosenPartners;  // by the spell or the menu; kept in the save
		std::map<std::string, Placement> placements;
		std::map<std::string, Habit>   habits;
		State                          st;
		std::string                    status{ "Ready." };
		std::atomic<bool>              anyActive{ false }, taskQueued{ false };
		std::atomic<Clock::rep>        lastTick{ 0 };

		void Say(std::string text, bool hud = true)
		{
			logger::info("{}", text);
			if (hud) {
				RE::SendHUDMessage::ShowHUDMessage(("Embers & Embraces: " + text).c_str());
			}
			status = std::move(text);
		}
		void Later(std::function<void()> fn)
		{
			SKSE::GetTaskInterface()->AddTask([fn = std::move(fn)] {
				try {
					fn();
				} catch (const std::exception& e) {
					Lock l(lock);
					Say("Something went wrong: "s + e.what());
				}
			});
		}

		// ---- Papyrus natives: the same switches scripts use, so nothing here depends on game version
		template <class... Args>
		void CallActor(RE::Actor* actor, const char* fn, Args... args)
		{
			const auto vm = RE::BSScript::Internal::VirtualMachine::GetSingleton();
			const auto policy = vm ? vm->GetObjectHandlePolicy() : nullptr;
			if (!policy || !actor) {
				return;
			}
			const auto handle = policy->GetHandleForObject(static_cast<RE::VMTypeID>(RE::FormType::ActorCharacter), actor);
			if (handle == policy->EmptyHandle()) {
				return;
			}
			RE::BSTSmartPointer<RE::BSScript::IStackCallbackFunctor> cb;
			vm->DispatchMethodCall(handle, "Actor", fn, RE::MakeFunctionArguments(std::move(args)...), cb);
		}
		template <class... Args>
		void CallGame(const char* fn, Args... args)
		{
			if (const auto vm = RE::BSScript::Internal::VirtualMachine::GetSingleton()) {
				RE::BSTSmartPointer<RE::BSScript::IStackCallbackFunctor> cb;
				vm->DispatchStaticCall("Game", fn, RE::MakeFunctionArguments(std::move(args)...), cb);
			}
		}
		void LockControls(bool on)
		{
			// movement, fighting, camera switch, looking, sneaking, menus, activate, journal, disable type
			if (on) {
				CallGame("ForceThirdPerson");
				CallGame("DisablePlayerControls", true, true, true, false, true, false, true, false, 0);
			} else {
				CallGame("EnablePlayerControls", true, true, true, true, true, true, true, true, 0);
			}
		}

		// ---- who --------------------------------------------------------------
		bool Contains(std::string_view text, std::string_view part)
		{
			const auto same = [](unsigned char a, unsigned char b) { return std::tolower(a) == std::tolower(b); };
			return !part.empty() && !std::ranges::search(text, part, same).empty();
		}

		/// Empty if the actor can take part, otherwise why not.
		std::string WhyNot(RE::Actor* a, bool furnitureIsFine = false)
		{
			if (!a) {
				return "nobody there";
			}
			const std::string name = a->IsPlayerRef() ? "You" : a->GetDisplayFullName();
			const auto        is = a->IsPlayerRef() ? " are " : " is ";
			const auto        race = a->GetRace();
			if (!race || race->IsChildRace() || a->IsChild()) {
				return name + is + "not an adult";
			}
			if (a->IsDead()) {
				return name + is + "dead";
			}
			if (a->IsInCombat()) {
				return name + is + "in combat";
			}
			if (a->IsOnMount()) {
				return name + is + "riding";
			}
			if (const auto s = a->AsActorState(); !furnitureIsFine && s && s->GetSitSleepState() != RE::SIT_SLEEP_STATE::kNormal) {
				return name + is + "using furniture. Stand up first";
			}
			const auto root = a->Get3D(false);
			if (!root) {
				return name + is + "not loaded";
			}
			if (!root->GetObjectByName(kCom) || !root->GetObjectByName("NPC L Hand [LHnd]") || !root->GetObjectByName("NPC L Foot [Lft ]")) {
				return name + " does not have a human-shaped skeleton";
			}
			return {};
		}

		/// HSF Travel System also steers these skeletons while carrying, so do not fight it.
		bool BusyWithHsf()
		{
			const auto data = RE::TESDataHandler::GetSingleton();
			for (const RE::FormID id : { 0x840u, 0x841u }) {
				if (const auto g = data->LookupForm<RE::TESGlobal>(id, "HSF Carrying.esp"); g && g->value != 0.0f) {
					return true;
				}
			}
			return false;
		}

		/// Anyone who follows the player, can be asked to, or is married to them.
		bool IsFollower(RE::Actor* a)
		{
			if (a->IsPlayerTeammate()) {
				return true;
			}
			for (const RE::FormID id : { 0x5C84Eu, 0x5C84Du, 0xC6472u }) {  // current follower, potential follower, player's spouse
				if (const auto f = RE::TESForm::LookupByID<RE::TESFaction>(id); f && a->IsInFaction(f)) {
					return true;
				}
			}
			return false;
		}
		/// Names in the settings: partners in every save.
		std::vector<std::string> AlwaysNames()
		{
			std::vector<std::string> out;
			std::stringstream        names(settings.partners);
			for (std::string n; std::getline(names, n, ',');) {
				n.erase(0, n.find_first_not_of(' '));
				n.erase(n.find_last_not_of(' ') + 1);
				if (!n.empty()) {
					out.push_back(std::move(n));
				}
			}
			return out;
		}
		/// Habits go by name, so they carry over between saves and can be set before the partner has been met.
		std::string HabitKey(std::string_view name)
		{
			for (auto& n : AlwaysNames()) {
				if (Contains(name, n)) {
					return n;
				}
			}
			return std::string(name);
		}
		Habit HabitOf(const std::string& key)
		{
			const auto it = habits.find(key);
			return it == habits.end() ? Habit{} : it->second;
		}
		bool AlwaysPartner(RE::Actor* a)
		{
			return std::ranges::any_of(AlwaysNames(), [&](const std::string& n) { return Contains(a->GetDisplayFullName(), n); });
		}
		bool IsFemale(RE::Actor* a) { return a->GetActorBase() && a->GetActorBase()->GetSex() == RE::SEX::kFemale; }
		float HeightOf(RE::Actor* a)
		{
			const auto root = a->Get3D(false);
			const auto com = root ? root->GetObjectByName(kCom) : nullptr;
			return com ? com->world.scale : 1;
		}
		Candidate Describe(RE::Actor* a) { return { a->GetHandle(), a->GetDisplayFullName(), IsFemale(a), HeightOf(a) }; }
		bool IsPartner(RE::Actor* a)
		{
			return a && !a->IsPlayerRef() &&
			       (AlwaysPartner(a) || std::ranges::contains(chosenPartners, a->GetFormID()) || (settings.anyFollower && IsFollower(a)));
		}

		/// Everyone close by who could take part and for whom `fits` holds: those travelling with the player first, then the nearest.
		template <class F>
		std::vector<Candidate> FindNearby(F fits)
		{
			std::vector<std::pair<float, Candidate>> found;
			const auto player = RE::PlayerCharacter::GetSingleton();
			const auto lists = RE::ProcessLists::GetSingleton();
			if (player && lists) {
				for (const auto& h : lists->highActorHandles) {
					const auto a = h.get();
					if (!a || a->IsPlayerRef() || player->GetDistance(a.get()) > kReach || !fits(a.get()) || !WhyNot(a.get(), true).empty() ||
						a->IsHostileToActor(player)) {
						continue;
					}
					found.push_back({ player->GetDistance(a.get()) + (a->IsPlayerTeammate() ? 0 : kReach), Describe(a.get()) });
				}
			}
			std::ranges::sort(found, {}, [](const auto& p) { return p.first; });
			std::vector<Candidate> out;
			for (auto& f : found) {
				out.push_back(std::move(f.second));
			}
			return out;
		}

		std::string FormKey(const RE::TESForm* f)
		{
			if (!f) {
				return "none";
			}
			const auto  file = f->GetFile(0);
			std::string s = file ? std::format("{}_{:06X}", file->GetFilename(), f->GetLocalFormID()) : "generated";
			for (auto& c : s) {
				if (!std::isalnum(static_cast<unsigned char>(c))) {
					c = '_';
				}
			}
			return s;
		}

		// ---- where ------------------------------------------------------------
		Xform Upright(const RE::NiPoint3& pos, float heading) { return { AxisAngle({ 0, 0, 1 }, -heading), From(pos), 1 }; }

		const RE::BSFurnitureMarker* Marker(RE::TESObjectREFR* ref, bool sleepOnly)
		{
			const auto base = ref ? ref->GetBaseObject() : nullptr;
			const auto root = ref ? ref->Get3D() : nullptr;
			if (!base || !root || !base->Is(RE::FormType::Furniture)) {
				return nullptr;
			}
			const auto node = RE::BSFurnitureMarkerNode::FindBSFurnitureMarkerNode(root);
			if (!node) {
				return nullptr;
			}
			for (const auto& m : node->markers) {
				if (!sleepOnly || m.animationType.any(RE::BSFurnitureMarker::AnimationType::kSleep)) {
					return &m;
				}
			}
			return nullptr;
		}

		void UseFurniture(State& s, RE::TESObjectREFR* ref, const RE::BSFurnitureMarker* m)
		{
			const auto   root = ref->Get3D();
			RE::NiPoint3 p = ref->GetPosition();
			p.x = root->worldBound.center.x;
			p.y = root->worldBound.center.y;
			p.z += m->offset.z * ref->GetScale();
			s.base = Upright(p, ref->GetAngleZ());
			s.spotKey = FormKey(ref->GetBaseObject());
			const std::string name = ref->GetDisplayFullName() ? ref->GetDisplayFullName() : "";
			s.spotName = name.empty() ? "Furniture" : name;
		}

		bool ChooseSpot(State& s, const Pose& pose, Spot spot)
		{
			const auto player = RE::PlayerCharacter::GetSingleton();
			if (spot == Spot::kLookedAt) {
				const auto pick = RE::CrosshairPickData::GetSingleton();
				const auto ref = pick ? pick->GetActiveTarget().get() : nullptr;
				if (const auto m = Marker(ref.get(), false)) {
					UseFurniture(s, ref.get(), m);
					return true;
				}
				Say("Look straight at a bed, couch or chair first.");
				return false;
			}
			if (spot == Spot::kAuto && pose.surface == "lying") {
				RE::TESObjectREFR* best = nullptr;
				float              distance = 350;
				RE::TES::GetSingleton()->ForEachReferenceInRange(player, distance, [&](RE::TESObjectREFR* ref) {
					if (ref && Marker(ref, true) && player->GetDistance(ref) < distance) {
						best = ref;
						distance = player->GetDistance(ref);
					}
					return RE::BSContainer::ForEachResult::kContinue;
				});
				if (best) {
					UseFurniture(s, best, Marker(best, true));
					return true;
				}
			}
			s.base = Upright(player->GetPosition(), player->GetAngleZ());
			s.spotKey = "ground_" + pose.surface;
			s.spotName = "Right here";
			return true;
		}

		Xform Anchor() { return st.base * Xform{ AxisAngle({ 0, 0, 1 }, Rad(st.placement.turn)), st.placement.offset, 1 }; }

		// ---- skeleton ---------------------------------------------------------
		void Collect(RE::NiAVObject* node, int parent, std::vector<std::pair<Joint, Skeleton::Bone>>& out)
		{
			const int index = static_cast<int>(out.size());
			out.push_back({ Joint{ node }, { node->name.c_str() ? node->name.c_str() : "", parent, From(node->local) } });
			if (const auto n = node->AsNode()) {
				for (const auto& c : n->GetChildren()) {
					if (c && c->AsNode()) {
						Collect(c.get(), index, out);
					}
				}
			}
		}

		RE::BSFlattenedBoneTree* FindFlat(RE::NiAVObject* node)
		{
			if (const auto tree = netimmerse_cast<RE::BSFlattenedBoneTree*>(node)) {
				return tree;
			}
			if (const auto n = node->AsNode()) {
				for (const auto& c : n->GetChildren()) {
					if (const auto t = c ? FindFlat(c.get()) : nullptr) {
						return t;
					}
				}
			}
			return nullptr;
		}

		/// The body centre's parent when the flat table starts at the body centre and so cannot name it: whichever
		/// candidate really puts the centre where it is. Returns how far off it is as well, for the log.
		std::pair<RE::NiAVObject*, float> RootOf(const RE::BSFlattenedBoneTree::BoneEntry& com, RE::BSFlattenedBoneTree* tree)
		{
			RE::NiAVObject* best = nullptr;
			float           off = 0;
			const auto      local = From(com.local), world = From(com.world);
			for (RE::NiAVObject* c : { static_cast<RE::NiAVObject*>(tree), static_cast<RE::NiAVObject*>(com.node ? com.node->parent : nullptr), static_cast<RE::NiAVObject*>(tree->parent) }) {
				if (!c || c == com.node) {
					continue;
				}
				const float d = Length((From(c->world) * local).pos - world.pos);
				if (!best || d < off - 0.01f) {
					best = c;
					off = d;
				}
			}
			return { best, off };
		}

		void Bind(Person& p, RE::Actor* actor, const Pose& pose, int role)
		{
			p.comParent = {};
			p.root.reset(actor->Get3D(false));
			if (!p.root) {
				throw std::runtime_error("the skeleton is not loaded");
			}
			std::vector<std::pair<Joint, Skeleton::Bone>> all;
			if (const auto tree = FindFlat(p.root.get())) {
				auto&            data = tree->GetRuntimeData();
				const auto       count = static_cast<int>(data.numBones);
				std::vector<int> map(count, -1);
				for (int i = 0; i < count; ++i) {  // parents come before children in the table
					auto&             e = data.boneEntries[i];
					const std::string name = e.nodeName.c_str() ? e.nodeName.c_str() : "";
					const bool        isCom = name == kCom;
					if (isCom && e.parentIndex >= 0 && e.parentIndex < count) {
						auto& pe = data.boneEntries[e.parentIndex];
						p.comParent = { pe.node, &pe };
					} else if (isCom) {
						const auto [parent, off] = RootOf(e, tree);
						p.comParent = { parent };
						logger::info("{}: the bone table starts at the body centre ({} of {}); using {} above it, {:.2f} off", actor->GetDisplayFullName(), i, count,
							parent && parent->name.c_str() ? parent->name.c_str() : "nothing", off);
					}
					const int parent = e.parentIndex >= 0 && e.parentIndex < i ? map[e.parentIndex] : -1;
					if (isCom || parent >= 0) {
						map[i] = static_cast<int>(all.size());
						all.push_back({ Joint{ e.node, &e }, { name, parent, From(e.local) } });
					}
				}
			}
			const auto driven = [&] { return std::ranges::count_if(all, [&](const auto& j) { return pose.actors[role].bones.contains(j.second.name); }); };
			const auto wanted = static_cast<std::ptrdiff_t>(pose.actors[role].bones.size());
			if (!all.empty() && ((!p.comParent.node && !p.comParent.entry) || driven() < wanted / 2)) {
				logger::info("{}: the bone table has {} of {} joints; reading the skeleton itself", actor->GetDisplayFullName(), driven(), wanted);
				all.clear();
			}
			if (all.empty()) {
				const auto com = p.root->GetObjectByName(kCom);
				if (!com || !com->parent) {
					throw std::runtime_error("the skeleton has no body centre");
				}
				p.comParent = { com->parent };
				Collect(com, -1, all);
			}
			logger::info("{}: {} of {} joints found", actor->GetDisplayFullName(), driven(), wanted);
			if (!p.comParent.node && !p.comParent.entry) {
				throw std::runtime_error("the skeleton has no root");
			}

			// Keep only joints the pose drives and whatever sits between them.
			std::vector<bool> keep(all.size());
			for (std::size_t i = 0; i < all.size(); ++i) {
				if (all[i].second.parent < 0 || pose.actors[role].bones.contains(all[i].second.name)) {
					all[i].first.posed = true;
					for (int k = static_cast<int>(i); k >= 0 && !keep[k]; k = all[k].second.parent) {
						keep[k] = true;
					}
				}
			}
			p.skel.bones.clear();
			p.joints.clear();
			std::vector<int> map(all.size(), -1);
			for (std::size_t i = 0; i < all.size(); ++i) {
				if (keep[i]) {
					auto& [joint, bone] = all[i];
					map[i] = static_cast<int>(p.skel.bones.size());
					bone.parent = bone.parent < 0 ? -1 : map[bone.parent];
					p.skel.bones.push_back(bone);
					p.joints.push_back(joint);
				}
			}
			p.original.clear();
			for (const auto& j : p.joints) {
				p.original.push_back(j.Local());
			}
			p.live = p.original;
			p.comLocal.reset();
		}

		float SizeOf(const Person& p) { return p.comParent.World().scale * p.original[0].scale; }

		/// What the game's own animation is doing right now, relative to the surface.
		Solved Snapshot(const Person& p)
		{
			Solved s;
			s.com = Anchor().Inverse() * (p.comParent.World() * p.live[0]);
			s.local = p.live;
			s.world = p.skel.World(s.local, s.com);
			return s;
		}

		/// Notes the game's animation before it is covered, unless what is there is still our own pose.
		void Observe(Person& p)
		{
			bool ours = p.comLocal.has_value() && p.now.local.size() == p.joints.size();
			for (std::size_t i = 1; ours && i < p.joints.size(); ++i) {
				if (p.joints[i].posed) {
					const auto a = p.joints[i].Local().rot;
					const auto& b = p.now.local[i].rot;
					ours = std::abs(a.w * b.w + a.x * b.x + a.y * b.y + a.z * b.z) > 0.99999f;
				}
			}
			for (std::size_t i = 0; !ours && i < p.joints.size(); ++i) {
				p.live[i] = p.joints[i].Local();
			}
		}

		void Write(const Person& p)
		{
			for (std::size_t i = 1; i < p.joints.size() && i < p.now.local.size(); ++i) {
				if (p.joints[i].posed) {
					p.joints[i].Set(p.now.local[i]);
				}
			}
			if (p.comLocal) {
				p.joints[0].Set(*p.comLocal);
			}
		}

		void Hide(Person& p)
		{
			for (const auto name : { "WEAPON", "SHIELD", "WeaponBack", "WeaponSword", "WeaponAxe", "WeaponMace", "WeaponDagger", "WeaponBow", "QUIVER" }) {
				if (const auto n = p.root->GetObjectByName(name); n && !n->GetAppCulled()) {
					n->SetAppCulled(true);
					p.hidden.emplace_back(n);
				}
			}
		}

		void Eyes(Person& p, bool closed)
		{
			if (p.eyes == static_cast<int>(closed)) {
				return;
			}
			if (const auto a = p.handle.get()) {
				if (const auto face = a->GetFaceGenAnimationData()) {
					face->SetEyesClosed(closed, false);
					p.eyes = closed;
				}
			}
		}

		// ---- adjustments on disk -------------------------------------------------
		std::filesystem::path AdjustFile(bool forPartner)
		{
			const auto  partner = st.people[st.swapped ? 1 : 0].handle.get();
			std::string name = poses[st.pose].id;
			if (forPartner) {
				name += "@" + FormKey(partner ? partner->GetActorBase() : nullptr);
			}
			return kDir / "adjust" / (name + (st.swapped ? "_swapped.json" : ".json"));
		}
		void LoadAdjustments()
		{
			st.adjust = {};
			try {
				const auto own = AdjustFile(true);
				st.adjust = LoadAdjust(settings.perPartner && std::filesystem::exists(own) ? own : AdjustFile(false));
			} catch (const std::exception& e) {
				Say("Could not read saved adjustments: "s + e.what());
			}
			st.saved = st.adjust;
		}
		void LoadPlacement()
		{
			const auto it = placements.find(st.spotKey);
			st.placement = st.savedPlacement = it == placements.end() ? Placement{} : it->second;
		}
		void SaveSettings()
		{
			using nlohmann::json;
			json spots = json::object();
			for (const auto& [k, v] : placements) {
				spots[k] = { v.offset.x, v.offset.y, v.offset.z, v.turn };
			}
			json people = json::object();
			for (const auto& [k, h] : habits) {
				people[k] = { { "animation", h.pose }, { "side", h.side }, { "shift", { h.shift.x, h.shift.y, h.shift.z } }, { "turn", h.turn } };
			}
			const json j{ { "habits", people }, { "partners", settings.partners }, { "anyFollower", settings.anyFollower }, { "hotkey", settings.hotkey }, { "fadeSeconds", settings.fade },
				{ "motion", settings.motion }, { "hideWeapons", settings.hideWeapons }, { "perPartner", settings.perPartner },
				{ "takeOverSpoon", settings.takeOverSpoon }, { "spoonWord", settings.spoonWord }, { "spoonPose", settings.spoonPose }, { "onLyingDown", settings.onLyingDown }, { "joinMe", settings.joinMe }, { "spots", spots } };
			std::filesystem::create_directories(kDir);
			std::ofstream(kDir / "settings.json", std::ios::trunc) << j.dump(1, '\t', false, json::error_handler_t::replace);
		}

		// ---- running the scene --------------------------------------------------
		void Release(bool immediate)
		{
			if (!st.active) {
				return;
			}
			if (!immediate) {
				if (!st.ending) {
					st.ending = true;
					st.blend = 0;
					for (auto& p : st.people) {
						p.from = p.now;
						Eyes(p, false);
					}
				}
				return;
			}
			for (auto& p : st.people) {
				if (p.root) {
					for (std::size_t i = 0; i < p.joints.size(); ++i) {
						if (p.joints[i].posed) {
							p.joints[i].Set(p.original[i]);
						}
					}
				}
				for (const auto& n : p.hidden) {
					n->SetAppCulled(false);
				}
				Eyes(p, false);
				if (const auto a = p.handle.get(); a && !a->IsPlayerRef() && st.rooted) {
					CallActor(a.get(), "SetDontMove", false);
				}
			}
			if (st.mode != Mode::kBed) {
				LockControls(false);
			}
			st = {};
			anyActive = false;
		}

		bool GotUp()
		{
			const auto player = RE::PlayerCharacter::GetSingleton();
			const auto sit = player->AsActorState()->GetSitSleepState();
			if (st.inFurniture) {
				return sit == RE::SIT_SLEEP_STATE::kNormal || sit == RE::SIT_SLEEP_STATE::kWantToStand || sit == RE::SIT_SLEEP_STATE::kWantToWake;
			}
			return player->GetPosition().GetDistance(st.startedAt) > 20;
		}

		void Advance()
		{
			Lock l(lock);
			if (!st.active) {
				return;
			}
			const auto  now = Clock::now();
			const float dt = std::clamp(std::chrono::duration<float>(now - st.last).count(), 0.0f, 0.1f);
			st.last = now;
			lastTick = now.time_since_epoch().count();
			st.time += dt;
			st.blend = std::min(1.0f, st.blend + dt / std::max(settings.fade, 0.05f));

			const auto& pose = poses[st.pose];
			for (int i = 0; i < 2; ++i) {
				auto&      p = st.people[i];
				const auto a = p.handle.get();
				if (!a || !a->Get3D(false) || a->IsDead()) {
					Release(true);
					Say("Stopped: someone left.");
					return;
				}
				if (a->IsInCombat()) {
					Release(true);
					Say("Stopped: a fight broke out.");
					return;
				}
				if (a->Get3D(false) != p.root.get()) {  // outfit or race change rebuilt the body
					p.hidden.clear();
					Bind(p, a.get(), pose, i);
					if (settings.hideWeapons) {
						Hide(p);
					}
					p.from = Snapshot(p);
				}
			}
			if (st.mode == Mode::kBed && !st.ending && GotUp()) {
				Release(false);
			}
			if (st.ending && st.blend >= 1) {
				Release(true);
				Say("Done.", false);
				return;
			}

			const float t = st.blend * st.blend * (3 - 2 * st.blend);
			const float s0 = SizeOf(st.people[0]), s1 = SizeOf(st.people[1]);
			const auto  adjust = WithHeights({ &st.people[0].skel, &st.people[1].skel }, pose,
				WithHabit(pose, st.adjust, st.swapped ? 1 : 0, HabitOf(st.habitKey)), { s0, s1 });
			const auto  anchor = Anchor();
			for (int i = 0; i < 2; ++i) {
				auto& p = st.people[i];
				auto  goal = st.ending ? Snapshot(p) : Evaluate(p.skel, pose, adjust, i, st.time, settings.motion, i ? s1 : s0, (s0 + s1) / 2);
				p.now = st.blend < 1 ? Blend(p.skel, p.from, goal, t) : std::move(goal);
				p.comLocal = p.comParent.World().Inverse() * (anchor * p.now.com);
				Write(p);
				RE::NiUpdateData data{};
				p.root->Update(data);
				if (!st.ending) {
					const int want = st.adjust.actors[i].eyes;
					Eyes(p, want >= 0 ? want == 1 : pose.actors[i].eyesClosed);
				}
			}
		}

		void SetPose(int index)
		{
			st.pose = index;
			for (int i = 0; i < 2; ++i) {
				auto& p = st.people[i];
				p.from = p.now;
			}
			st.blend = 0;
			st.ending = false;
			LoadAdjustments();
		}

		int PoseById(std::string_view id)
		{
			const auto it = std::ranges::find(poses, id, &Pose::id);
			return it == poses.end() ? -1 : static_cast<int>(it - poses.begin());
		}
		constexpr std::string_view kOther = "_other";  // id ending of the left-right mirrored poses

		/// The same animation with the partner on the wanted side. `right`: the player is to the right of them.
		int OnSide(int index, bool right)
		{
			if (index >= 0) {
				const auto& p = poses[index];
				const auto  id = p.id.ends_with(kOther) ? p.id.substr(0, p.id.size() - kOther.size()) : p.id + std::string(kOther);
				if (const int other = PoseById(id); other >= 0 && right != (p.actors[1].pos.x > p.actors[0].pos.x)) {
					return other;
				}
			}
			return index;
		}
		int UsualPoseOf(const Habit& h)
		{
			int index = PoseById(h.pose);
			index = index < 0 ? PoseById("bed_cuddle") : index;
			return h.side ? OnSide(index, h.side == 1) : index;
		}
		bool Sitting(RE::Actor* a) { return a && a->AsActorState()->GetSitSleepState() == RE::SIT_SLEEP_STATE::kIsSitting && !a->IsOnMount(); }

		RE::ActorPtr LookedAt()
		{
			const auto   pick = RE::CrosshairPickData::GetSingleton();
			const auto   ref = pick ? pick->GetActiveTarget().get() : RE::TESObjectREFRPtr{};
			const auto   a = ref ? ref->As<RE::Actor>() : nullptr;
			return RE::ActorPtr{ a };
		}
		RE::ActorPtr AnyPartner(const std::optional<RE::ActorHandle>& chosen)
		{
			if (chosen) {
				return chosen->get();
			}
			if (auto a = LookedAt(); IsPartner(a.get())) {
				return a;
			}
			const auto around = FindNearby(IsPartner);
			return around.empty() ? RE::ActorPtr{} : around.front().handle.get();
		}

		/// Whoever is under the crosshair, otherwise the closest partner for whom `fits` holds.
		template <class F>
		RE::ActorPtr ClosestPartner(float reach, F fits)
		{
			if (auto a = LookedAt(); IsPartner(a.get()) && fits(a.get())) {
				return a;
			}
			const auto   player = RE::PlayerCharacter::GetSingleton();
			RE::ActorPtr best;
			for (const auto& c : FindNearby(IsPartner)) {
				if (auto a = c.handle.get(); a && fits(a.get()) && player->GetDistance(a.get()) < reach) {
					reach = player->GetDistance(a.get());
					best = std::move(a);
				}
			}
			return best;
		}
		RE::ActorPtr SittingPartner() { return ClosestPartner(600, Sitting); }

		/// Which way someone is lying, hips to head; nothing unless they have finished lying down.
		std::optional<Vec3> Lying(RE::Actor* a)
		{
			const auto state = a && !a->IsInRagdollState() ? a->AsActorState()->GetSitSleepState() : RE::SIT_SLEEP_STATE::kIsSitting;
			if (state != RE::SIT_SLEEP_STATE::kIsSleeping && state != RE::SIT_SLEEP_STATE::kNormal) {
				return {};
			}
			const auto root = a->Get3D(false);
			const auto hips = root ? root->GetObjectByName(kCom) : nullptr;
			const auto head = root ? root->GetObjectByName("NPC Head [Head]") : nullptr;
			if (!hips || !head) {
				return {};
			}
			const auto along = From(head->world.translate - hips->world.translate);
			if (std::hypot(along.x, along.y) < 25 || std::abs(along.z) > 30) {
				return {};
			}
			return along;
		}
		/// The partner lying next to the player.
		RE::ActorPtr BedPartner()
		{
			return ClosestPartner(250, [](RE::Actor* a) { return Lying(a).has_value(); });
		}

		/// Common to every way of starting. `place` decides where once both skeletons are known.
		template <class F>
		bool Begin(int index, const RE::ActorPtr& partner, Mode mode, F place)
		{
			const auto player = RE::PlayerCharacter::GetSingleton();
			if (st.active) {
				return false;
			}
			if (index < 0 || index >= static_cast<int>(poses.size())) {
				Say("That animation is missing. Check the poses folder.");
				return false;
			}
			if (BusyWithHsf()) {
				Say("Finish being carried first.");
				return false;
			}
			if (const auto why = WhyNot(player, mode == Mode::kBed); !why.empty()) {
				Say(why + ".");
				return false;
			}
			if (!partner || partner.get() == player) {
				Say("No snuggle partner nearby. Cast Snuggle Partner on someone to choose them.");
				return false;
			}
			if (const auto why = WhyNot(partner.get(), mode != Mode::kOwn); !why.empty()) {
				Say(why + ".");
				return false;
			}
			if (partner->IsHostileToActor(player) || player->GetDistance(partner.get()) > kReach) {
				Say("They are hostile or too far away.");
				return false;
			}
			State next;
			next.pose = index;
			next.mode = mode;
			next.startedAt = player->GetPosition();
			next.habitKey = HabitKey(partner->GetDisplayFullName());
			const std::array<RE::Actor*, 2> who{ partner.get(), player };
			for (int i = 0; i < 2; ++i) {
				auto& p = next.people[i];
				p.handle = who[i]->GetHandle();
				p.name = who[i]->GetDisplayFullName();
				Bind(p, who[i], poses[index], i);
			}
			if (!place(next)) {
				return false;
			}
			st = std::move(next);
			LoadPlacement();
			LoadAdjustments();
			for (auto& p : st.people) {
				p.from = p.now = Snapshot(p);
				if (settings.hideWeapons) {
					Hide(p);
				}
			}
			if (mode != Mode::kBed) {
				LockControls(true);
				st.rooted = true;
			}
			if (st.rooted) {
				CallActor(partner.get(), "SetDontMove", true);
			}
			st.last = Clock::now();
			st.active = true;
			anyActive = true;
			Say(std::format("{} with {}", poses[index].name, partner->GetDisplayFullName()), mode != Mode::kBed);
			return true;
		}

		void DoStart(int index, const std::optional<RE::ActorHandle>& chosen, Spot spot)
		{
			Lock l(lock);
			const auto partner = AnyPartner(chosen);
			if (index < 0 && partner) {
				index = UsualPoseOf(HabitOf(HabitKey(partner->GetDisplayFullName())));
			}
			Begin(std::max(index, 0), partner, Mode::kOwn, [&](State& s) { return ChooseSpot(s, poses[s.pose], spot); });
		}

		Xform LiveCom(const Person& p) { return p.comParent.World() * p.live[0]; }

		/// The partner keeps their seat; the surface is worked out from where their hips already are.
		void DoSeat()
		{
			Lock       l(lock);
			const auto partner = SittingPartner();
			if (!partner) {
				Say("They need to be sitting down first.");
				return;
			}
			const auto com = partner->Get3D(false) ? partner->Get3D(false)->GetObjectByName(kCom) : nullptr;
			const bool chair = com && com->world.translate.z - partner->GetPositionZ() > 25;
			const int  index = PoseById(chair ? "lap_seat" : "lap_sit");
			Begin(index, partner, Mode::kSeat, [&](State& s) {
				const auto& his = poses[index].actors[0];
				const auto  at = LiveCom(s.people[0]);
				s.base = Upright(To(at.pos), partner->GetAngleZ());
				s.base.pos = s.base.pos - s.base.rot * (his.pos * SizeOf(s.people[0]));
				s.spotKey = chair ? "seat" : "ground_seat";
				s.spotName = partner->GetDisplayFullName() + "'s seat"s;
				return true;
			});
		}

		/// Lays ours over whatever lying-down animation is playing, in the same spot and direction.
		/// False until both are lying down: the follower often has to walk over first.
		/// With `invite`, a partner who is only standing nearby gets in as well.
		bool DoBed(bool invite)
		{
			const auto player = RE::PlayerCharacter::GetSingleton();
			const auto along = Lying(player);
			auto       partner = along ? BedPartner() : RE::ActorPtr{};
			const bool joining = along && !partner && invite;
			if (joining) {
				partner = ClosestPartner(500, [](RE::Actor* a) {
					return a->AsActorState()->GetSitSleepState() == RE::SIT_SLEEP_STATE::kNormal && !a->IsMoving() && a->Get3D(false) && a->Get3D(false)->GetObjectByName(kCom) && !Lying(a);
				});
			}
			if (!partner) {
				return false;
			}
			const auto habit = HabitOf(HabitKey(partner->GetDisplayFullName()));
			int        index = PoseById(habit.pose.empty() ? settings.spoonPose : habit.pose);
			if (index < 0) {
				std::vector<int> lying;
				for (int i = 0; i < static_cast<int>(poses.size()); ++i) {
					if (poses[i].surface == "lying" && !poses[i].id.ends_with(kOther)) {
						lying.push_back(i);
					}
				}
				index = lying.empty() ? -1 : lying[static_cast<std::size_t>(Clock::now().time_since_epoch().count() / 1000) % lying.size()];
			}
			if (index >= 0) {  // unless a side was asked for, stay where they are rather than passing through each other
				const auto  hips = [](RE::Actor* a) { return From(a->Get3D(false)->GetObjectByName(kCom)->world.translate); };
				const auto  apart = hips(player) - hips(partner.get());
				const float live = (apart.x * along->y - apart.y * along->x) / std::hypot(along->x, along->y);  // player to the right: positive
				if (habit.side || std::abs(live) > 4) {
					index = OnSide(index, habit.side ? habit.side == 1 : live > 0);
				}
			}
			Begin(index, partner, Mode::kBed, [&](State& s) {
				const auto a = LiveCom(s.people[0]).pos, b = LiveCom(s.people[1]).pos;
				Vec3       at = !joining && Length(a - b) < 90 ? Lerp(a, b, 0.5f) : b;  // between the two, if they are side by side already
				at.z = b.z - 10.5f * SizeOf(s.people[1]);
				s.base = { AxisAngle({ 0, 0, 1 }, -std::atan2(along->x, along->y)), at, 1 };
				s.spotKey = "bedroll";
				s.spotName = "Your bed";
				s.rooted = joining;
				s.inFurniture = player->AsActorState()->GetSitSleepState() != RE::SIT_SLEEP_STATE::kNormal;
				return true;
			});
			return true;
		}

		/// Kaidan - Immersive Features notes what its bedroll is being used for: 1 sit, 2 lie down, 3 spoon.
		/// Its outdoor tent goes straight to spooning without asking, so the button alone would miss that.
		float ImmersiveFeatures()
		{
			static const auto mode = RE::TESDataHandler::GetSingleton()->LookupForm<RE::TESGlobal>(0x3B01B3, "Kaidan - Immersive Features.esp");
			return mode ? mode->value : 0;
		}

		std::atomic<Clock::rep> spoonUntil{ 0 };  // "spoon" was chosen; the player has until then to lie down

		/// Called every frame: starts bedroll snuggles once both have actually lain down.
		void Watch()
		{
			static Clock::time_point next;
			static Clock::time_point since;            // the player lay down
			static bool              handled{}, chosen{}, lying{};  // for this lie-down: already started once; "spoon" was the choice
			const auto               now = Clock::now();
			if (now < next) {
				return;
			}
			next = now + 250ms;
			Lock       l(lock);
			const auto player = RE::PlayerCharacter::GetSingleton();
			if (st.active || !player || !player->Is3DLoaded()) {
				return;
			}
			if (!Lying(player)) {
				handled = chosen = lying = false;
				return;
			}
			if (!lying) {
				lying = true;
				since = now;
			}
			if (now.time_since_epoch().count() < spoonUntil.exchange(0)) {
				chosen = true;
				handled = false;
			}
			const float kaidan = ImmersiveFeatures();
			if (!handled && (chosen || settings.onLyingDown || (settings.takeOverSpoon && kaidan == 3))) {
				// Someone already on their way gets to walk over and lie down by themselves.
				const bool invite = settings.onLyingDown && settings.joinMe && !chosen && now - since > (kaidan == 0 ? 4s : 15s);
				handled = true;  // once only, even if it fails, so stopping it by hand leaves the other mod's animation alone
				handled = DoBed(invite);
			}
		}

		// ---- hooks ------------------------------------------------------------
		// The game's animation runs first; ours is written straight over it.
		void AfterAnimation(RE::Actor* actor)
		{
			if (!anyActive) {
				return;
			}
			Lock l(lock);
			for (auto& p : st.people) {
				if (st.active && p.root && p.comLocal && p.handle == actor->GetHandle() && actor->Get3D(false) == p.root.get()) {
					Observe(p);
					Write(p);
				}
			}
		}

		struct NpcAnimation
		{
			static void Thunk(RE::Character* a, float dt)
			{
				func(a, dt);
				AfterAnimation(a);
			}
			static inline REL::Relocation<decltype(Thunk)> func;
		};
		struct PlayerAnimation
		{
			static void Thunk(RE::PlayerCharacter* a, float dt)
			{
				func(a, dt);
				AfterAnimation(a);
			}
			static inline REL::Relocation<decltype(Thunk)> func;
		};
		// The camera updates once per frame on the main thread after everyone has moved.
		template <class T>
		struct CameraUpdate
		{
			static void Thunk(T* state, RE::BSTSmartPointer<RE::TESCameraState>& next)
			{
				try {
					Watch();
					if (anyActive) {
						Advance();
					}
				} catch (const std::exception& e) {
					Lock l(lock);
					Release(true);
					Say("Stopped: "s + e.what());
				}
				func(state, next);
			}
			static inline REL::Relocation<decltype(Thunk)> func;
		};

		// ---- the "spoon" button in other mods' bedroll menus ----------------------
		/// Stands in for a message box's own callback: passes the choice on, then checks what was chosen.
		class Listener final : public RE::IMessageBoxCallback
		{
		public:
			TES_HEAP_REDEFINE_NEW();
			Listener(RE::BSTSmartPointer<RE::IMessageBoxCallback> original, std::vector<std::string> buttons, std::uint8_t offset) :
				original(std::move(original)), buttons(std::move(buttons)), offset(offset)
			{}
			void operator()(std::uint8_t button) override
			{
				if (original) {
					(*original)(button);
				}
				Lock              l(lock);
				const std::size_t i = static_cast<std::uint8_t>(button - offset);
				if (settings.takeOverSpoon && i < buttons.size() && Contains(buttons[i], settings.spoonWord)) {
					logger::info("\"{}\" chosen; waiting for you to lie down", buttons[i]);
					spoonUntil = (Clock::now() + 25s).time_since_epoch().count();
				}
			}

			RE::BSTSmartPointer<RE::IMessageBoxCallback> original;
			std::vector<std::string>                     buttons;
			std::uint8_t                                 offset;
		};
		struct BoxMessage
		{
			static RE::UI_MESSAGE_RESULTS Thunk(RE::MessageBoxMenu* menu, RE::UIMessage& message)
			{
				const auto result = func(menu, message);
				Lock       l(lock);
				const auto box = settings.takeOverSpoon ? RE::MessageBoxMenu::GetCurrentMessageBoxData() : nullptr;
				if (box && box->callback && !settings.spoonWord.empty()) {
					std::vector<std::string> buttons;
					for (const auto& b : box->buttonText) {
						buttons.emplace_back(b.c_str() ? b.c_str() : "");
					}
					const bool wanted = std::ranges::any_of(buttons, [](const auto& b) { return Contains(b, settings.spoonWord); });
					if (wanted && box->callback.get() != ours) {
						const auto listener = new Listener(box->callback, std::move(buttons), box->buttonPressOffset);
						box->callback = RE::BSTSmartPointer<RE::IMessageBoxCallback>{ listener };
						ours = listener;
					}
				}
				return result;
			}
			static inline REL::Relocation<decltype(Thunk)> func;
			static inline RE::IMessageBoxCallback*         ours{};
		};

		class RoomAnswer final : public RE::IMessageBoxCallback
		{
		public:
			TES_HEAP_REDEFINE_NEW();
			void operator()(std::uint8_t button) override
			{
				if (button == 0) {
					Later([] { DoSeat(); });
				}
			}
		};

		// ---- the partner spell ----------------------------------------------------
		RE::SpellItem* PartnerSpell()
		{
			return RE::TESDataHandler::GetSingleton()->LookupForm<RE::SpellItem>(0x801, "EmbersAndEmbraces.esp");
		}

		/// Under the crosshair, or else whoever is closest to where the player is facing.
		RE::ActorPtr Aimed()
		{
			if (auto a = LookedAt()) {
				return a;
			}
			const auto   player = RE::PlayerCharacter::GetSingleton();
			const float  z = player->GetAngleZ(), x = player->GetAngleX();
			const Vec3   facing{ std::sin(z) * std::cos(x), std::cos(z) * std::cos(x), -std::sin(x) };
			RE::ActorPtr best;
			float        closest = 0.94f;  // cosine of 20 degrees
			for (const auto& h : RE::ProcessLists::GetSingleton()->highActorHandles) {
				auto a = h.get();
				if (!a || a->IsPlayerRef() || player->GetDistance(a.get()) > 1500) {
					continue;
				}
				const auto to = From(a->GetPosition() - player->GetPosition());
				const auto length = Length(to);
				if (const float c = length > 1 ? (to.x * facing.x + to.y * facing.y + to.z * facing.z) / length : 0; c > closest) {
					closest = c;
					best = std::move(a);
				}
			}
			return best;
		}

		void TogglePartner(RE::Actor* a)
		{
			if (!a) {
				Say("Look at someone and cast it again.");
				return;
			}
			const std::string name = a->GetDisplayFullName();
			if (std::erase(chosenPartners, a->GetFormID())) {
				Say(name + (IsPartner(a) ? " is still a partner because of your settings." : " is no longer your snuggle partner."));
			} else if (IsPartner(a)) {
				Say(name + " is already your snuggle partner.");
			} else if (const auto why = WhyNot(a, true); !why.empty()) {
				Say(why + ".");
			} else if (a->IsHostileToActor(RE::PlayerCharacter::GetSingleton())) {
				Say(name + " would rather fight you.");
			} else {
				chosenPartners.push_back(a->GetFormID());
				Say(name + " is now your snuggle partner.");
			}
		}

		class Casting final : public RE::BSTEventSink<RE::TESSpellCastEvent>
		{
		public:
			RE::BSEventNotifyControl ProcessEvent(const RE::TESSpellCastEvent* e, RE::BSTEventSource<RE::TESSpellCastEvent>*) override
			{
				if (e && e->object && e->object->IsPlayerRef()) {
					if (const auto spell = PartnerSpell(); spell && spell->GetFormID() == e->spell) {
						Later([] {
							Lock l(lock);
							TogglePartner(Aimed().get());
						});
					}
				}
				return RE::BSEventNotifyControl::kContinue;
			}
		};

		class Keys final : public RE::BSTEventSink<RE::InputEvent*>
		{
		public:
			RE::BSEventNotifyControl ProcessEvent(RE::InputEvent* const* events, RE::BSTEventSource<RE::InputEvent*>*) override
			{
				for (auto e = events ? *events : nullptr; e; e = e->next) {
					const auto b = e->AsButtonEvent();
					if (!b || !b->IsDown() || b->GetDevice() != RE::INPUT_DEVICE::kKeyboard) {
						continue;
					}
					Lock l(lock);
					const auto ui = RE::UI::GetSingleton();
					if (b->GetIDCode() != settings.hotkey || !ui || ui->GameIsPaused() || ui->IsMenuOpen(RE::Console::MENU_NAME) ||
						ui->IsMenuOpen(RE::DialogueMenu::MENU_NAME)) {
						continue;
					}
					if (st.active) {
						Stop();
					} else if (Lying(RE::PlayerCharacter::GetSingleton())) {
						Later([] {
							Lock l(lock);
							if (!st.active && !DoBed(true)) {
								Say("No snuggle partner close enough to join you.");
							}
						});
					} else if (PartnerIsSitting()) {
						AskForRoom();
					} else {
						Start(-1, std::nullopt, Spot::kAuto);
					}
				}
				return RE::BSEventNotifyControl::kContinue;
			}
		};
	}

	// ---- public ---------------------------------------------------------------
	void Install()
	{
		NpcAnimation::func = REL::Relocation<std::uintptr_t>{ RE::VTABLE_Character[0] }.write_vfunc(0x7D, NpcAnimation::Thunk);
		PlayerAnimation::func = REL::Relocation<std::uintptr_t>{ RE::VTABLE_PlayerCharacter[0] }.write_vfunc(0x7D, PlayerAnimation::Thunk);
		const auto camera = []<class T>(std::type_identity<T>, REL::VariantID table) {
			CameraUpdate<T>::func = REL::Relocation<std::uintptr_t>{ table }.write_vfunc(0x3, CameraUpdate<T>::Thunk);
		};
		camera(std::type_identity<RE::ThirdPersonState>{}, RE::VTABLE_ThirdPersonState[0]);
		camera(std::type_identity<RE::FirstPersonState>{}, RE::VTABLE_FirstPersonState[0]);
		camera(std::type_identity<RE::FreeCameraState>{}, RE::VTABLE_FreeCameraState[0]);
		camera(std::type_identity<RE::FurnitureCameraState>{}, RE::VTABLE_FurnitureCameraState[0]);
		camera(std::type_identity<RE::AutoVanityState>{}, RE::VTABLE_AutoVanityState[0]);
		BoxMessage::func = REL::Relocation<std::uintptr_t>{ RE::VTABLE_MessageBoxMenu[0] }.write_vfunc(0x4, BoxMessage::Thunk);
		static Keys keys;
		RE::BSInputDeviceManager::GetSingleton()->AddEventSink(&keys);
		static Casting casting;
		RE::ScriptEventSourceHolder::GetSingleton()->AddEventSink<RE::TESSpellCastEvent>(&casting);
		if (!PartnerSpell()) {
			logger::error("EmbersAndEmbraces.esp is not enabled: no partner spell. Partners can still be chosen in the menu");
		}
		logger::info("Hooks installed");
	}

	void LoadFiles()
	{
		Lock l(lock);
		poses.clear();
		std::error_code ec;
		for (const auto& f : std::filesystem::directory_iterator(kDir / "poses", ec)) {
			if (f.path().extension() != ".json") {
				continue;
			}
			try {
				auto p = LoadPose(f.path());
				if (std::ranges::any_of(poses, [&](const Pose& o) { return o.id == p.id; })) {
					throw std::runtime_error("another animation already uses the id " + p.id);
				}
				poses.push_back(std::move(p));
			} catch (const std::exception& e) {
				Say("Skipped an animation: "s + e.what(), false);
			}
		}
		for (std::size_t i = 0, n = poses.size(); i < n; ++i) {
			if (const auto id = poses[i].id + std::string(kOther); poses[i].surface == "lying" && PoseById(id) < 0) {
				poses.push_back(Mirror(poses[i], id, poses[i].name + " (other side)"));
			}
		}
		std::ranges::sort(poses, {}, &Pose::name);
		logger::info("{} animations loaded", poses.size());

		// defaults.json comes with the mod and is never written to; settings.json holds the player's own choices.
		for (const auto file : { "defaults.json", "settings.json" }) try {
			if (std::ifstream in(kDir / file); in) {
				const auto j = nlohmann::json::parse(in);
				settings.partners = j.value("partners", settings.partners);
				settings.anyFollower = j.value("anyFollower", settings.anyFollower);
				settings.hotkey = j.value("hotkey", settings.hotkey);
				settings.fade = std::clamp(j.value("fadeSeconds", settings.fade), 0.0f, 5.0f);
				settings.motion = std::clamp(j.value("motion", settings.motion), 0.0f, 3.0f);
				settings.hideWeapons = j.value("hideWeapons", settings.hideWeapons);
				settings.perPartner = j.value("perPartner", settings.perPartner);
				settings.takeOverSpoon = j.value("takeOverSpoon", settings.takeOverSpoon);
				settings.spoonWord = j.value("spoonWord", settings.spoonWord);
				settings.spoonPose = j.value("spoonPose", settings.spoonPose);
				settings.onLyingDown = j.value("onLyingDown", settings.onLyingDown);
				settings.joinMe = j.value("joinMe", settings.joinMe);
				const auto people = j.value("habits", nlohmann::json::object());
				for (const auto& [k, h] : people.items()) {
					const auto& at = h.at("shift");
					habits[k] = { h.value("animation", ""), std::clamp(h.value("side", 0), 0, 2), { at.at(0), at.at(1), at.at(2) }, h.value("turn", 0.0f) };
				}
				const auto spots = j.value("spots", nlohmann::json::object());
				for (const auto& [k, v] : spots.items()) {
					placements[k] = { { v.at(0), v.at(1), v.at(2) }, v.at(3) };
				}
			}
		} catch (const std::exception& e) {
			Say("Settings file ignored: "s + e.what(), false);
		}
	}

	void ResetAll(bool touchGame)
	{
		Lock l(lock);
		if (touchGame) {
			Release(true);
		}
		st = {};
		anyActive = false;
	}

	void GiveSpell()
	{
		const auto player = RE::PlayerCharacter::GetSingleton();
		if (const auto spell = PartnerSpell(); spell && player && !player->HasSpell(spell)) {
			player->AddSpell(spell);
		}
	}

	std::vector<Known> Partners()
	{
		Lock               l(lock);
		std::vector<Known> out;
		const auto         has = [&](const std::string& key) { return std::ranges::contains(out, key, &Known::key); };
		const auto         player = RE::PlayerCharacter::GetSingleton();
		const auto         add = [&](RE::Actor* a) {
            Known k{ Describe(a), a->GetFormID() };
            k.key = HabitKey(k.name);
            k.chosen = std::ranges::contains(chosenPartners, k.id);
            k.always = AlwaysPartner(a);
            k.close = a->Is3DLoaded() && player->GetDistance(a) < kReach && WhyNot(a, true).empty();
            if (!has(k.key)) {
                out.push_back(std::move(k));
            }
		};
		for (const auto id : chosenPartners) {
			if (const auto a = RE::TESForm::LookupByID<RE::Actor>(id)) {
				add(a);
			} else {
				Known k;
				k.name = "Someone no longer in the game";
				k.id = id;
				k.key = std::to_string(id);
				k.chosen = true;
				out.push_back(std::move(k));
			}
		}
		for (const auto& c : FindNearby(IsPartner)) {
			if (const auto a = c.handle.get()) {
				add(a.get());
			}
		}
		for (const auto& n : AlwaysNames()) {
			if (!has(n)) {
				Known k;
				k.name = k.key = n;
				k.always = true;
				out.push_back(std::move(k));
			}
		}
		std::ranges::sort(out, {}, &Known::name);
		return out;
	}
	std::vector<Known> PossiblePartners()
	{
		Lock               l(lock);
		std::vector<Known> out;
		for (const auto& c : FindNearby([](RE::Actor* a) { return !IsPartner(a); })) {
			if (const auto a = c.handle.get()) {
				out.push_back({ c, a->GetFormID() });
			}
		}
		return out;
	}
	Habit GetHabit(const std::string& key)
	{
		Lock l(lock);
		return HabitOf(key);
	}
	void SetHabit(const std::string& key, const Habit& h)
	{
		Lock l(lock);
		if (h == Habit{}) {
			habits.erase(key);
		} else {
			habits[key] = h;
		}
	}
	void SaveHabits()
	{
		Lock l(lock);
		SaveSettings();
	}
	int UsualPose(const std::string& key)
	{
		Lock l(lock);
		auto h = HabitOf(key);
		if (h.pose.empty()) {
			h.pose = settings.spoonPose;
		}
		return UsualPoseOf(h);
	}
	void SetPartner(RE::FormID id, bool on)
	{
		Later([=] {
			Lock l(lock);
			if (on != std::ranges::contains(chosenPartners, id)) {
				if (const auto a = RE::TESForm::LookupByID<RE::Actor>(id)) {
					TogglePartner(a);
				} else {
					std::erase(chosenPartners, id);
				}
			}
		});
	}

	std::vector<Pose> Poses()
	{
		Lock l(lock);
		return poses;
	}
	std::vector<Candidate> Nearby()
	{
		Lock l(lock);
		return FindNearby(IsPartner);
	}
	Settings GetSettings()
	{
		Lock l(lock);
		return settings;
	}
	void SetSettings(const Settings& s)
	{
		Lock l(lock);
		settings = s;
		SaveSettings();
	}
	std::string Status()
	{
		Lock l(lock);
		return status;
	}

	View GetView()
	{
		Lock l(lock);
		View v;
		if (const auto player = RE::PlayerCharacter::GetSingleton()) {
			v.playerFemale = IsFemale(player);
			v.playerSize = HeightOf(player);
		}
		v.habitKey = st.habitKey;
		v.active = st.active;
		v.ending = st.ending;
		if (st.active) {
			v.poseIndex = st.pose;
			v.poseId = poses[st.pose].id;
			v.partnerName = st.people[st.swapped ? 1 : 0].name;
			v.spotName = st.spotName;
			for (int i = 0; i < 2; ++i) {
				v.actorName[i] = st.people[i].name;
				if (const auto a = st.people[i].handle.get(); a && a->GetActorBase()) {
					v.female[i] = a->GetActorBase()->GetSex() == RE::SEX::kFemale;
				}
				v.role[i] = poses[st.pose].actors[i].role;
				v.skeleton[i] = st.people[i].skel;
				v.world[i] = st.people[i].now.world;
				v.eyesClosed[i] = st.people[i].eyes == 1;
			}
			v.adjust = st.adjust;
			v.placement = st.placement;
			v.swapped = st.swapped;
			v.unsaved = !(st.adjust == st.saved) || !(st.placement == st.savedPlacement);
		}
		return v;
	}

	void Start(int pose, std::optional<RE::ActorHandle> partner, Spot spot)
	{
		Later([=] { DoStart(pose, partner, spot); });
	}
	bool PartnerIsSitting()
	{
		Lock l(lock);
		return static_cast<bool>(SittingPartner());
	}
	void AskForRoom()
	{
		Later([] {
			Lock       l(lock);
			const auto partner = SittingPartner();
			if (st.active || !partner) {
				return;
			}
			const auto text = std::format("{} is sitting down.", partner->GetDisplayFullName());
			RE::BSTArray<RE::BSString> buttons;
			buttons.push_back("Is there room for me?");
			buttons.push_back("Maybe later");
			RE::MessageBoxMenu::Create(RE::BSString(text.c_str()), RE::BSTSmartPointer<RE::IMessageBoxCallback>{ new RoomAnswer }, 0,
				static_cast<RE::WARNING_TYPES>(0), static_cast<RE::UI_DEPTH_PRIORITY>(10), buttons);
		});
	}
	void ChangePose(int pose)
	{
		Later([=] {
			Lock l(lock);
			if (st.active && pose >= 0 && pose < static_cast<int>(poses.size())) {
				SetPose(pose);
			}
		});
	}
	void Stop()
	{
		Later([] {
			Lock l(lock);
			Release(false);
		});
	}
	void SwapRoles()
	{
		Later([] {
			Lock l(lock);
			if (st.active && !st.ending) {
				std::swap(st.people[0], st.people[1]);
				st.swapped = !st.swapped;
				SetPose(st.pose);
			}
		});
	}
	void SetAdjust(const PoseAdjust& a)
	{
		Lock l(lock);
		st.adjust = a;
	}
	void SetPlacement(const Placement& p)
	{
		Lock l(lock);
		st.placement = p;
	}
	void Save()
	{
		Lock l(lock);
		if (!st.active) {
			return;
		}
		try {
			SaveAdjust(AdjustFile(settings.perPartner), st.adjust);
			placements[st.spotKey] = st.placement;
			SaveSettings();
			st.saved = st.adjust;
			st.savedPlacement = st.placement;
			Say("Adjustments saved.", false);
		} catch (const std::exception& e) {
			Say("Could not save: "s + e.what());
		}
	}
	void Revert()
	{
		Lock l(lock);
		st.adjust = st.saved;
		st.placement = st.savedPlacement;
	}
	void SaveAsNew(std::string name)
	{
		Lock l(lock);
		if (!st.active || name.empty()) {
			return;
		}
		std::string id = "my_";
		for (const unsigned char c : name) {
			id += std::isalnum(c) && c < 128 ? static_cast<char>(std::tolower(c)) : '_';
		}
		const auto taken = [&](const std::string& s) { return std::ranges::any_of(poses, [&](const Pose& p) { return p.id == s; }); };
		const auto stem = id;
		for (int n = 2; taken(id); ++n) {
			id = std::format("{}_{}", stem, n);
		}
		try {
			auto baked = Bake({ &st.people[0].skel, &st.people[1].skel }, poses[st.pose], st.adjust, id, name);
			SavePose(kDir / "poses" / (id + ".json"), baked);
			poses.push_back(std::move(baked));  // at the end, so positions of the others stay valid
			Say("Saved as a new animation: " + name, false);
		} catch (const std::exception& e) {
			Say("Could not save: "s + e.what());
		}
	}
	void Rescue()
	{
		Later([] {
			Lock l(lock);
			Release(true);
			LockControls(false);
			for (const auto& h : RE::ProcessLists::GetSingleton()->highActorHandles) {
				if (const auto a = h.get(); a && a->IsPlayerTeammate()) {
					CallActor(a.get(), "SetDontMove", false);
				}
			}
			Say("Everyone can move again.");
		});
	}
	void KeepAlive()
	{
		const auto age = Clock::now().time_since_epoch().count() - lastTick.load();
		if (anyActive && Clock::duration(age) > 60ms && !taskQueued.exchange(true)) {
			SKSE::GetTaskInterface()->AddTask([] {
				taskQueued = false;
				Advance();
			});
		}
	}

	// A save made mid-snuggle would otherwise load with controls off and the partner rooted.
	void RegisterSerialization()
	{
		const auto s = SKSE::GetSerializationInterface();
		s->SetUniqueID('EMBR');
		s->SetSaveCallback([](SKSE::SerializationInterface* i) {
			Lock l(lock);
			if (st.active && st.rooted) {
				const auto       a = st.people[st.swapped ? 1 : 0].handle.get();
				const RE::FormID id = a ? a->GetFormID() : 0;
				if (i->OpenRecord('ACTV', 1)) {
					i->WriteRecordData(id);
				}
			}
			if (!chosenPartners.empty() && i->OpenRecord('PART', 1)) {
				for (const auto id : chosenPartners) {
					i->WriteRecordData(id);
				}
			}
		});
		s->SetLoadCallback([](SKSE::SerializationInterface* i) {
			std::uint32_t type, version, length;
			while (i->GetNextRecordInfo(type, version, length)) {
				RE::FormID old = 0, now = 0;
				for (; type == 'PART' && length >= sizeof(old) && i->ReadRecordData(old); length -= sizeof(old)) {
					if (i->ResolveFormID(old, now)) {
						Lock l(lock);
						chosenPartners.push_back(now);
					}
				}
				if (type == 'ACTV' && i->ReadRecordData(old)) {
					const bool ok = i->ResolveFormID(old, now);
					Later([=] {
						LockControls(false);
						if (const auto a = ok ? RE::TESForm::LookupByID<RE::Actor>(now) : nullptr) {
							CallActor(a, "SetDontMove", false);
						}
					});
				}
			}
		});
		s->SetRevertCallback([](SKSE::SerializationInterface*) {
			ResetAll(false);
			Lock l(lock);
			chosenPartners.clear();
		});
	}
}
