#include "Household.h"

#include <algorithm>
#include <cmath>

#include <nlohmann/json.hpp>

namespace Hold
{
	Home* Household::FindHome(FormID cell)
	{
		const auto it = std::ranges::find(homes, cell, &Home::cell);
		return cell && it != homes.end() ? &*it : nullptr;
	}
	Resident* Household::FindPerson(FormID id)
	{
		const auto it = std::ranges::find(people, id, &Resident::id);
		return id && it != people.end() ? &*it : nullptr;
	}
	int Household::FreeSlot() const
	{
		for (int s = 0; s < kSlots; ++s) {
			if (std::ranges::find(people, s, &Resident::slot) == people.end()) {
				return s;
			}
		}
		return -1;
	}
	int Household::InBed(FormID bed) const
	{
		return bed ? static_cast<int>(std::ranges::count(people, bed, &Resident::bed)) : 0;
	}

	namespace
	{
		constexpr FormID kCrops[]{ 0x64B41, 0x64B3F, 0x4B0BA, 0x669A5, 0x64B40, 0x64B42 };  // potato, cabbage, wheat, leek, carrot, tomato
		constexpr FormID kGame[]{ 0x669A2, 0x3AD90, 0x65C9E, 0x3AD74 };                     // venison, deer hide, rabbit, wolf pelt
		constexpr FormID kWood[]{ 0x6F993 };
		constexpr FormID kOre[]{ 0x71CF3, 0x5ACDB, 0x71CF3, 0x5ACDF };                      // iron, corundum, iron, silver
		constexpr FormID kMetal[]{ 0x5ACE4, 0x800E4, 0x5ACE5, 0x13986 };                    // iron ingot, leather strips, steel ingot, steel dagger
		constexpr FormID kPotions[]{ 0x3EADE, 0x39BE8, 0x3EAE1 };                           // health, stamina, magicka
		constexpr FormID kGems[]{ 0x2E4E3, 0x2E4E5, 0x2E4E3, 0x2E4F3 };                     // petty, lesser, petty, common; filled
		constexpr FormID kMeals[]{ 0x65C97, 0xF431E, 0xF431D, 0xEBA01, 0xF4314 };           // bread, vegetable soup, venison, apple cabbage, beef stew
		constexpr JobInfo kJobInfo[]{
			{ "none", "No job", "Busy with their day", "Their time is their own.", 0, 0, Skill::kNone, {} },
			{ "housekeeper", "Housekeeper", "Keeping house", "Halves what their home costs you.", 0, 0, Skill::kNone, {} },
			{ "farmer", "Farmer", "Working the land", "Grows vegetables and wheat.", 30, 8, Skill::kNone, kCrops },
			{ "hunter", "Hunter", "Out hunting", "Brings back meat, hides and pelts.", 40, 4, Skill::kArchery, kGame },
			{ "woodcutter", "Woodcutter", "Cutting wood", "Chops firewood.", 30, 12, Skill::kNone, kWood },
			{ "miner", "Miner", "Mining", "Digs up iron, corundum and silver ore.", 40, 4, Skill::kNone, kOre },
			{ "smith", "Smith", "At the forge", "Makes ingots, leather strips and daggers.", 50, 3, Skill::kSmithing, kMetal },
			{ "alchemist", "Alchemist", "Brewing potions", "Brews health, stamina and magicka potions.", 50, 1.5f, Skill::kAlchemy, kPotions },
			{ "enchanter", "Enchanter", "At the enchanting table", "Fills soul gems.", 50, 1, Skill::kEnchanting, kGems },
			{ "cook", "Cook", "Cooking", "Bakes bread and cooks soups and stews.", 30, 4, Skill::kNone, kMeals },
			{ "trader", "Trader", "Trading", "Earns gold, and gets a better price for what the others sell.", 45, 0, Skill::kSpeech, {} },
		};
		static_assert(std::size(kJobInfo) == static_cast<std::size_t>(Job::kJobs));
	}
	const JobInfo& About(Job job)
	{
		const auto i = static_cast<std::size_t>(job);
		return kJobInfo[i < std::size(kJobInfo) ? i : 0];
	}

	Day WorkDay(Household& h, int day, const std::function<std::optional<float>(const Resident&)>& skill)
	{
		Day                                            d{ .day = day };
		std::vector<std::pair<Resident*, float>>       working;
		const bool                                     employs = std::ranges::any_of(h.people, [](const Resident& p) { return p.job != Job::kNone; });
		for (auto& p : h.people) {
			if (const auto s = p.job == Job::kNone ? std::nullopt : skill(p)) {
				working.emplace_back(&p, std::clamp(*s, 0.0f, 100.0f));
			}
		}
		const auto traders = std::ranges::count_if(working, [](const auto& w) { return w.first->job == Job::kTrader; });
		const float price = 1 + std::min(0.4f, 0.2f * static_cast<float>(traders));
		float       earned = 0;
		for (const auto& [p, s] : working) {
			const auto& job = About(p->job);
			const float practice = static_cast<float>(std::min(p->days, 60)) / 60;
			const float does = (0.6f + 0.4f * s / 100 + 0.5f * practice) * (h.behind ? 0.5f : 1) * h.settings.output;
			if (p->keep && !job.goods.empty()) {
				p->progress += job.units * does;
				for (; p->progress >= 1; --p->progress, ++d.made) {
					const auto id = job.goods[static_cast<std::size_t>(p->made++) % job.goods.size()];
					const auto it = std::ranges::find(h.store, id, &Good::id);
					it == h.store.end() ? h.store.push_back({ id, 1 }) : void(++it->count);
				}
			} else {
				earned += static_cast<float>(job.gold) * does * (job.goods.empty() ? 1 : price);
			}
			++p->days;
		}
		d.earned = static_cast<int>(std::lround(earned));
		if (employs) {  // a home where nobody works costs nothing
			d.wages = static_cast<int>(working.size()) * h.settings.wage;
			for (const auto& home : h.homes) {
				const bool kept = std::ranges::any_of(working, [&](const auto& w) { return w.first->home == home.cell && w.first->job == Job::kHousekeeper; });
				d.upkeep += kept ? h.settings.upkeep / 2 : h.settings.upkeep;
			}
		}
		const int left = h.purse + d.earned - d.wages - d.upkeep;
		d.enough = left >= 0;
		h.behind = !d.enough;
		h.purse = std::max(0, left);
		h.accounts.push_back(d);
		if (h.accounts.size() > kAccounts) {
			h.accounts.erase(h.accounts.begin());
		}
		return d;
	}

	Doing Planned(const Routine& r, float hour, bool hasBed, bool hasTable, bool hasHearth, bool hasSpot)
	{
		// Count from waking up, so that a bedtime after midnight needs no special case.
		const auto since = [&](float h) {
			const float d = std::fmod(h - r.wake, 24.0f);
			return d < 0 ? d + 24 : d;
		};
		const float now = since(hour), bed = since(r.bed), dinner = since(r.dinner);
		constexpr float kBreakfast = 1, kDinner = 1.5f;
		if (now >= bed) {
			return hasBed ? Doing::kSleep : Doing::kHome;
		}
		const bool dines = dinner < bed;  // otherwise they are asleep by then
		if (now < kBreakfast || (dines && now >= dinner && now < dinner + kDinner)) {
			return hasTable ? Doing::kMeal : Doing::kHome;
		}
		if (dines && now >= dinner) {
			return hasHearth ? Doing::kFire : Doing::kHome;
		}
		return hasSpot ? Doing::kSpot : Doing::kHome;
	}

	Looks Recognise(std::string_view model)
	{
		const auto  cut = model.find_last_of("\\/");
		std::string name{ cut == model.npos ? model : model.substr(cut + 1) };
		std::ranges::transform(name, name.begin(), [](unsigned char c) { return static_cast<char>(std::tolower(c)); });
		const auto has = [&](std::initializer_list<const char*> words) {
			return std::ranges::any_of(words, [&](const char* w) { return name.contains(w); });
		};
		if (has({ "sign", "marker" })) {
			return Looks::kNothing;
		}
		if (has({ "firepit", "fireplace", "hearth", "campfire" })) {
			return Looks::kHearth;
		}
		if (has({ "table" }) && !has({ "stable", "tablecloth", "retractable", "enchant", "alchemy", "embalming", "endtable", "nighttable", "ware" })) {
			return Looks::kTable;
		}
		return Looks::kNothing;
	}

	using nlohmann::json;

	std::string ToText(const Household& h)
	{
		json j{ { "version", 1 }, { "homes", json::array() }, { "people", json::array() }, { "beds", json::array() } };
		for (const auto& o : h.homes) {
			j["homes"].push_back({ { "cell", o.cell }, { "name", o.name }, { "places", o.places } });
		}
		for (const auto& p : h.people) {
			j["people"].push_back({ { "id", p.id }, { "name", p.name }, { "slot", p.slot }, { "home", p.home }, { "bed", p.bed }, { "spot", p.spot },
				{ "wake", p.routine.wake }, { "dinner", p.routine.dinner }, { "sleep", p.routine.bed }, { "paused", p.paused }, { "away", p.away },
				{ "job", About(p.job).id }, { "keep", p.keep }, { "progress", p.progress }, { "made", p.made }, { "days", p.days } });
		}
		j["store"] = json::array();
		for (const auto& g : h.store) {
			j["store"].push_back({ { "id", g.id }, { "count", g.count } });
		}
		j["accounts"] = json::array();
		for (const auto& d : h.accounts) {
			j["accounts"].push_back({ { "day", d.day }, { "earned", d.earned }, { "wages", d.wages }, { "upkeep", d.upkeep }, { "made", d.made }, { "enough", d.enough } });
		}
		j["purse"] = h.purse;
		j["today"] = h.today;
		j["behind"] = h.behind;
		for (const auto& b : h.beds) {
			j["beds"].push_back({ { "id", b.id }, { "owner", b.owner } });
		}
		const auto& s = h.settings;
		j["settings"] = { { "bringHome", s.bringHome }, { "anyHouse", s.anyHouse }, { "anyone", s.anyone }, { "messages", s.messages },
			{ "collect", s.collect }, { "wage", s.wage }, { "upkeep", s.upkeep }, { "output", s.output } };
		return j.dump(-1, ' ', false, json::error_handler_t::replace);  // names may not be UTF-8
	}

	Household FromText(const std::string& text, const std::function<FormID(FormID)>& resolve)
	{
		const auto j = json::parse(text);
		const auto id = [&](const json& o, const char* key) {
			const auto v = o.value(key, FormID{});
			return v ? resolve(v) : 0;
		};
		const auto hour = [](const json& o, const char* key, float usual) { return std::clamp(o.value(key, usual), 0.0f, 24.0f); };
		Household  h;
		for (const auto& o : j.at("homes")) {
			Home n{ .cell = id(o, "cell"), .name = o.value("name", "Home") };
			auto places = o.value("places", std::vector<FormID>{});
			places.resize(kPlaces);
			for (int i = 0; i < kPlaces; ++i) {
				n.places[i] = places[i] ? resolve(places[i]) : 0;
			}
			if (n.cell && !h.FindHome(n.cell)) {
				h.homes.push_back(std::move(n));
			}
		}
		for (const auto& o : j.at("people")) {
			Resident r{ .id = id(o, "id"), .name = o.value("name", ""), .slot = o.value("slot", -1), .home = id(o, "home"), .bed = id(o, "bed"), .spot = id(o, "spot"),
				.routine = { hour(o, "wake", 7), hour(o, "dinner", 18), hour(o, "sleep", 22) }, .paused = o.value("paused", false), .away = o.value("away", false),
				.keep = o.value("keep", false), .progress = std::clamp(o.value("progress", 0.0f), 0.0f, 1.0f), .made = std::max(0, o.value("made", 0)), .days = std::max(0, o.value("days", 0)) };
			const auto job = o.value("job", "none");
			for (int i = 0; i < static_cast<int>(Job::kJobs); ++i) {
				if (job == About(static_cast<Job>(i)).id) {
					r.job = static_cast<Job>(i);
				}
			}
			const bool taken = std::ranges::find(h.people, r.slot, &Resident::slot) != h.people.end();
			if (r.id && h.FindHome(r.home) && r.slot >= 0 && r.slot < kSlots && !taken && !h.FindPerson(r.id)) {
				h.people.push_back(std::move(r));
			}
		}
		for (const auto& o : j.at("beds")) {
			if (const Bed b{ id(o, "id"), id(o, "owner") }; b.id) {
				h.beds.push_back(b);
			}
		}
		// Saves from before there were jobs have none of these.
		for (const auto& o : j.value("store", json::array())) {
			if (const Good g{ id(o, "id"), o.value("count", 0) }; g.id && g.count > 0) {
				h.store.push_back(g);
			}
		}
		for (const auto& o : j.value("accounts", json::array())) {
			h.accounts.push_back({ o.value("day", 0), o.value("earned", 0), o.value("wages", 0), o.value("upkeep", 0), o.value("made", 0), o.value("enough", true) });
		}
		h.purse = std::max(0, j.value("purse", 0));
		h.today = j.value("today", -1);
		h.behind = j.value("behind", false);
		const auto s = j.value("settings", json::object());
		const Settings usual;
		h.settings = { s.value("bringHome", usual.bringHome), s.value("anyHouse", usual.anyHouse), s.value("anyone", usual.anyone), s.value("messages", usual.messages),
			s.value("collect", usual.collect), std::clamp(s.value("wage", usual.wage), 0, 1000), std::clamp(s.value("upkeep", usual.upkeep), 0, 1000), std::clamp(s.value("output", usual.output), 0.0f, 10.0f) };
		return h;
	}
}
