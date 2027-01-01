#pragma once
// Who lives where, and what they do at each hour. Nothing here touches the game, so it can be tested on its own.
#include <array>
#include <cstdint>
#include <functional>
#include <string>
#include <string_view>
#include <vector>

namespace Hold
{
	using FormID = std::uint32_t;
	inline constexpr int kSlots = 16;  // people in all homes together; tools/make_plugin.py makes this many

	/// Also the rank in the activity faction, which decides which of their routines the game runs.
	enum class Doing : int
	{
		kOwnLife = 0,  // following you, paused, or away: nothing here applies
		kSleep = 1,
		kHome = 2,
		kMeal = 3,
		kFire = 4,
		kSpot = 5,
	};

	/// A home's places. The order matches the aliases in the plugin.
	enum Place : int
	{
		kMiddle,
		kTable,
		kHearth,
		kPlaces,
	};

	/// Hours of the day, 0 to 24.
	struct Routine
	{
		float wake{ 7 };
		float dinner{ 18 };
		float bed{ 22 };
		bool  operator==(const Routine&) const = default;
	};

	struct Resident
	{
		FormID      id{};
		std::string name;
		int         slot{};
		FormID      home{};      // the home's cell
		FormID      bed{};       // 0: none yet
		FormID      spot{};      // marker where they spend the day; 0: anywhere in the home
		Routine     routine;
		bool        paused{};
	};

	struct Home
	{
		FormID                       cell{};
		std::string                  name;
		std::array<FormID, kPlaces>  places{};  // markers; 0: none found
	};

	/// A bed whose owner we changed, so it can be given back.
	struct Bed
	{
		FormID id{}, owner{};
	};

	struct Settings
	{
		bool bringHome{ true };     // whoever should be home is there when you arrive
		bool anyHouse{ false };     // claim houses that belong to someone else
		bool anyone{ false };       // invite people who are not followers or friends
		bool messages{ true };
		bool operator==(const Settings&) const = default;
	};

	struct Household
	{
		std::vector<Home>     homes;
		std::vector<Resident> people;
		std::vector<Bed>      beds;
		Settings              settings;

		Home*     FindHome(FormID cell);
		Resident* FindPerson(FormID id);
		int       FreeSlot() const;  // -1 when everyone is taken
		int       InBed(FormID bed) const;  // how many people have it
	};

	/// What they should be doing. `has` says which places their home has; a missing one becomes the whole home.
	Doing Planned(const Routine& r, float hour, bool hasBed, bool hasTable, bool hasHearth, bool hasSpot);

	enum class Looks
	{
		kNothing,
		kTable,
		kHearth,
	};
	/// What a model is, going by its file name.
	Looks Recognise(std::string_view model);

	std::string ToText(const Household& h);
	/// `resolve` turns an id from the save into today's, or 0 if its mod is gone. Throws on damaged text.
	Household FromText(const std::string& text, const std::function<FormID(FormID)>& resolve);
}
