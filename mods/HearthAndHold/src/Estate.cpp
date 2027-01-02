#include "Estate.h"

#include <atomic>
#include <mutex>
#include <thread>

namespace Hold::Estate
{
	namespace
	{
		constexpr auto kPlugin = "HearthAndHold.esp"sv;
		// the order of each resident's aliases in the plugin
		enum Alias { kWho, kBed, kMiddleAlias, kTableAlias, kHearthAlias, kSpotAlias, kAliases };

		using Lock = std::lock_guard<std::recursive_mutex>;
		std::recursive_mutex lock;
		Household            all;
		View                 view;
		std::string          status{ "Ready." };
		std::atomic<bool>    playing{ false }, queued{ false };
		FormID               lastCell{};

		struct Forms
		{
			RE::SpellItem*  spell{};
			RE::TESFaction* household{};
			RE::TESFaction* activity{};
			RE::TESQuest*   quest{};
			explicit        operator bool() const { return spell && household && activity && quest; }
		} forms;

		void Say(std::string text, bool hud = true)
		{
			logger::info("{}", text);
			if (hud && all.settings.messages) {
				RE::SendHUDMessage::ShowHUDMessage(("Hearth & Hold: " + text).c_str());
			}
			status = std::move(text);
		}
		void Tick();
		void Later(std::function<void()> fn)
		{
			SKSE::GetTaskInterface()->AddTask([fn = std::move(fn)] {
				if (!playing || !forms) {
					return;
				}
				Lock l(lock);
				try {
					fn();
					Tick();
				} catch (const std::exception& e) {
					Say("Something went wrong: "s + e.what());
				}
			});
		}

		RE::PlayerCharacter* Player() { return RE::PlayerCharacter::GetSingleton(); }
		template <class T = RE::TESObjectREFR>
		T* Find(FormID id)
		{
			return id ? RE::TESForm::LookupByID<T>(id) : nullptr;
		}

		/// The same switch scripts use, so it does not depend on the game's version.
		void LeaveFaction(RE::Actor* actor, RE::TESFaction* faction)
		{
			const auto vm = RE::BSScript::Internal::VirtualMachine::GetSingleton();
			const auto policy = vm ? vm->GetObjectHandlePolicy() : nullptr;
			if (!policy) {
				return;
			}
			const auto handle = policy->GetHandleForObject(static_cast<RE::VMTypeID>(RE::FormType::ActorCharacter), actor);
			if (handle != policy->EmptyHandle()) {
				RE::BSTSmartPointer<RE::BSScript::IStackCallbackFunctor> cb;
				vm->DispatchMethodCall(handle, "Actor", "RemoveFromFaction", RE::MakeFunctionArguments(std::move(faction)), cb);
			}
		}

		// ---- places ------------------------------------------------------------
		RE::TESObjectREFR* Mark(RE::TESObjectREFR* at)
		{
			static const auto marker = RE::TESForm::LookupByID<RE::TESBoundObject>(0x3B);  // XMarker
			const auto        placed = marker ? at->PlaceObjectAtMe(marker, true) : nullptr;  // kept even while the home is not loaded
			return placed.get();
		}
		/// Puts a place where the player stands, reusing its marker.
		void MarkHere(FormID& id)
		{
			if (const auto old = Find(id)) {
				old->MoveTo(Player());
			} else if (const auto placed = Mark(Player())) {
				id = placed->GetFormID();
			} else {
				throw std::runtime_error("the game did not place a marker");
			}
		}

		template <class F>
		void EachObject(RE::TESObjectCELL* cell, F fn)
		{
			// Collected first: placing or changing things while the cell is locked could hang.
			std::vector<RE::NiPointer<RE::TESObjectREFR>> refs;
			cell->ForEachReference([&](RE::TESObjectREFR* r) {
				if (!r->IsDisabled() && !r->IsDeleted() && r->GetBaseObject()) {
					refs.emplace_back(r);
				}
				return RE::BSContainer::ForEachResult::kContinue;
			});
			for (const auto& r : refs) {
				fn(r.get());
			}
		}
		bool IsBed(RE::TESObjectREFR* r)
		{
			const auto f = r->GetBaseObject()->As<RE::TESFurniture>();
			return f && f->furnFlags.any(RE::TESFurniture::ActiveMarker::kCanSleep);
		}
		std::vector<RE::TESObjectREFR*> Beds(RE::TESObjectCELL* cell)
		{
			std::vector<RE::TESObjectREFR*> beds;
			EachObject(cell, [&](RE::TESObjectREFR* r) {
				if (IsBed(r)) {
					beds.push_back(r);
				}
			});
			std::ranges::sort(beds, {}, [](RE::TESObjectREFR* r) { return r->GetFormID(); });  // so their numbers stay the same
			return beds;
		}

		/// Marks the table with the most seats around it, and the hearth closest to that.
		void LookForPlaces(Home& home, RE::TESObjectCELL* cell)
		{
			std::vector<RE::TESObjectREFR*> tables, hearths, seats;
			EachObject(cell, [&](RE::TESObjectREFR* r) {
				const auto base = r->GetBaseObject();
				const auto furniture = base->As<RE::TESFurniture>();
				const auto model = base->As<RE::TESModel>();
				const auto looks = model && model->GetModel() ? Recognise(model->GetModel()) : Looks::kNothing;
				if (looks == Looks::kTable) {
					tables.push_back(r);
				} else if (looks == Looks::kHearth) {
					hearths.push_back(r);
				}
				if (furniture && !IsBed(r) && furniture->workBenchData.benchType == RE::TESFurniture::WorkBenchData::BenchType::kNone) {
					seats.push_back(r);  // benches built into a table count for it too
				}
			});
			const auto middle = Find(home.places[kMiddle]);
			auto       from = middle ? middle->GetPosition() : Player()->GetPosition();
			const auto mark = [&](RE::TESObjectREFR* found, Place place) {
				if (!found) {
					return;
				}
				if (const auto old = Find(home.places[place])) {
					old->MoveTo(found);
				} else if (const auto placed = Mark(found)) {
					home.places[place] = placed->GetFormID();
				}
				from = found->GetPosition();
			};
			const auto around = [&](RE::TESObjectREFR* t) {
				return std::ranges::count_if(seats, [&](RE::TESObjectREFR* s) { return s->GetPosition().GetDistance(t->GetPosition()) < 220; });
			};
			const auto table = std::ranges::max_element(tables, {}, around);
			mark(table != tables.end() && around(*table) ? *table : nullptr, kTable);
			const auto hearth = std::ranges::min_element(hearths, {}, [&](RE::TESObjectREFR* h) { return h->GetPosition().GetDistance(from); });
			mark(hearth != hearths.end() ? *hearth : nullptr, kHearth);
		}

		// ---- beds --------------------------------------------------------------
		/// Beds belong to the household, which you are in too, so anyone who lives here may use any of them.
		void Borrow(RE::TESObjectREFR* bed)
		{
			if (std::ranges::find(all.beds, bed->GetFormID(), &Bed::id) != all.beds.end()) {
				return;
			}
			const auto owner = bed->extraList.GetOwner();
			if (owner == forms.household) {
				return;
			}
			all.beds.push_back({ bed->GetFormID(), owner ? owner->GetFormID() : 0 });
			bed->SetOwner(forms.household);
		}
		void GiveBack(FormID id)
		{
			if (!id || all.InBed(id)) {
				return;
			}
			const auto it = std::ranges::find(all.beds, id, &Bed::id);
			const auto bed = Find(id);
			if (it == all.beds.end() || !bed) {
				return;  // not loaded: it stays listed and is tried again when you are home
			}
			if (const auto owner = Find<RE::TESForm>(it->owner)) {
				bed->SetOwner(owner);
			} else {
				bed->extraList.SetOwner(nullptr);
				bed->AddChange(RE::TESObjectREFR::ChangeFlags::kOwnershipExtra);
			}
			all.beds.erase(it);
		}

		// ---- people ------------------------------------------------------------
		/// Anyone who follows you, could be asked to, used to, or is married to you; and your friends.
		bool IsClose(RE::Actor* a)
		{
			if (a->IsPlayerTeammate()) {
				return true;
			}
			for (const FormID id : { 0x5C84Eu, 0x5C84Du, 0x5C84Cu, 0xC6472u, 0xA2C8Du }) {
				if (const auto f = Find<RE::TESFaction>(id); f && a->IsInFaction(f)) {
					return true;
				}
			}
			const auto them = a->GetActorBase(), you = Player()->GetActorBase();
			const auto r = them && you ? RE::BGSRelationship::GetRelationship(them, you) : nullptr;
			return r && r->level.get() <= RE::BGSRelationship::RELATIONSHIP_LEVEL::kFriend;
		}
		/// Empty if they could move in, otherwise why not.
		std::string WhyNot(RE::Actor* a)
		{
			const std::string name = a->GetDisplayFullName();
			if (a->IsDead()) {
				return name + " is dead";
			}
			if (const auto race = a->GetRace(); !race || race->IsChildRace() || a->IsChild()) {
				return name + " should stay with their family";
			}
			static const auto npc = RE::TESForm::LookupByID<RE::BGSKeyword>(0x13794);  // ActorTypeNPC
			if (!a->HasKeyword(npc)) {
				return name + " cannot keep house";
			}
			if (a->IsDynamicForm()) {
				return name + " is only passing through";  // the game forgets people it made up on the spot
			}
			if (a->IsHostileToActor(Player())) {
				return name + " would rather fight you";
			}
			if (!all.settings.anyone && !IsClose(a)) {
				return name + " does not know you well enough";
			}
			return {};
		}

		/// Under the crosshair, or else whoever is closest to where you are facing.
		RE::ActorPtr Aimed(bool nearlyCounts)
		{
			const auto pick = RE::CrosshairPickData::GetSingleton();
			const auto ref = pick ? pick->GetActiveTarget().get() : RE::TESObjectREFRPtr{};
			if (const auto a = ref ? ref->As<RE::Actor>() : nullptr) {
				return RE::ActorPtr{ a };
			}
			if (!nearlyCounts) {
				return {};
			}
			const auto         player = Player();
			const float        z = player->GetAngleZ();
			const RE::NiPoint3 facing{ std::sin(z), std::cos(z), 0 };
			RE::ActorPtr       best;
			float              closest = 0.95f;
			for (const auto& h : RE::ProcessLists::GetSingleton()->highActorHandles) {
				auto a = h.get();
				if (!a || a->IsPlayerRef() || player->GetDistance(a.get()) > 800) {
					continue;
				}
				auto to = a->GetPosition() - player->GetPosition();
				to.z = 0;
				if (const float length = to.Length(), c = length > 1 ? to.Dot(facing) / length : 0; c > closest) {
					closest = c;
					best = std::move(a);
				}
			}
			return best;
		}

		/// Empty if this can become a home, otherwise why not.
		std::string WhyNot(RE::TESObjectCELL* cell)
		{
			if (!cell || !cell->IsInteriorCell()) {
				return "Go inside a house first";
			}
			if (all.FindHome(cell->GetFormID())) {
				return "This is already your home";
			}
			const auto owner = cell->GetOwner();
			const bool yours = cell->IsPlayerHome() || (owner && (owner->GetFormID() == 0xDB1 || owner->GetFormID() == 0x7));
			if (owner && !yours && !all.settings.anyHouse) {
				return "This house belongs to someone else";
			}
			if (!yours && Beds(cell).empty()) {
				return "Nobody could live here: there is no bed";
			}
			for (const auto& h : RE::ProcessLists::GetSingleton()->highActorHandles) {
				if (const auto a = h.get(); a && !a->IsPlayerRef() && !a->IsDead() && a->GetParentCell() == cell && a->IsHostileToActor(Player())) {
					return "Not while there are enemies here";
				}
			}
			return {};
		}

		/// Whether the plugin's own places point at the right things; the game saves them, this only corrects them.
		void Fill(const Resident& p, const Home& home, RE::Actor* who)
		{
			bool       changed = false;
			const auto put = [&](Alias alias, FormID want) {
				const auto ref = Find(want ? want : home.places[kMiddle]);  // an alias is never emptied, only pointed at the home itself
				const auto id = static_cast<std::uint32_t>(p.slot * kAliases + alias);
				if (ref && forms.quest->GetAliasedRef(id).get().get() != ref) {  // not found: a bed while its home is not loaded
					forms.quest->ForceRefIntoAlias(id, ref);
					changed = true;
				}
			};
			put(kBed, p.bed);
			put(kMiddleAlias, home.places[kMiddle]);
			put(kTableAlias, home.places[kTable]);
			put(kHearthAlias, home.places[kHearth]);
			put(kSpotAlias, p.spot);
			put(kWho, who ? who->GetFormID() : 0);
			if (changed && who) {
				who->EvaluatePackage(true, false);
			}
		}

		void Do(RE::Actor* a, Doing what)
		{
			const int rank = static_cast<int>(what);
			if (a->GetFactionRank(forms.activity, false) != rank) {
				a->AddToFaction(forms.activity, static_cast<std::int8_t>(rank));
				a->EvaluatePackage(true, false);
			}
		}

		// ---- work --------------------------------------------------------------
		/// How good they are at their job, or nothing if they are not working.
		std::optional<float> SkillOf(const Resident& p)
		{
			const auto a = Find<RE::Actor>(p.id);
			if (!a || a->IsDead() || p.paused || a->IsPlayerTeammate()) {
				return std::nullopt;
			}
			const auto skill = [&](RE::ActorValue v) { return a->AsActorValueOwner()->GetBaseActorValue(v); };
			switch (About(p.job).skill) {
			case Skill::kArchery:
				return skill(RE::ActorValue::kArchery);
			case Skill::kSmithing:
				return skill(RE::ActorValue::kSmithing);
			case Skill::kAlchemy:
				return skill(RE::ActorValue::kAlchemy);
			case Skill::kEnchanting:
				return skill(RE::ActorValue::kEnchanting);
			case Skill::kSpeech:
				return skill(RE::ActorValue::kSpeech);
			default:
				return 50.0f;
			}
		}

		/// Where that job is done in this home, if it has such a place.
		RE::TESObjectREFR* Workplace(RE::TESObjectCELL* cell, Job job)
		{
			using Bench = RE::TESFurniture::WorkBenchData::BenchType;
			const auto keyword = [](const RE::TESFurniture* f, FormID id) {
				const auto k = Find<RE::BGSKeyword>(id);
				return k && f->HasKeyword(k);
			};
			RE::TESObjectREFR* found = nullptr;
			bool               forge = false;
			EachObject(cell, [&](RE::TESObjectREFR* r) {
				const auto f = r->GetBaseObject()->As<RE::TESFurniture>();
				if (!f) {
					return;
				}
				const auto bench = f->workBenchData.benchType.get();
				bool       fits = false;
				switch (job) {
				case Job::kSmith:
					if (keyword(f, 0x88105)) {  // a forge comes before the other smithing benches
						fits = !forge;
						forge = true;
					} else {
						fits = !found && (bench == Bench::kSmithingWeapon || bench == Bench::kSmithingArmor);
					}
					break;
				case Job::kAlchemist:
					fits = !found && (bench == Bench::kAlchemy || bench == Bench::kAlchemyExperiment);
					break;
				case Job::kEnchanter:
					fits = !found && (bench == Bench::kEnchanting || bench == Bench::kEnchantingExperiment);
					break;
				case Job::kCook:
					fits = !found && keyword(f, 0xA5CB3);
					break;
				default:
					break;
				}
				if (fits) {
					found = r;
				}
			});
			return found;
		}

		RE::TESBoundObject* Gold() { return Find<RE::TESBoundObject>(0xF); }
		void HandOver(int gold, bool goods)
		{
			if (gold > 0 && gold <= all.purse && Gold()) {
				Player()->AddObjectToContainer(Gold(), nullptr, gold, nullptr);
				all.purse -= gold;
			} else {
				gold = 0;
			}
			int things = 0;
			if (goods) {
				std::erase_if(all.store, [&](const Good& g) {
					const auto item = Find<RE::TESBoundObject>(g.id);
					if (item) {
						Player()->AddObjectToContainer(item, nullptr, g.count, nullptr);
						things += g.count;
					}
					return item != nullptr;
				});
			}
			if (gold || things) {
				Say(gold && things ? std::format("You take {} gold and {} goods.", gold, things) :
					gold           ? std::format("You take {} gold.", gold) :
									 std::format("You take {} goods.", things));
			}
		}

		/// Works every day that has gone by.
		void Work()
		{
			const int now = static_cast<int>(RE::Calendar::GetSingleton()->GetDaysPassed());
			if (all.today < 0 || all.homes.empty() || now < all.today) {
				all.today = now;
			}
			// Longer than a month away: the rest was spent on themselves.
			all.today = std::max(all.today, now - 30);
			int  days = 0, earned = 0, spent = 0, made = 0;
			bool enough = true;
			while (all.today < now) {
				const auto d = WorkDay(all, ++all.today, SkillOf);
				++days;
				earned += d.earned;
				spent += d.wages + d.upkeep;
				made += d.made;
				enough = d.enough;
			}
			if (earned || spent || made) {
				Say(std::format("{}: {} gold earned, {} paid, {} goods made.{}", days == 1 ? "Yesterday's work"s : std::format("The last {} days", days), earned, spent, made,
					enough ? "" : " The purse is empty, so work slows down."));
			}
		}

		void TakeOut(Resident gone)
		{
			std::erase_if(all.people, [&](const Resident& p) { return p.id == gone.id; });
			if (const auto home = all.FindHome(gone.home)) {
				gone.bed = gone.spot = 0;
				Fill(gone, *home, nullptr);  // the home's marker takes their place, which ends their routines
			}
			if (const auto a = Find<RE::Actor>(gone.id)) {
				LeaveFaction(a, forms.activity);
				LeaveFaction(a, forms.household);
				a->EvaluatePackage(true, false);
			}
		}

		std::string InWords(const Resident& p, RE::Actor* a, Doing what)
		{
			if (!a) {
				return "Cannot be found";
			}
			if (a->IsDead()) {
				return "Dead";
			}
			if (a->IsPlayerTeammate()) {
				return "Travelling with you";
			}
			if (p.paused) {
				return "Living their own life (routine paused)";
			}
			const auto home = all.FindHome(p.home);
			const auto cell = a->GetParentCell();
			if (what == Doing::kSpot && p.away) {
				return About(p.job).doing + ", away from home"s;
			}
			if (!home || !cell || cell->GetFormID() != home->cell) {
				return "On the way home";
			}
			switch (what) {
			case Doing::kSleep:
				return "Sleeping";
			case Doing::kMeal:
				return "At the table";
			case Doing::kFire:
				return "By the fire";
			case Doing::kSpot:
				return About(p.job).doing;
			default:
				return "At home";
			}
		}

		/// Keeps everyone's day going. Runs every couple of seconds and after every change.
		void Tick()
		{
			const auto player = Player();
			const auto cell = player->GetParentCell();
			const auto here = cell ? all.FindHome(cell->GetFormID()) : nullptr;
			const bool arrived = cell && cell->GetFormID() != lastCell;
			const auto hour = RE::Calendar::GetSingleton()->GetHour();
			if (cell) {
				lastCell = cell->GetFormID();
			}

			Work();
			if (here && arrived && all.settings.collect) {
				HandOver(all.purse - kReserve, true);
			}

			std::vector<RE::TESObjectREFR*> beds;
			if (here) {
				beds = Beds(cell);
				for (auto& p : all.people) {
					if (p.home != here->cell) {
						continue;
					}
					if (std::ranges::find(beds, p.bed, &RE::TESObjectREFR::GetFormID) == beds.end()) {
						p.bed = 0;  // none yet, or a mod has taken theirs away
						for (const auto b : beds) {
							if (!all.InBed(b->GetFormID())) {
								p.bed = b->GetFormID();
								break;
							}
						}
					}
					if (const auto b = Find(p.bed)) {
						Borrow(b);
					}
				}
				for (const auto& b : std::vector(all.beds)) {
					GiveBack(b.id);
				}
			}

			view.people.clear();
			for (auto& p : all.people) {
				const auto a = Find<RE::Actor>(p.id);
				const auto home = all.FindHome(p.home);
				auto       what = Doing::kOwnLife;
				if (a && home && !a->IsDead()) {
					Fill(p, *home, a);
					if (!p.paused && !a->IsPlayerTeammate()) {
						what = Planned(p.routine, hour, p.bed, home->places[kTable], home->places[kHearth], p.spot);
						if (here == home && arrived && all.settings.bringHome && !(what == Doing::kSpot && p.away) && a->GetParentCell() != cell && !a->Is3DLoaded()) {
							a->MoveTo(Find(home->places[kMiddle]));
						}
					}
					Do(a, what);
				}
				view.people.push_back({ p, InWords(p, a, what) });
			}

			view.inGame = true;
			view.homes = all.homes;
			view.settings = all.settings;
			view.here = here ? here->cell : 0;
			view.cellName = cell && cell->GetName() ? cell->GetName() : "";
			view.whyNot = here ? "This is already your home" : WhyNot(cell);
			view.status = status;
			view.purse = all.purse;
			view.carrying = Gold() ? player->GetItemCount(Gold()) : 0;
			view.accounts = all.accounts;
			view.behind = all.behind;
			view.store.clear();
			for (const auto& g : all.store) {
				const auto item = Find<RE::TESBoundObject>(g.id);
				view.store.push_back({ item && item->GetName() && *item->GetName() ? item->GetName() : "Something from a missing mod", g.count });
			}
			auto tomorrow = all;
			view.expected = WorkDay(tomorrow, 0, SkillOf);
			view.beds.clear();
			for (int n = 0; const auto b : beds) {
				const std::string name = b->GetDisplayFullName();
				view.beds.push_back({ b->GetFormID(), std::format("{} {}", name.empty() ? "Bed" : name, ++n), all.InBed(b->GetFormID()) });
			}
			view.nearby.clear();
			for (const auto& h : RE::ProcessLists::GetSingleton()->highActorHandles) {
				if (const auto a = h.get(); a && !a->IsPlayerRef() && player->GetDistance(a.get()) < 2500 && !all.FindPerson(a->GetFormID()) && WhyNot(a.get()).empty()) {
					view.nearby.push_back({ a->GetFormID(), a->GetDisplayFullName() });
				}
			}
		}

		// ---- what you can do ---------------------------------------------------
		void DoClaim()
		{
			const auto cell = Player()->GetParentCell();
			if (const auto why = WhyNot(cell); !why.empty()) {
				Say(why + ".");
				return;
			}
			const std::string name = cell->GetName() ? cell->GetName() : "";
			Home              home{ .cell = cell->GetFormID(), .name = name.empty() ? "My home" : name };
			MarkHere(home.places[kMiddle]);
			LookForPlaces(home, cell);
			all.homes.push_back(home);
			Player()->AddToFaction(forms.household, 0);
			const auto beds = Beds(cell).size();
			Say(std::format("{} is now your home. Beds: {}. {}{}", home.name, beds, home.places[kTable] ? "Table found. " : "No table found. ",
				home.places[kHearth] ? "Hearth found." : "No hearth found."));
		}

		void DoMoveIn(RE::Actor* a, Home* home)
		{
			if (!a || !home) {
				Say("Look at someone and cast it again.");
				return;
			}
			const std::string name = a->GetDisplayFullName();
			if (const auto p = all.FindPerson(a->GetFormID())) {
				if (p->home == home->cell) {
					Say(name + " already lives at " + home->name + ".");
					return;
				}
				p->home = home->cell;
				p->bed = p->spot = 0;
				p->away = false;
			} else if (const auto why = WhyNot(a); !why.empty()) {
				Say(why + ".");
				return;
			} else if (const int slot = all.FreeSlot(); slot < 0) {
				Say(std::format("Your homes are full: {} people can live in them.", kSlots));
				return;
			} else {
				all.people.push_back({ .id = a->GetFormID(), .name = name, .slot = slot, .home = home->cell });
				a->AddToFaction(forms.household, 0);
			}
			Say(name + " now lives at " + home->name + (a->IsPlayerTeammate() ? ", and goes there when they stop following you." : "."));
		}

		/// The home you are in, or else the one you claimed last.
		Home* Current()
		{
			const auto cell = Player()->GetParentCell();
			const auto here = cell ? all.FindHome(cell->GetFormID()) : nullptr;
			return here ? here : all.homes.empty() ? nullptr : &all.homes.back();
		}
		bool StandingIn(FormID home)
		{
			const auto cell = Player()->GetParentCell();
			if (cell && cell->GetFormID() == home) {
				return true;
			}
			Say("Stand in that home first.");
			return false;
		}

		class Casting final : public RE::BSTEventSink<RE::TESSpellCastEvent>
		{
		public:
			RE::BSEventNotifyControl ProcessEvent(const RE::TESSpellCastEvent* e, RE::BSTEventSource<RE::TESSpellCastEvent>*) override
			{
				if (e && e->object && e->object->IsPlayerRef() && forms && forms.spell->GetFormID() == e->spell) {
					Later([] {
						// In a house that could be yours, only someone right under the crosshair means "move in".
						const bool claimable = WhyNot(Player()->GetParentCell()).empty();
						const auto someone = Aimed(!claimable);
						if (all.homes.empty() || (claimable && !someone)) {
							DoClaim();
						} else {
							DoMoveIn(someone.get(), Current());
						}
					});
				}
				return RE::BSEventNotifyControl::kContinue;
			}
		};
	}

	void Install()
	{
		const auto data = RE::TESDataHandler::GetSingleton();
		forms = { data->LookupForm<RE::SpellItem>(0x801, kPlugin), data->LookupForm<RE::TESFaction>(0x802, kPlugin),
			data->LookupForm<RE::TESFaction>(0x803, kPlugin), data->LookupForm<RE::TESQuest>(0x804, kPlugin) };
		if (!forms) {
			logger::error("HearthAndHold.esp is not enabled");
			Lock l(lock);
			view.status = "HearthAndHold.esp is not enabled. Tick it in your mod manager's plugin list.";
			return;
		}
		static Casting casting;
		RE::ScriptEventSourceHolder::GetSingleton()->AddEventSink<RE::TESSpellCastEvent>(&casting);
		std::thread([] {
			for (;;) {
				std::this_thread::sleep_for(2s);
				if (playing && !queued.exchange(true)) {
					SKSE::GetTaskInterface()->AddTask([] {
						queued = false;
						const auto ui = RE::UI::GetSingleton();
						if (playing && Player()->Is3DLoaded() && !(ui && ui->IsMenuOpen(RE::LoadingMenu::MENU_NAME))) {
							Lock l(lock);
							Tick();
						}
					});
				}
			}
		}).detach();
	}

	void OnLoaded()
	{
		if (!forms) {
			return;
		}
		if (!Player()->HasSpell(forms.spell)) {
			Player()->AddSpell(forms.spell);
		}
		if (!forms.quest->IsEnabled() && !forms.quest->Start()) {
			logger::error("The household quest did not start: nobody will follow their routine");
		}
		playing = true;
	}
	void Pause() { playing = false; }

	View GetView()
	{
		Lock l(lock);
		return view;
	}

	void Claim() { Later(DoClaim); }
	void Release(FormID id)
	{
		Later([=] {
			const auto home = all.FindHome(id);
			if (!home) {
				return;
			}
			for (const auto& p : std::vector(all.people)) {
				if (p.home == id) {
					TakeOut(p);
				}
			}
			for (const auto& b : std::vector(all.beds)) {
				GiveBack(b.id);
			}
			Say(home->name + " is no longer your home.");
			std::erase_if(all.homes, [&](const Home& h) { return h.cell == id; });
		});
	}
	void Rename(FormID id, std::string name)
	{
		Later([=] {
			if (const auto home = all.FindHome(id); home && !name.empty()) {
				home->name = name;
			}
		});
	}
	void SetPlaceHere(FormID id, Place place)
	{
		Later([=] {
			if (const auto home = all.FindHome(id); home && StandingIn(id)) {
				MarkHere(home->places[place]);
				Say(place == kTable ? "Meals happen here now." : place == kHearth ? "Evenings are spent here now." : "This is now the middle of the home.");
			}
		});
	}
	void FindPlaces(FormID id)
	{
		Later([=] {
			if (const auto home = all.FindHome(id); home && StandingIn(id)) {
				LookForPlaces(*home, Player()->GetParentCell());
				Say("Looked for the table and hearth again.");
			}
		});
	}
	void MoveIn(FormID person, FormID home)
	{
		Later([=] { DoMoveIn(Find<RE::Actor>(person), all.FindHome(home)); });
	}
	void MoveOut(FormID person)
	{
		Later([=] {
			if (const auto p = all.FindPerson(person)) {
				const auto copy = *p;
				TakeOut(copy);
				GiveBack(copy.bed);
				Say(copy.name + " has moved out.");
			}
		});
	}
	void GiveBed(FormID person, FormID bed)
	{
		Later([=] {
			if (const auto p = all.FindPerson(person); p && StandingIn(p->home)) {
				p->bed = bed;  // Tick takes care of who owns which
			}
		});
	}
	void SetSpotHere(FormID person, bool on)
	{
		Later([=] {
			const auto p = all.FindPerson(person);
			if (!p) {
				return;
			}
			if (on) {
				const auto cell = Player()->GetParentCell();
				MarkHere(p->spot);
				p->away = !cell || cell->GetFormID() != p->home;
				Say(p->name + (p->job == Job::kNone ? " spends the day here now." : " works here now."));
			} else {
				p->spot = 0;
				p->away = false;
			}
		});
	}
	void SetJob(FormID person, Job job)
	{
		Later([=] {
			const auto p = all.FindPerson(person);
			if (!p || p->job == job) {
				return;
			}
			p->job = job;
			p->days = p->made = 0;  // a new trade is learned from the start
			p->progress = 0;
			const auto cell = Player()->GetParentCell();
			const auto place = cell && cell->GetFormID() == p->home ? Workplace(cell, job) : nullptr;
			if (place) {
				if (const auto old = Find(p->spot)) {
					old->MoveTo(place);
				} else if (const auto placed = Mark(place)) {
					p->spot = placed->GetFormID();
				}
				p->away = false;
			}
			Say(job == Job::kNone ? p->name + " no longer has a job." :
				std::format("{}'s job is now {}.{}", p->name, About(job).name, place ? " Workplace found." : ""));
		});
	}
	void SetKeep(FormID person, bool on)
	{
		Later([=] {
			if (const auto p = all.FindPerson(person)) {
				p->keep = on;
			}
		});
	}
	void TakeGold()
	{
		Later([] { HandOver(all.purse, false); });
	}
	void TakeGoods()
	{
		Later([] { HandOver(0, true); });
	}
	void AddGold(int amount)
	{
		Later([=] {
			if (const auto gold = Gold(); gold && amount > 0 && Player()->GetItemCount(gold) >= amount) {
				Player()->RemoveItem(gold, amount, RE::ITEM_REMOVE_REASON::kRemove, nullptr, nullptr);
				all.purse += amount;
				Say(std::format("You put {} gold in the household purse.", amount));
			} else {
				Say("You do not have that much gold.");
			}
		});
	}
	void SetRoutine(FormID person, Routine r)
	{
		Later([=] {
			if (const auto p = all.FindPerson(person)) {
				p->routine = r;
			}
		});
	}
	void SetPaused(FormID person, bool on)
	{
		Later([=] {
			if (const auto p = all.FindPerson(person)) {
				p->paused = on;
			}
		});
	}
	void BringHome(FormID person)
	{
		Later([=] {
			const auto p = all.FindPerson(person);
			const auto a = Find<RE::Actor>(person);
			const auto home = p ? all.FindHome(p->home) : nullptr;
			const auto to = home ? Find(home->places[kMiddle]) : nullptr;
			if (!a || !to || a->IsDead()) {
				return;
			}
			if (a->IsPlayerTeammate()) {
				Say(p->name + " is following you. Ask them to go home first.");
				return;
			}
			a->MoveTo(to);
			a->EvaluatePackage(true, false);
			Say(p->name + " is home.");
		});
	}
	void SetSettings(const Settings& s)
	{
		Later([=] { all.settings = s; });
	}

	void RegisterSerialization()
	{
		const auto s = SKSE::GetSerializationInterface();
		s->SetUniqueID('HRTH');
		s->SetSaveCallback([](SKSE::SerializationInterface* i) {
			Lock       l(lock);
			const auto text = ToText(all);
			if (!i->WriteRecord('HOUS', 1, text.data(), static_cast<std::uint32_t>(text.size()))) {
				logger::error("The household could not be saved");
			}
		});
		s->SetLoadCallback([](SKSE::SerializationInterface* i) {
			std::uint32_t type, version, length;
			while (i->GetNextRecordInfo(type, version, length)) {
				if (type != 'HOUS') {
					continue;
				}
				std::string text(length, '\0');
				if (i->ReadRecordData(text.data(), length) != length) {
					logger::error("The save's household is cut short");
					continue;
				}
				Lock l(lock);
				try {
					all = FromText(text, [&](FormID old) {
						FormID now = 0;
						return i->ResolveFormID(old, now) ? now : 0;
					});
					logger::info("Loaded {} homes and {} residents", all.homes.size(), all.people.size());
				} catch (const std::exception& e) {
					logger::error("The save's household is damaged: {}", e.what());
				}
			}
		});
		s->SetRevertCallback([](SKSE::SerializationInterface*) {
			Lock l(lock);
			playing = false;
			all = {};
			view = {};
			status = "Ready.";
			lastCell = 0;
		});
	}
}
