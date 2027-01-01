#include "Household.h"

#include <cstdio>
#include <cstdlib>

using namespace Hold;
#define CHECK(x) \
	if (!(x)) { std::printf("line %d: %s\n", __LINE__, #x); std::exit(1); }

int main()
{
	const auto at = [](Routine r, float h) { return Planned(r, h, true, true, true, true); };
	const Routine day;  // 7, 18, 22
	CHECK(at(day, 3) == Doing::kSleep);
	CHECK(at(day, 6.99f) == Doing::kSleep);
	CHECK(at(day, 7) == Doing::kMeal);
	CHECK(at(day, 8.5f) == Doing::kSpot);
	CHECK(at(day, 18.5f) == Doing::kMeal);
	CHECK(at(day, 20) == Doing::kFire);
	CHECK(at(day, 22) == Doing::kSleep);
	CHECK(at(day, 24) == Doing::kSleep);
	const Routine owl{ 12, 21, 3 };
	CHECK(at(owl, 1) == Doing::kFire);
	CHECK(at(owl, 3.5f) == Doing::kSleep);
	CHECK(at(owl, 11.5f) == Doing::kSleep);
	CHECK(at(owl, 15) == Doing::kSpot);
	const Routine early{ 5, 20, 19 };  // in bed before dinner
	CHECK(at(early, 18.9f) == Doing::kSpot);
	CHECK(at(early, 20) == Doing::kSleep);
	CHECK(Planned(day, 23, false, true, true, true) == Doing::kHome);
	CHECK(Planned(day, 18.5f, true, false, true, true) == Doing::kHome);
	CHECK(Planned(day, 20, true, true, false, true) == Doing::kHome);
	CHECK(Planned(day, 12, true, true, true, false) == Doing::kHome);

	CHECK(Recognise("Architecture\\Farmhouse\\Interior\\FarmInt2Hearth02.nif") == Looks::kHearth);
	CHECK(Recognise("Clutter\\WoodFires\\FireplaceWood01Burning.nif") == Looks::kHearth);
	CHECK(Recognise("Clutter\\Signage\\Inns\\SignFrozenHearth01.nif") == Looks::kNothing);
	CHECK(Recognise("Furniture\\CommonTableTwoBenches.nif") == Looks::kTable);
	CHECK(Recognise("Furniture\\LeanTableMarker.nif") == Looks::kNothing);
	CHECK(Recognise("Architecture\\Riften\\RTStables01.nif") == Looks::kNothing);
	CHECK(Recognise("") == Looks::kNothing);

	Household h;
	h.homes = { { 0x10, "Breezehome \xE9", { 1, 2, 0 } }, { 0x20, "Gone", {} } };
	h.people = { { 0x30, "Kaidan", 0, 0x10, 0x40, 0, { 6, 19, 23 }, true }, { 0x31, "Val", 1, 0x20 }, { 0x32, "Lydia", 2, 0x10, 0x40 } };
	h.beds = { { 0x40, 0x50 } };
	h.settings.anyHouse = true;
	CHECK(h.FreeSlot() == 3 && h.InBed(0x40) == 2 && h.InBed(0) == 0 && !h.FindHome(0));
	const auto back = FromText(ToText(h), [](FormID i) { return i == 0x20 ? 0 : i + 0x1000; });
	CHECK(back.homes.size() == 1 && back.homes[0].cell == 0x1010 && back.homes[0].places[1] == 0x1002 && back.homes[0].places[2] == 0);
	CHECK(back.people.size() == 2 && back.people[0].bed == 0x1040 && back.people[0].paused && back.people[0].spot == 0);
	CHECK((back.people[0].routine == Routine{ 6, 19, 23 }) && back.people[1].slot == 2);
	CHECK(back.beds.size() == 1 && back.beds[0].owner == 0x1050 && back.settings == h.settings);
	CHECK(back.today == -1 && back.people[0].job == Job::kNone);

	// ---- a day's work
	const auto skilled = [](float s) { return [=](const Resident&) { return std::optional{ s }; }; };
	Household  w;
	w.homes = { { 0x10, "Breezehome", {} } };
	w.people = { { 0x30, "Kaidan", 0, 0x10 } };
	WorkDay(w, 1, skilled(100));
	CHECK(w.purse == 0 && !w.behind && w.accounts[0].upkeep == 0);  // nobody works: no costs either
	w.people[0].job = Job::kSmith;
	auto d = WorkDay(w, 2, skilled(100));
	CHECK(d.earned == 50 && d.wages == 10 && d.upkeep == 15 && w.purse == 25 && w.store.empty() && w.people[0].days == 1);
	w.people[0].keep = true;
	w.people[0].days = 0;
	d = WorkDay(w, 3, skilled(100));
	CHECK(d.made == 3 && d.earned == 0 && w.store.size() == 3 && w.purse == 0 && !w.behind);
	d = WorkDay(w, 4, skilled(100));
	CHECK(!d.enough && w.behind && w.purse == 0 && d.made == 3);
	d = WorkDay(w, 5, skilled(100));
	CHECK(d.made == 1);  // half, and the rest carries over
	const auto before = w.store.size();
	d = WorkDay(w, 6, [](const Resident&) { return std::optional<float>{}; });  // travelling with you
	CHECK(d.made == 0 && d.wages == 0 && d.upkeep == 15 && w.store.size() == before);
	w.behind = false;
	w.people = { { 0x30, "A", 0, 0x10 }, { 0x31, "B", 1, 0x10 }, { 0x32, "C", 2, 0x10 } };
	w.people[0].job = Job::kFarmer;
	w.people[1].job = Job::kTrader;
	w.people[2].job = Job::kHousekeeper;
	d = WorkDay(w, 7, skilled(100));
	CHECK(d.earned == 30 * 1.2f + 45 && d.upkeep == 7 && d.wages == 30);
	w.people[0].days = 60;
	w.people[1].job = Job::kNone;
	CHECK(WorkDay(w, 8, skilled(100)).earned == 45);  // practice pays
	for (int i = 9; i < 30; ++i) {
		WorkDay(w, i, skilled(0));
	}
	CHECK(w.accounts.size() == kAccounts && w.accounts.back().day == 29);
	w.today = 29;
	w.people[2].away = true;
	w.settings.wage = 25;
	const auto again = FromText(ToText(w), [](FormID i) { return i; });
	CHECK(again.purse == w.purse && again.today == 29 && again.settings == w.settings && again.accounts.back().earned == w.accounts.back().earned);
	CHECK(again.people[2].job == Job::kHousekeeper && again.people[2].away && again.people[0].days == w.people[0].days && again.store.size() == w.store.size());
	const auto old = FromText(R"({"homes":[{"cell":16}],"people":[{"id":48,"slot":0,"home":16}],"beds":[]})", [](FormID i) { return i; });
	CHECK(old.people.size() == 1 && old.purse == 0 && old.today == -1 && old.settings == Settings{});

	bool threw = false;
	try { FromText("{", [](FormID i) { return i; }); } catch (const std::exception&) { threw = true; }
	CHECK(threw);
	std::puts("household: all checks passed");
}
