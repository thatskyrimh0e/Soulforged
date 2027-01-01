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
				{ "wake", p.routine.wake }, { "dinner", p.routine.dinner }, { "sleep", p.routine.bed }, { "paused", p.paused } });
		}
		for (const auto& b : h.beds) {
			j["beds"].push_back({ { "id", b.id }, { "owner", b.owner } });
		}
		const auto& s = h.settings;
		j["settings"] = { { "bringHome", s.bringHome }, { "anyHouse", s.anyHouse }, { "anyone", s.anyone }, { "messages", s.messages } };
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
				.routine = { hour(o, "wake", 7), hour(o, "dinner", 18), hour(o, "sleep", 22) }, .paused = o.value("paused", false) };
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
		const auto s = j.value("settings", json::object());
		const Settings usual;
		h.settings = { s.value("bringHome", usual.bringHome), s.value("anyHouse", usual.anyHouse), s.value("anyone", usual.anyone), s.value("messages", usual.messages) };
		return h;
	}
}
