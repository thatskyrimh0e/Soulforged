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
	bool threw = false;
	try { FromText("{", [](FormID i) { return i; }); } catch (const std::exception&) { threw = true; }
	CHECK(threw);
	std::puts("household: all checks passed");
}
