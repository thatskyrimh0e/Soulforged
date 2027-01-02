#include "Menu.h"

#include "Palette.h"
#include "Scene.h"
#include "Texture.h"

#include <atomic>
#include <condition_variable>
#include <filesystem>
#include <mutex>
#include <thread>

#include <SKSEMenuFramework.h>

namespace Snuggle::Menu
{
	namespace
	{
		namespace ui = ImGuiMCP;
		namespace draw = ImGuiMCP::ImDrawListManager;
		const std::filesystem::path kFigures{ "Data/SKSE/Plugins/EmbersAndEmbraces/figures" };

		// ---- drawing the two people, away from the game's threads ---------------
		struct Request
		{
			std::array<Skeleton, 2>           skeleton;
			std::array<std::vector<Xform>, 2> world;
			std::array<bool, 2>               female{}, eyesClosed{};
			std::array<bool, 2>               partner{};  // wears the partner's colours
			ViewCamera                        camera;
			int                               width{}, height{};
		};

		class Painter
		{
		public:
			bool Ready() const { return ready; }
			void Load()
			{
				try {
					figures = { LoadFigure(kFigures / "male.fig"), LoadFigure(kFigures / "female.fig") };
					stock = LoadSkeleton(kFigures / "skeleton.json");
					ready = true;
					std::thread([this] { Run(); }).detach();
				} catch (const std::exception& e) {
					logger::error("Live view: {}", e.what());
				}
			}
			const Skeleton& Stock() const { return stock; }
			void            Ask(Request r)
			{
				{
					std::lock_guard l(lock);
					wanted = std::move(r);
				}
				wake.notify_one();
			}
			/// Uploads the newest finished picture and returns its texture.
			void* Picture()
			{
				std::lock_guard l(lock);
				if (fresh) {
					fresh = false;
					if (const auto renderer = RE::BSGraphics::Renderer::GetSingleton()) {
						auto& d = renderer->GetRuntimeData();
						texture = UploadPixels(d.forwarder, d.context, done.pixels.data(), done.width, done.height);
					}
				}
				return texture;
			}

		private:
			void Run()
			{
				Canvas canvas;
				for (;;) {
					Request r;
					{
						std::unique_lock l(lock);
						wake.wait(l, [&] { return wanted.has_value(); });
						r = std::move(*wanted);
						wanted.reset();
					}
					canvas.Begin(r.width, r.height);
					for (int i = 0; i < 2; ++i) {
						const auto& f = figures[r.female[i] ? 1 : 0];
						canvas.Draw(f, Skin(f, r.skeleton[i], r.world[i]), r.camera, WithEyes(r.partner[i] ? kPartnerColours : kPlayerColours, r.eyesClosed[i]));
					}
					canvas.Ground(r.camera);
					std::lock_guard l(lock);
					done.width = canvas.width;
					done.height = canvas.height;
					done.pixels.swap(canvas.pixels);
					fresh = true;
				}
			}

			std::atomic<bool>       ready{ false };
			std::array<Figure, 2>   figures;
			Skeleton                stock;
			std::mutex              lock;
			std::condition_variable wake;
			std::optional<Request>  wanted;
			Canvas                  done;
			bool                    fresh{};
			void*                   texture{};
		};
		Painter painter;

		// ---- what can be adjusted -------------------------------------------------
		struct Slide
		{
			const char* label;
			const char* bone;
			int         axis;  // 0 x, 1 y, 2 z
			float       sign, low, high;
		};
		struct Part
		{
			const char*        label;
			int                limb;  // kLimbs index, or -1
			std::vector<Slide> slides;
		};
		const std::vector<Part>& Parts()
		{
			static const std::vector<Part> parts = [] {
				std::vector<Part> p{
					{ "Whole body", -1, {} },
					{ "Head and neck", -1, { { "Nod down / up", "NPC Head [Head]", 0, 1, -45, 45 }, { "Look right / left", "NPC Head [Head]", 2, 1, -60, 60 }, { "Tilt left / right", "NPC Head [Head]", 1, 1, -40, 40 }, { "Neck forward / back", "NPC Neck [Neck]", 0, 1, -40, 40 }, { "Neck turn", "NPC Neck [Neck]", 2, 1, -40, 40 } } },
					{ "Back", -1, { { "Curl in / arch", "NPC Spine1 [Spn1]", 0, 1, -35, 35 }, { "Lean left / right", "NPC Spine1 [Spn1]", 1, 1, -30, 30 }, { "Twist right / left", "NPC Spine1 [Spn1]", 2, 1, -35, 35 }, { "Chest in / out", "NPC Spine2 [Spn2]", 0, 1, -30, 30 } } },
				};
				const auto arm = [](const char* name, int limb, float out, const char* clav, const char* upper, const char* fore, const char* hand) {
					return Part{ name, limb, { { "Shoulder down / up", clav, 1, out, -25, 25 }, { "Shoulder back / forward", clav, 0, -1, -25, 25 }, { "Arm back / forward", upper, 0, -1, -90, 90 }, { "Arm in / out", upper, 1, out, -60, 90 }, { "Elbow direction", upper, 2, -out, -80, 80 },
												{ "Elbow straighten / bend", fore, 0, -1, -90, 90 }, { "Wrist back / toward palm", hand, 0, 1, -60, 60 }, { "Hand turn", hand, 2, 1, -80, 80 }, { "Hand tilt", hand, 1, 1, -35, 35 } } };
				};
				const auto leg = [](const char* name, int limb, float out, const char* thigh, const char* calf, const char* foot) {
					return Part{ name, limb, { { "Leg back / forward", thigh, 0, -1, -70, 90 }, { "Leg in / out", thigh, 1, out, -40, 60 }, { "Knee direction", thigh, 2, -out, -45, 45 }, { "Knee straighten / bend", calf, 0, 1, -90, 90 }, { "Toes up / pointed", foot, 0, 1, -45, 45 }, { "Foot turn", foot, 2, 1, -35, 35 } } };
				};
				p.push_back(arm("Left arm and hand", kLeftHand, 1, "NPC L Clavicle [LClv]", "NPC L UpperArm [LUar]", "NPC L Forearm [LLar]", "NPC L Hand [LHnd]"));
				p.push_back(arm("Right arm and hand", kRightHand, -1, "NPC R Clavicle [RClv]", "NPC R UpperArm [RUar]", "NPC R Forearm [RLar]", "NPC R Hand [RHnd]"));
				p.push_back(leg("Left leg", kLeftFoot, 1, "NPC L Thigh [LThg]", "NPC L Calf [LClf]", "NPC L Foot [Lft ]"));
				p.push_back(leg("Right leg", kRightFoot, -1, "NPC R Thigh [RThg]", "NPC R Calf [RClf]", "NPC R Foot [Rft ]"));
				return p;
			}();
			return parts;
		}

		/// Joints that can be clicked in the view.
		struct Handle { const char* bone; int part; bool pulls; };
		constexpr Handle kHandles[]{ { kCom, 0, true }, { "NPC Head [Head]", 1, false }, { "NPC Spine2 [Spn2]", 2, false },
			{ "NPC L UpperArm [LUar]", 3, false }, { "NPC L Forearm [LLar]", 3, false }, { "NPC L Hand [LHnd]", 3, true },
			{ "NPC R UpperArm [RUar]", 4, false }, { "NPC R Forearm [RLar]", 4, false }, { "NPC R Hand [RHnd]", 4, true },
			{ "NPC L Calf [LClf]", 5, false }, { "NPC L Foot [Lft ]", 5, true }, { "NPC R Calf [RClf]", 6, false }, { "NPC R Foot [Rft ]", 6, true } };

		// ---- state ------------------------------------------------------------
		int                                chosenPose = 0, person = 1, part = 0, dragging = -1;
		std::optional<RE::ActorHandle>     chosenPartner;
		std::string                        chosenName{ "Whoever is closest" };
		ViewCamera                         camera;
		std::string                        framed;  // pose the camera was last centred on
		bool                               turning = false, showJoints = true;
		struct Step { PoseAdjust adjust; Scene::Placement placement; };
		std::vector<Step>                  undo;
		std::string                        undoFor;
		char                               newName[64]{};
		SKSEMenuFramework::Model::WindowInterface* window = nullptr;

		float& Axis(Vec3& v, int a) { return a == 0 ? v.x : a == 1 ? v.y : v.z; }

		void Remember(const Scene::View& v)
		{
			if (undoFor != v.poseId) {
				undo.clear();
				undoFor = v.poseId;
			}
			if (undo.size() > 60) {
				undo.erase(undo.begin());
			}
			undo.push_back({ v.adjust, v.placement });
		}
		/// A slider that records one undo step per drag and can be set back with the button beside it.
		bool Slider(const char* label, float& value, float low, float high, const char* format, const Scene::View* before)
		{
			ui::PushID(label);
			float v = value;
			ui::SetNextItemWidth(std::max(120.0f, ui::GetContentRegionAvail().x * 0.5f));
			bool changed = ui::SliderFloat("##v", &v, low, high, format);
			if (before && ui::IsItemActivated()) {
				Remember(*before);
			}
			ui::SameLine();
			if (ui::SmallButton("0") && value != 0) {
				if (before) {
					Remember(*before);
				}
				v = 0;
				changed = true;
			}
			ui::SameLine();
			ui::TextUnformatted(label);
			ui::PopID();
			if (changed) {
				value = v;
			}
			return changed;
		}

		void Frame(const std::array<std::vector<Xform>, 2>& world)
		{
			Vec3 lo{ 1e9f, 1e9f, 1e9f }, hi{ -1e9f, -1e9f, -1e9f };
			for (const auto& w : world) {
				for (const auto& x : w) {
					lo = { std::min(lo.x, x.pos.x), std::min(lo.y, x.pos.y), std::min(lo.z, x.pos.z) };
					hi = { std::max(hi.x, x.pos.x), std::max(hi.y, x.pos.y), std::max(hi.z, x.pos.z) };
				}
			}
			if (lo.x <= hi.x) {
				camera.focus = (lo + hi) * 0.5f;
				camera.zoom = std::clamp(195 / (Length(hi - lo) + 20), 0.3f, 4.0f);
			}
		}

		/// What the view shows while nothing is running.
		struct Preview
		{
			int                  pose{};
			PoseAdjust           adjust;
			std::array<bool, 2>  female{ false, true };
			std::array<float, 2> size{ 1, 1 };
		};
		void LiveView(const Scene::View& v, const std::vector<Pose>& poses, const Preview& preview, float share = 0.62f)
		{
			if (!painter.Ready()) {
				ui::TextWrapped("The live view's figure files are missing. Reinstall the mod to get them back.");
				return;
			}
			Request r;
			r.skeleton = v.skeleton;
			r.world = v.world;
			r.female = v.female;
			r.eyesClosed = v.eyesClosed;
			r.partner = { !v.swapped, v.swapped };
			std::string id = v.poseId;
			if (!v.active) {  // not started: show what the chosen animation looks like
				if (poses.empty()) {
					return;
				}
				const auto& pose = poses[std::clamp(preview.pose, 0, static_cast<int>(poses.size()) - 1)];
				const auto  time = std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count();
				const auto  adjust = WithHeights({ &painter.Stock(), &painter.Stock() }, pose, preview.adjust, preview.size);
				for (int i = 0; i < 2; ++i) {
					r.skeleton[i] = painter.Stock();
					r.world[i] = Evaluate(painter.Stock(), pose, adjust, i, std::fmod(time, 3600.0), 1, preview.size[i], (preview.size[0] + preview.size[1]) / 2).world;
					r.eyesClosed[i] = pose.actors[i].eyesClosed;
				}
				r.female = preview.female;
				r.partner = { true, false };
				id = pose.id;
			}
			if (framed != id) {
				framed = id;
				Frame(r.world);
			}

			const auto view = [&](const char* label, float yaw, float pitch) {
				if (ui::SmallButton(label)) {
					camera.yaw = yaw;
					camera.pitch = pitch;
				}
				ui::SameLine();
			};
			view("From above", 0, 90);
			view("From the side", 90, 8);
			view("Other side", -90, 8);
			view("Foot end", 0, 15);
			view("From behind", 180, 15);
			if (ui::SmallButton("Fit")) {
				Frame(r.world);
			}
			if (v.active) {
				ui::SameLine();
				ui::Checkbox("Joints", &showJoints);
			}

			const auto origin = ui::GetCursorScreenPos();
			const auto room = ui::GetContentRegionAvail();
			const float w = std::max(240.0f, room.x), h = std::clamp(room.y * share, 260.0f, 900.0f);
			ui::InvisibleButton("##view", { w, h });
			const bool  hovered = ui::IsItemHovered(), held = ui::IsItemActive(), pressed = ui::IsItemActivated();
			const auto  mouse = ui::GetMousePos();
			const auto  io = ui::GetIO();
			if (hovered && io->MouseWheel != 0) {
				camera.zoom = std::clamp(camera.zoom * std::pow(1.12f, io->MouseWheel), 0.3f, 6.0f);
			}

			// Joint under the mouse
			int   nearPerson = -1, nearHandle = -1;
			float best = 15 * 15;
			const auto spot = [&](int i, const Handle& k) -> std::optional<Point> {
				const int b = r.skeleton[i].Find(k.bone);
				return b >= 0 && b < static_cast<int>(r.world[i].size()) ? std::optional{ camera.Project(r.world[i][b].pos, origin.x, origin.y, w, h) } : std::nullopt;
			};
			if (v.active && showJoints) {
				for (int i = 0; i < 2; ++i) {
					for (int k = 0; k < static_cast<int>(std::size(kHandles)); ++k) {
						if (const auto p = spot(i, kHandles[k])) {
							const float d = (p->x - mouse.x) * (p->x - mouse.x) + (p->y - mouse.y) * (p->y - mouse.y);
							if (d < best) {
								best = d;
								nearPerson = i;
								nearHandle = k;
							}
						}
					}
				}
			}
			if (pressed) {
				dragging = hovered ? nearHandle : -1;
				turning = dragging < 0;
				if (dragging >= 0) {
					person = nearPerson;
					part = kHandles[dragging].part;
					if (kHandles[dragging].pulls) {
						Remember(v);
					}
				}
			}
			if (held && turning) {
				camera.Orbit(io->MouseDelta.x, io->MouseDelta.y);
			} else if (held && dragging >= 0 && kHandles[dragging].pulls && v.active) {
				auto       a = v.adjust;
				const auto by = camera.Drag(io->MouseDelta.x, io->MouseDelta.y, h);
				auto&      who = a.actors[person];
				const int  limb = Parts()[part].limb;
				(limb < 0 ? who.move : who.reach[limb]) += by;
				Scene::SetAdjust(a);
			} else if (!held) {
				dragging = -1;
				turning = false;
			}

			// Drawn larger than shown, for smooth edges
			const float sharp = std::min(1.5f, 1400.0f / std::max(w, h));
			r.camera = camera;
			r.width = static_cast<int>(w * sharp);
			r.height = static_cast<int>(h * sharp);
			painter.Ask(r);
			const auto list = ui::GetWindowDrawList();
			if (const auto texture = painter.Picture()) {
				draw::AddImage(list, texture, origin, { origin.x + w, origin.y + h }, { 0, 0 }, { 1, 1 }, 0xFFFFFFFF);
			}
			draw::AddRect(list, origin, { origin.x + w, origin.y + h }, 0xFF5A5048, 0, 0, 1);
			if (v.active && showJoints) {
				for (int i = 0; i < 2; ++i) {
					for (int k = 0; k < static_cast<int>(std::size(kHandles)); ++k) {
						if (const auto p = spot(i, kHandles[k]); p && p->x > origin.x && p->x < origin.x + w && p->y > origin.y && p->y < origin.y + h) {
							const bool chosen = i == person && kHandles[k].part == part, over = i == nearPerson && k == nearHandle && hovered;
							const float size = kHandles[k].pulls ? 5.5f : 4.0f;
							draw::AddCircleFilled(list, { p->x, p->y }, size, over ? 0xFFFFFFFF : chosen ? 0xFF4FD0FF : 0x90FFFFFF, 16);
							draw::AddCircle(list, { p->x, p->y }, size + 1, 0xC0202020, 16, 1.5f);
						}
					}
				}
				if (hovered && nearHandle >= 0 && !held) {
					const auto& k = kHandles[nearHandle];
					ui::SetTooltip("%s: %s%s", v.actorName[nearPerson].c_str(), Parts()[k.part].label, k.pulls ? "\nDrag to move" : "\nClick, then use the sliders");
				}
			}
			ui::TextDisabled("Drag empty space to turn, scroll to zoom%s", v.active ? ", drag hands, feet or hips to move them" : "");
		}

		void Adjust(const Scene::View& v)
		{
			auto  a = v.adjust;
			auto& who = a.actors[person];
			bool  changed = false;
			for (int i = 0; i < 2; ++i) {
				if (ui::RadioButton((v.actorName[i] + "##who" + std::to_string(i)).c_str(), person == i)) {
					person = i;
				}
				ui::SameLine();
			}
			ui::TextDisabled("(%s)", v.role[person].c_str());
			ui::SetNextItemWidth(260);
			if (ui::BeginCombo("Body part", Parts()[part].label)) {
				for (int i = 0; i < static_cast<int>(Parts().size()); ++i) {
					if (ui::Selectable(Parts()[i].label, i == part)) {
						part = i;
					}
				}
				ui::EndCombo();
			}
			const auto& p = Parts()[part];
			if (part == 0) {
				changed |= Slider("Left / right", who.move.x, -60, 60, "%.1f", &v);
				changed |= Slider("Toward feet / pillow", who.move.y, -60, 60, "%.1f", &v);
				changed |= Slider("Down / up", who.move.z, -40, 40, "%.1f", &v);
				changed |= Slider("Turn", who.turn.z, -180, 180, "%.0f deg", &v);
				changed |= Slider("Roll over", who.turn.y, -90, 90, "%.0f deg", &v);
				changed |= Slider("Tip head down / up", who.turn.x, -60, 60, "%.0f deg", &v);
			}
			if (p.limb >= 0) {
				const bool hand = p.limb < 2;
				auto&      reach = who.reach[p.limb];
				ui::TextDisabled(hand ? "Move the hand (the arm follows)" : "Move the foot (the leg follows)");
				changed |= Slider("Left / right", reach.x, -40, 40, "%.1f", &v);
				changed |= Slider("Toward feet / pillow", reach.y, -40, 40, "%.1f", &v);
				changed |= Slider("Down / up", reach.z, -40, 40, "%.1f", &v);
				if (hand) {
					changed |= Slider("Open / close fingers", who.grip[p.limb], -30, 60, "%.0f deg", &v);
				}
				ui::Separator();
			}
			for (const auto& s : p.slides) {
				const auto it = who.bones.find(s.bone);
				Vec3       d = it == who.bones.end() ? Vec3{} : it->second;
				float      shown = Axis(d, s.axis) * s.sign;
				if (Slider(s.label, shown, s.low, s.high, "%.0f deg", &v)) {
					Axis(d, s.axis) = shown * s.sign;
					if (d == Vec3{}) {
						who.bones.erase(s.bone);
					} else {
						who.bones[s.bone] = d;
					}
					changed = true;
				}
			}
			if (part == 1) {
				const char* const names[]{ "As the animation says", "Open", "Closed" };
				ui::SetNextItemWidth(260);
				if (ui::BeginCombo("Eyes", names[std::clamp(who.eyes + 1, 0, 2)])) {
					for (int i = 0; i < 3; ++i) {
						if (ui::Selectable(names[i], who.eyes == i - 1)) {
							Remember(v);
							who.eyes = i - 1;
							changed = true;
						}
					}
					ui::EndCombo();
				}
			}
			if (ui::Button("Reset this person")) {
				Remember(v);
				who = {};
				changed = true;
			}
			if (changed) {
				Scene::SetAdjust(a);
			}

			if (ui::CollapsingHeader("Where you both are")) {
				auto at = v.placement;
				bool moved = false;
				ui::PushID("place");
				ui::TextDisabled("%s", v.spotName.c_str());
				moved |= Slider("Left / right", at.offset.x, -120, 120, "%.1f", &v);
				moved |= Slider("Toward feet / pillow", at.offset.y, -120, 120, "%.1f", &v);
				moved |= Slider("Down / up", at.offset.z, -60, 60, "%.1f", &v);
				moved |= Slider("Turn", at.turn, -180, 180, "%.0f deg", &v);
				if (ui::Button("Face the other way")) {
					Remember(v);
					at.turn += at.turn > 0 ? -180.0f : 180.0f;
					moved = true;
				}
				ui::PopID();
				if (moved) {
					Scene::SetPlacement(at);
				}
			}

			ui::Separator();
			if (ui::Button(v.unsaved ? "Save *" : "Save")) {
				Scene::Save();
			}
			ui::SameLine();
			ui::BeginDisabled(undo.empty() || undoFor != v.poseId);
			if (ui::Button("Undo")) {
				Scene::SetAdjust(undo.back().adjust);
				Scene::SetPlacement(undo.back().placement);
				undo.pop_back();
			}
			ui::EndDisabled();
			ui::SameLine();
			ui::BeginDisabled(!v.unsaved);
			if (ui::Button("Back to saved")) {
				Remember(v);
				Scene::Revert();
			}
			ui::EndDisabled();
			ui::SetNextItemWidth(260);
			ui::InputText("##newname", newName, sizeof(newName));
			ui::SameLine();
			ui::BeginDisabled(newName[0] == 0);
			if (ui::Button("Save as new animation")) {
				Scene::SaveAsNew(newName);
				newName[0] = 0;
			}
			ui::EndDisabled();
		}

		void Controls(const Scene::View& v, const std::vector<Pose>& poses)
		{
			if (v.active) {
				chosenPose = v.poseIndex;
			}
			chosenPose = std::clamp(chosenPose, 0, std::max(0, static_cast<int>(poses.size()) - 1));
			ui::SetNextItemWidth(320);
			if (!poses.empty() && ui::BeginCombo("Animation", poses[chosenPose].name.c_str())) {
				for (int i = 0; i < static_cast<int>(poses.size()); ++i) {
					if (ui::Selectable((poses[i].name + "##" + poses[i].id).c_str(), i == chosenPose)) {
						chosenPose = i;
						if (v.active) {
							Scene::ChangePose(i);
						}
					}
					if (ui::IsItemHovered() && !poses[i].note.empty()) {
						ui::SetTooltip("%s", poses[i].note.c_str());
					}
				}
				ui::EndCombo();
			}
			if (v.active) {
				ui::Text("With %s. %s", v.partnerName.c_str(), v.spotName.c_str());
				if (ui::Button("Stop")) {
					Scene::Stop();
				}
				ui::SameLine();
				if (ui::Button("Swap places")) {
					Scene::SwapRoles();
				}
			} else {
				ui::SetNextItemWidth(320);
				if (ui::BeginCombo("With", chosenName.c_str())) {
					if (ui::Selectable("Whoever is closest", !chosenPartner)) {
						chosenPartner.reset();
						chosenName = "Whoever is closest";
					}
					for (const auto& c : Scene::Nearby()) {
						if (ui::Selectable((c.name + "##" + std::to_string(c.handle.native_handle())).c_str(), chosenPartner == c.handle)) {
							chosenPartner = c.handle;
							chosenName = c.name;
						}
					}
					ui::EndCombo();
				}
				if (ui::Button("Start here")) {
					Scene::Start(chosenPose, chosenPartner, Scene::Spot::kHere);
				}
				ui::SameLine();
				if (ui::Button("Start on the nearest bed")) {
					Scene::Start(chosenPose, chosenPartner, Scene::Spot::kAuto);
				}
				ui::SameLine();
				if (ui::Button("Start on what I'm looking at")) {
					Scene::Start(chosenPose, chosenPartner, Scene::Spot::kLookedAt);
				}
				if (Scene::PartnerIsSitting() && ui::Button("Is there room for me?")) {
					Scene::AskForRoom();
				}
			}
			ui::TextDisabled("%s", Scene::Status().c_str());
		}

		void Editor()
		{
			Scene::KeepAlive();
			const auto poses = Scene::Poses();
			const auto v = Scene::GetView();
			Controls(v, poses);
			ui::Separator();
			Preview p;
			p.pose = chosenPose;
			p.female[1] = v.playerFemale;
			p.size[1] = v.playerSize;
			if (!v.active) {
				const auto around = Scene::Nearby();
				const auto it = chosenPartner ? std::ranges::find(around, *chosenPartner, &Scene::Candidate::handle) : around.begin();
				if (it != around.end()) {
					p.female[0] = it->female;
					p.size[0] = it->size;
				}
			}
			LiveView(v, poses, p);
			if (v.active) {
				Adjust(v);
			}
		}

		/// There is one live view, so a page gives it up while the separate window is open.
		bool InWindow()
		{
			if (!window || !window->IsOpen) {
				return false;
			}
			ui::TextWrapped("The live view is open in its own window.");
			if (ui::Button("Bring it back here")) {
				window->IsOpen = false;
			}
			return true;
		}
		void __stdcall Page()
		{
			if (InWindow()) {
				return;
			}
			if (window && ui::Button("Open in its own window")) {
				window->IsOpen = true;
			}
			Editor();
		}
		void __stdcall Floating()
		{
			ui::SetNextWindowSize({ 640, 900 }, ui::ImGuiCond_FirstUseEver);
			bool open = true;
			if (ui::Begin("Embers & Embraces##window", &open)) {
				Editor();
			}
			ui::End();
			if (!open) {
				window->IsOpen = false;
			}
		}

		void PartnerList(const std::vector<Scene::Known>& partners, std::string& selected)
		{
			ui::SeparatorText("Partners");
			for (const auto& p : partners) {
				if (ui::Selectable((p.name + "##" + p.key).c_str(), p.key == selected)) {
					selected = p.key;
				}
			}
			if (partners.empty()) {
				ui::TextWrapped("Nobody yet. Cast Snuggle Partner while looking at someone, or add them below.");
			}
			ui::Spacing();
			ui::SetNextItemWidth(-1);
			if (ui::BeginCombo("##add", "Add someone nearby")) {
				const auto others = Scene::PossiblePartners();
				for (const auto& p : others) {
					if (ui::Selectable((p.name + "##" + std::to_string(p.id)).c_str(), false)) {
						Scene::SetPartner(p.id, true);
					}
				}
				if (others.empty()) {
					ui::TextDisabled("Nobody else is close by");
				}
				ui::EndCombo();
			}
		}

		void PartnerDetails(const Scene::Known& who)
		{
			const auto poses = Scene::Poses();
			const auto settings = Scene::GetSettings();
			auto       v = Scene::GetView();
			const bool together = v.active && v.habitKey == who.key;
			auto       habit = Scene::GetHabit(who.key);
			const auto before = habit;
			static std::string unsaved;  // whose habits still have to be written to disk

			ui::SeparatorText(who.name.c_str());
			if (together) {
				if (ui::Button("Stop")) {
					Scene::Stop();
				}
			} else {
				ui::BeginDisabled(!who.close || v.active);
				if (ui::Button("Snuggle here")) {
					Scene::Start(-1, who.handle, Scene::Spot::kHere);
				}
				ui::SameLine();
				if (ui::Button("On the nearest bed")) {
					Scene::Start(-1, who.handle, Scene::Spot::kAuto);
				}
				ui::EndDisabled();
			}
			ui::SameLine();
			if (who.close) {
				ui::TextDisabled("Nearby. Height %.2f, yours %.2f", who.size, v.playerSize);
			} else {
				ui::TextDisabled("Not nearby. You can still set things up.");
			}

			if (!InWindow()) {
				v.active = v.active && together;  // somebody else's snuggle is not what this page is about
				Preview p;
				p.pose = Scene::UsualPose(who.key);
				if (p.pose >= 0 && p.pose < static_cast<int>(poses.size())) {
					p.adjust = WithHabit(poses[p.pose], {}, 0, habit);
				}
				p.female = { who.female, v.playerFemale };
				p.size = { who.size, v.playerSize };
				LiveView(v, poses, p, 0.5f);
			}

			ui::SeparatorText("When you lie down together");
			const auto name = [&](const std::string& id) {
				const auto it = std::ranges::find(poses, id, &Pose::id);
				return it == poses.end() ? std::string("a different one each time") : it->name;
			};
			const auto usual = "As in Settings: " + name(settings.spoonPose);
			ui::SetNextItemWidth(360);
			if (ui::BeginCombo("Animation", habit.pose.empty() ? usual.c_str() : name(habit.pose).c_str())) {
				if (ui::Selectable(usual.c_str(), habit.pose.empty())) {
					habit.pose.clear();
				}
				for (const auto& p : poses) {
					if (p.surface == "lying" && !p.id.ends_with("_other") && ui::Selectable((p.name + "##" + p.id).c_str(), p.id == habit.pose)) {
						habit.pose = p.id;
					}
				}
				ui::EndCombo();
			}
			const char* const sides[]{ "Wherever they already are", "Left", "Right" };
			ui::TextUnformatted("Their side of the bed, seen from its foot:");
			for (int i = 0; i < 3; ++i) {
				if (i) {
					ui::SameLine();
				}
				if (ui::RadioButton(sides[i], habit.side == i)) {
					habit.side = i;
				}
			}
			ui::Spacing();
			Slider("Closer / further apart", habit.shift.x, -30, 30, "%.1f", nullptr);
			Slider("Toward feet / pillow", habit.shift.y, -40, 40, "%.1f", nullptr);
			Slider("Down / up", habit.shift.z, -20, 20, "%.1f", nullptr);
			Slider("Turn", habit.turn, -45, 45, "%.0f deg", nullptr);
			if (ui::Button("Back to normal")) {
				habit = {};
			}
			if (who.chosen) {
				ui::SameLine();
				if (ui::Button("No longer my partner")) {
					Scene::SetPartner(who.id, false);
				}
			} else if (who.always) {
				ui::SameLine();
				ui::TextDisabled("Always a partner: see Settings");
			}
			if (!(habit == before)) {
				Scene::SetHabit(who.key, habit);
				unsaved = who.key;
			}
			if (!unsaved.empty() && !ui::IsAnyItemActive()) {  // once per drag, not once per frame
				Scene::SaveHabits();
				unsaved.clear();
			}
		}

		void __stdcall PartnersPage()
		{
			static std::string selected;
			Scene::KeepAlive();
			const auto partners = Scene::Partners();
			auto       it = std::ranges::find(partners, selected, &Scene::Known::key);
			if (it == partners.end() && !partners.empty()) {
				it = partners.begin();
				selected = it->key;
			}
			ui::BeginChild("##list", { 220, 0 }, ui::ImGuiChildFlags_Border);
			PartnerList(partners, selected);
			ui::EndChild();
			ui::SameLine();
			ui::BeginChild("##details", { 0, 0 });
			if (it != partners.end()) {
				PartnerDetails(*it);
			}
			ui::EndChild();
		}

		void __stdcall SettingsPage()
		{
			auto s = Scene::GetSettings();
			bool changed = false;
			const auto text = [&](const char* label, std::string& value) {
				char buffer[64]{};
				value.copy(buffer, sizeof(buffer) - 1);
				ui::SetNextItemWidth(260);
				if (ui::InputText(label, buffer, sizeof(buffer))) {
					value = buffer;
					changed = true;
				}
			};
			static std::atomic<bool> listening{ false };
			static std::atomic<std::uint32_t> heard{ 0 };
			static const auto* const input = SKSEMenuFramework::AddInputEvent([](RE::InputEvent* e) -> bool {
				const auto b = e ? e->AsButtonEvent() : nullptr;
				if (!listening || !b || !b->IsDown() || b->GetDevice() != RE::INPUT_DEVICE::kKeyboard) {
					return false;
				}
				heard = b->GetIDCode();
				listening = false;
				return true;
			});
			(void)input;
			if (const auto key = heard.exchange(0); key > 1) {  // Escape leaves it as it was
				s.hotkey = key;
				changed = true;
			}
			RE::BSFixedString keyName;
			if (const auto devices = RE::BSInputDeviceManager::GetSingleton()) {
				devices->GetButtonNameFromID(RE::INPUT_DEVICE::kKeyboard, static_cast<std::int32_t>(s.hotkey), keyName);
			}
			if (ui::Button(listening ? "Press a key..." : std::format("Key: {}##key", keyName.c_str() ? keyName.c_str() : "?").c_str())) {
				listening = !listening;
			}
			ui::SameLine();
			ui::TextUnformatted("Starts and stops a snuggle, or asks for room if they are sitting");

			ui::Separator();
			changed |= ui::Checkbox("Start by itself as soon as we lie down, in any bed or bedroll", &s.onLyingDown);
			if (s.onLyingDown) {
				changed |= ui::Checkbox("If my partner is only standing nearby, they join me", &s.joinMe);
			}
			changed |= ui::Checkbox("Use our animation when I choose \"spoon\" at a bedroll", &s.takeOverSpoon);
			if (s.takeOverSpoon) {
				text("Word on the button", s.spoonWord);
			}
			const auto poses = Scene::Poses();
			const auto it = std::ranges::find(poses, s.spoonPose, &Pose::id);
			ui::SetNextItemWidth(320);
			if (ui::BeginCombo("Animation in bed", it == poses.end() ? "A different one each time" : it->name.c_str())) {
				if (ui::Selectable("A different one each time", it == poses.end())) {
					s.spoonPose.clear();
					changed = true;
				}
				for (const auto& p : poses) {
					if (p.surface == "lying" && !p.id.ends_with("_other") && ui::Selectable((p.name + "##" + p.id).c_str(), p.id == s.spoonPose)) {
						s.spoonPose = p.id;
						changed = true;
					}
				}
				ui::EndCombo();
			}

			ui::Separator();
			ui::TextUnformatted("Always my partners, in every save (names, with commas between)");
			char names[256]{};
			s.partners.copy(names, sizeof(names) - 1);
			ui::SetNextItemWidth(420);
			if (ui::InputText("##always", names, sizeof(names))) {
				s.partners = names;
				changed = true;
			}
			changed |= ui::Checkbox("Every follower is a partner", &s.anyFollower);

			ui::Separator();
			changed |= ui::SliderFloat("Settle-in time", &s.fade, 0, 4, "%.1f s");
			changed |= ui::SliderFloat("Breathing and small movements", &s.motion, 0, 2, "%.1f");
			changed |= ui::Checkbox("Hide weapons, shield and quiver", &s.hideWeapons);
			changed |= ui::Checkbox("Save adjustments separately for each partner", &s.perPartner);
			ui::Separator();
			if (ui::Button("Everyone is stuck: let us go")) {
				Scene::Rescue();
			}
			if (changed) {
				Scene::SetSettings(s);
			}
		}
	}

	void Register()
	{
		if (!SKSEMenuFramework::IsInstalled()) {
			logger::warn("SKSE Menu Framework is not installed: the hotkey works, but there is no menu");
			return;
		}
		painter.Load();
		SKSEMenuFramework::SetSection("Embers & Embraces");
		SKSEMenuFramework::AddSectionItem("Partners", PartnersPage);
		SKSEMenuFramework::AddSectionItem("Pose editor", Page);
		SKSEMenuFramework::AddSectionItem("Settings", SettingsPage);
		window = SKSEMenuFramework::AddWindow(Floating, true);
	}
}
