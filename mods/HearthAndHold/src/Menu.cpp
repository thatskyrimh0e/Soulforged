#include "Menu.h"

#include "Estate.h"

#include <SKSEMenuFramework.h>

namespace Hold::Menu
{
	namespace
	{
		namespace ui = ImGuiMCP;

		std::string Clock(float h)
		{
			const int minutes = static_cast<int>(h * 60 + 0.5f) % (24 * 60);
			const int hour = minutes / 60;
			return std::format("{}:{:02} {}", hour % 12 ? hour % 12 : 12, minutes % 60, hour < 12 ? "AM" : "PM");
		}
		bool Hour(const char* label, float& h)
		{
			ui::SetNextItemWidth(300);
			const bool moved = ui::SliderFloat(label, &h, 0, 23.75f, Clock(h).c_str());
			h = std::round(h * 4) / 4;  // quarters of an hour
			return moved;
		}
		/// False, with the reason on screen, when there is nothing to show yet.
		bool InGame(const Estate::View& v)
		{
			if (!v.inGame) {
				ui::TextWrapped("%s", v.status.empty() ? "Load a game first." : v.status.c_str());
			}
			return v.inGame;
		}

		void HomeDetails(const Estate::View& v, const Home& home)
		{
			static FormID      naming = 0;
			static char        name[64]{};
			static FormID      leaving = 0;
			if (naming != home.cell) {
				naming = home.cell;
				name[home.name.copy(name, sizeof(name) - 1)] = 0;
				leaving = 0;
			}
			ui::SeparatorText(home.name.c_str());
			ui::SetNextItemWidth(300);
			ui::InputText("Name", name, sizeof(name));
			if (name[0] && home.name != name) {
				ui::SameLine();
				if (ui::Button("Save name")) {
					Estate::Rename(home.cell, name);
				}
			}
			ui::Spacing();
			const auto living = std::ranges::count(v.people, home.cell, [](const auto& p) { return p.home; });
			ui::Text("People living here: %d", static_cast<int>(living));
			const bool here = v.here == home.cell;
			if (here) {
				ui::Text("Beds: %d", static_cast<int>(v.beds.size()));
			}
			ui::Text("Meals: %s", home.places[kTable] ? "at the table" : "no table set, so they eat anywhere");
			ui::Text("Evenings: %s", home.places[kHearth] ? "by the fire" : "no hearth set, so they relax anywhere");

			ui::Spacing();
			if (!here) {
				ui::TextDisabled("Go there to change its places and beds.");
			} else {
				ui::TextWrapped("Stand where you want it, then choose:");
				if (ui::Button("Meals happen here")) {
					Estate::SetPlaceHere(home.cell, kTable);
				}
				ui::SameLine();
				if (ui::Button("Evenings are spent here")) {
					Estate::SetPlaceHere(home.cell, kHearth);
				}
				ui::SameLine();
				if (ui::Button("Find both for me")) {
					Estate::FindPlaces(home.cell);
				}
			}
			ui::Spacing();
			ui::Separator();
			if (leaving != home.cell) {
				if (ui::Button("Give up this home")) {
					leaving = home.cell;
				}
			} else {
				ui::TextWrapped("Everyone here will move out. The house itself and everything in it stay as they are.");
				if (ui::Button("Yes, give it up")) {
					Estate::Release(home.cell);
					leaving = 0;
				}
				ui::SameLine();
				if (ui::Button("Keep it")) {
					leaving = 0;
				}
			}
		}

		void __stdcall HomesPage()
		{
			static FormID selected = 0;
			const auto    v = Estate::GetView();
			if (!InGame(v)) {
				return;
			}
			if (v.whyNot.empty()) {
				if (ui::Button(std::format("Make {} my home", v.cellName.empty() ? "this house" : v.cellName).c_str())) {
					Estate::Claim();
				}
			} else if (!v.here) {
				ui::TextDisabled("%s", (v.whyNot + ".").c_str());
			}
			if (v.homes.empty()) {
				ui::TextWrapped("You have no homes yet. Go inside a house and claim it here, or cast the Hearth & Hold spell.");
			}
			for (const auto& h : v.homes) {
				if (ui::Selectable(std::format("{}{}##{}", h.name, v.here == h.cell ? "  (you are here)" : "", h.cell).c_str(), h.cell == selected)) {
					selected = h.cell;
				}
			}
			auto it = std::ranges::find(v.homes, selected, &Home::cell);
			if (it == v.homes.end()) {
				it = std::ranges::find(v.homes, v.here, &Home::cell);
			}
			if (it != v.homes.end()) {
				selected = it->cell;
				HomeDetails(v, *it);
			}
			ui::Spacing();
			ui::TextDisabled("%s", v.status.c_str());
		}

		void __stdcall EstatePage()
		{
			const auto v = Estate::GetView();
			if (!InGame(v)) {
				return;
			}
			if (v.homes.empty()) {
				ui::TextWrapped("Claim a home first, on the Homes page.");
				return;
			}
			ui::SeparatorText("The household purse");
			ui::Text("%d gold", v.purse);
			if (v.purse > 0) {
				ui::SameLine();
				if (ui::Button("Take the gold")) {
					Estate::TakeGold();
				}
			}
			for (const int amount : { 100, 500 }) {
				if (v.carrying >= amount) {
					ui::SameLine();
					if (ui::Button(std::format("Put in {}", amount).c_str())) {
						Estate::AddGold(amount);
					}
				}
			}
			if (v.behind) {
				ui::TextWrapped("The purse could not cover yesterday's costs, so everyone is doing half their usual work. It clears once a day's costs are met.");
			}

			const auto working = std::ranges::count_if(v.people, [](const auto& p) { return p.job != Job::kNone; });
			ui::SeparatorText("A day at your estate");
			if (!working) {
				ui::TextWrapped("Nobody has a job yet. Choose one for them on the Household page.");
			} else {
				const auto& d = v.expected;
				const int   costs = d.wages + d.upkeep;
				ui::Text("Earns about %d gold", d.earned);
				ui::Text("Costs %d gold (wages %d, homes %d)", costs, d.wages, d.upkeep);
				ui::Text("Leaves %+d gold a day", d.earned - costs);
				for (const auto& p : v.people) {
					if (p.job != Job::kNone) {
						ui::BulletText("%s, %s: %s", p.name.c_str(), About(p.job).name, p.doing.c_str());
					}
				}
			}

			ui::SeparatorText("In the store");
			for (const auto& s : v.store) {
				ui::BulletText("%s (%d)", s.name.c_str(), s.count);
			}
			if (v.store.empty()) {
				ui::TextDisabled("Empty. Goods come here when someone is told to keep what they make.");
			} else if (ui::Button("Take the goods")) {
				Estate::TakeGoods();
			}

			if (!v.accounts.empty()) {
				ui::SeparatorText("The last few days");
				const int newest = v.accounts.back().day;
				for (auto it = v.accounts.rbegin(); it != v.accounts.rend(); ++it) {
					const int ago = newest - it->day;
					ui::Text("%s: earned %d, paid %d, made %d%s", ago ? std::format("{} {} earlier", ago, ago == 1 ? "day" : "days").c_str() : "Latest", it->earned,
						it->wages + it->upkeep, it->made, it->enough ? "" : "  (not enough in the purse)");
				}
			}
			ui::Spacing();
			ui::TextDisabled("%s", v.status.c_str());
		}

		void JobDetails(const Estate::PersonInfo& p)
		{
			ui::SeparatorText("Their job");
			ui::SetNextItemWidth(300);
			if (ui::BeginCombo("Job", About(p.job).name)) {
				for (int i = 0; i < static_cast<int>(Job::kJobs); ++i) {
					const auto job = static_cast<Job>(i);
					if (ui::Selectable(About(job).name, job == p.job) && job != p.job) {
						Estate::SetJob(p.id, job);
					}
				}
				ui::EndCombo();
			}
			ui::TextDisabled("%s", About(p.job).about);
			if (!About(p.job).goods.empty()) {
				bool keep = p.keep;
				if (ui::Checkbox("Keep what they make instead of selling it", &keep)) {
					Estate::SetKeep(p.id, keep);
				}
			}
			if (p.job != Job::kNone) {
				ui::Text("Days worked: %d", p.days);
				ui::TextDisabled("They get better at it for the first 60 days. A new job starts that over.");
			}
			if (ui::Button(p.job == Job::kNone ? "Spends the day where I am standing" : "Works where I am standing")) {
				Estate::SetSpotHere(p.id, true);
			}
			if (p.spot) {
				ui::SameLine();
				if (ui::Button(p.job == Job::kNone ? "Spends the day anywhere" : "Works anywhere at home")) {
					Estate::SetSpotHere(p.id, false);
				}
			}
			ui::TextDisabled("This can be outside too, such as a field or a mine. Close to home is best, because they walk there.");
		}

		void PersonDetails(const Estate::View& v, const Estate::PersonInfo& p)
		{
			ui::SeparatorText(p.name.c_str());
			ui::Text("Now: %s", p.doing.c_str());

			const auto name = [&](FormID cell) {
				const auto it = std::ranges::find(v.homes, cell, &Home::cell);
				return it == v.homes.end() ? "?"s : it->name;
			};
			ui::SetNextItemWidth(300);
			if (ui::BeginCombo("Home", name(p.home).c_str())) {
				for (const auto& h : v.homes) {
					if (ui::Selectable(std::format("{}##{}", h.name, h.cell).c_str(), h.cell == p.home) && h.cell != p.home) {
						Estate::MoveIn(p.id, h.cell);
					}
				}
				ui::EndCombo();
			}

			const bool here = v.here == p.home;
			if (here) {
				const auto mine = std::ranges::find(v.beds, p.bed, &Estate::BedInfo::id);
				ui::SetNextItemWidth(300);
				if (ui::BeginCombo("Bed", mine == v.beds.end() ? "None free" : mine->name.c_str())) {
					for (const auto& b : v.beds) {
						std::string who;
						for (const auto& o : v.people) {
							if (o.bed == b.id && o.id != p.id) {
								who += (who.empty() ? "  (" : ", ") + o.name;
							}
						}
						if (ui::Selectable(std::format("{}{}{}##{}", b.name, who, who.empty() ? "" : ")", b.id).c_str(), b.id == p.bed)) {
							Estate::GiveBed(p.id, b.id);
						}
					}
					ui::EndCombo();
				}
				ui::TextDisabled("To share a bed with you, give them the one you sleep in.");
			} else {
				ui::TextDisabled("%s", p.bed ? "They have a bed. Go there to change it." : "They choose a free bed the next time you are there.");
			}
			JobDetails(p);

			ui::SeparatorText("Their day");
			static FormID  editing = 0;
			static Routine routine;
			static bool    held = false;
			if (editing != p.id || !held) {
				editing = p.id;
				routine = p.routine;
			}
			held = false;
			bool done = false;
			for (const auto& [label, hour] : { std::pair{ "Wakes up", &routine.wake }, { "Dinner", &routine.dinner }, { "Goes to bed", &routine.bed } }) {
				Hour(label, *hour);
				held |= ui::IsItemActive();
				done |= ui::IsItemDeactivatedAfterEdit();
			}
			if (done) {
				Estate::SetRoutine(p.id, routine);
				held = true;  // until the change has come back
			}
			bool paused = p.paused;
			if (ui::Checkbox("Pause their routine", &paused)) {
				Estate::SetPaused(p.id, paused);
			}
			ui::TextDisabled("Pause it if a quest needs them somewhere else.");

			ui::Spacing();
			if (ui::Button("Bring them home now")) {
				Estate::BringHome(p.id);
			}
			ui::SameLine();
			if (ui::Button("Move out")) {
				Estate::MoveOut(p.id);
			}
		}

		void __stdcall PeoplePage()
		{
			static FormID selected = 0;
			const auto    v = Estate::GetView();
			if (!InGame(v)) {
				return;
			}
			if (v.homes.empty()) {
				ui::TextWrapped("Claim a home first, on the Homes page.");
				return;
			}
			for (const auto& p : v.people) {
				if (ui::Selectable(std::format("{}  -  {}##{}", p.name, p.doing, p.id).c_str(), p.id == selected)) {
					selected = p.id;
				}
			}
			if (v.people.empty()) {
				ui::TextWrapped("Nobody lives with you yet. Invite someone below, or cast the Hearth & Hold spell while looking at them.");
			}
			ui::SetNextItemWidth(300);
			if (ui::BeginCombo("##invite", "Invite someone nearby")) {
				const auto home = v.here ? v.here : v.homes.back().cell;
				for (const auto& n : v.nearby) {
					if (ui::Selectable(std::format("{}##{}", n.name, n.id).c_str(), false)) {
						Estate::MoveIn(n.id, home);
						selected = n.id;
					}
				}
				if (v.nearby.empty()) {
					ui::TextDisabled("Nobody close by can move in");
				}
				ui::EndCombo();
			}
			ui::SameLine();
			ui::TextDisabled("%d of %d places taken", static_cast<int>(v.people.size()), kSlots);
			if (const auto it = std::ranges::find(v.people, selected, [](const auto& p) { return p.id; }); it != v.people.end()) {
				PersonDetails(v, *it);
			}
			ui::Spacing();
			ui::TextDisabled("%s", v.status.c_str());
		}

		void __stdcall SettingsPage()
		{
			const auto v = Estate::GetView();
			if (!InGame(v)) {
				return;
			}
			auto s = v.settings;
			bool changed = ui::Checkbox("Everyone who should be home is there when I arrive", &s.bringHome);
			ui::TextDisabled("Off: they walk, which can take a while if they were far away.");
			changed |= ui::Checkbox("Let me invite anyone, not only followers and friends", &s.anyone);
			ui::TextDisabled("Shopkeepers and quest characters stop doing their own job while they live with you.");
			changed |= ui::Checkbox("Let me claim houses that belong to someone else", &s.anyHouse);
			changed |= ui::Checkbox("Show messages on screen", &s.messages);
			ui::SeparatorText("Work and gold");
			changed |= ui::Checkbox("Hand me the gold and goods when I come home", &s.collect);
			ui::TextDisabled("%d gold stays in the purse for wages.", kReserve);
			// Kept here while a slider is being dragged, and saved when it is let go.
			static Settings money;
			static bool     held = false;
			if (!held) {
				money = s;
			}
			held = false;
			bool       done = false;
			const auto after = [&] {
				held |= ui::IsItemActive();
				done |= ui::IsItemDeactivatedAfterEdit();
			};
			ui::SetNextItemWidth(300);
			ui::SliderInt("Wages for each worker, a day", &money.wage, 0, 100);
			after();
			ui::SetNextItemWidth(300);
			ui::SliderInt("Upkeep for each home, a day", &money.upkeep, 0, 200);
			after();
			ui::SetNextItemWidth(300);
			ui::SliderFloat("How much everyone earns and makes", &money.output, 0, 3, "%.1f times");
			after();
			ui::TextDisabled("Homes only cost upkeep once somebody has a job.");
			if (done) {
				s.wage = std::max(0, money.wage);
				s.upkeep = std::max(0, money.upkeep);
				s.output = std::max(0.0f, money.output);
				changed = held = true;
			}
			if (changed) {
				Estate::SetSettings(s);
			}
			ui::Spacing();
			ui::TextDisabled("These are kept in your save.");
		}
	}

	void Register()
	{
		if (!SKSEMenuFramework::IsInstalled()) {
			logger::warn("SKSE Menu Framework is not installed: the spell works, but there is no menu");
			return;
		}
		SKSEMenuFramework::SetSection("Hearth & Hold");
		SKSEMenuFramework::AddSectionItem("Homes", HomesPage);
		SKSEMenuFramework::AddSectionItem("Household", PeoplePage);
		SKSEMenuFramework::AddSectionItem("Estate", EstatePage);
		SKSEMenuFramework::AddSectionItem("Settings", SettingsPage);
	}
}
