#pragma once
// Everything that touches the running game: claiming homes, moving people in, and keeping their day going.
#include "Household.h"

namespace Hold::Estate
{
	struct BedInfo
	{
		FormID      id{};
		std::string name;
		int         people{};
	};
	struct PersonInfo : Resident
	{
		std::string doing;  // in words
	};
	struct Nearby
	{
		FormID      id{};
		std::string name;
	};

	struct Stored
	{
		std::string name;
		int         count{};
	};

	/// A copy of what the menu needs, taken under the lock and refreshed every couple of seconds.
	struct View
	{
		bool                    inGame{};
		std::vector<Home>       homes;
		std::vector<PersonInfo> people;
		std::vector<BedInfo>    beds;     // in the home you are standing in
		std::vector<Nearby>     nearby;   // people close by who could move in
		FormID                  here{};   // the claimed home you are in, or 0
		std::string             cellName, whyNot;  // the place you are in, and why it cannot be claimed (empty if it can)
		std::string             status;
		Settings                settings;
		int                     purse{}, carrying{};  // the household's gold, and your own
		std::vector<Stored>     store;
		std::vector<Day>        accounts;
		Day                     expected;  // what a day brings as things are now
		bool                    behind{};
	};

	void Install();   // once the game's data is loaded
	void OnLoaded();  // a save or new game has started
	void Pause();     // about to load another save
	void RegisterSerialization();
	View GetView();

	// All of these may be called from the menu; the work happens on the game's own thread.
	void Claim();  // the house you are in
	void Release(FormID home);
	void Rename(FormID home, std::string name);
	void SetPlaceHere(FormID home, Place place);  // where you are standing
	void FindPlaces(FormID home);                 // look for the table and hearth again
	void MoveIn(FormID person, FormID home);      // also moves them from one home to another
	void MoveOut(FormID person);
	void GiveBed(FormID person, FormID bed);
	void SetSpotHere(FormID person, bool on);     // anywhere, also outside their home
	void SetJob(FormID person, Job job);
	void SetKeep(FormID person, bool on);         // store what they make instead of selling it
	void TakeGold();
	void AddGold(int amount);
	void TakeGoods();
	void SetRoutine(FormID person, Routine r);
	void SetPaused(FormID person, bool on);
	void BringHome(FormID person);
	void SetSettings(const Settings& s);
}
