# Hearth & Hold

Make any house a home, and fill it with people who live there. A Skyrim SE/AE mod (SKSE).

**So far: homes, people, daily routines, and jobs with income.** Building and decorating, and events come in later stages.

## Needs
- SKSE64 and Address Library for SKSE Plugins
- SKSE Menu Framework (for the menu; the spell works without it)

## Playing
- **Claim a home:** go inside a house and cast **Hearth & Hold** (Alteration). Houses added by mods work too. It finds the beds, the table and the hearth.
- **Move someone in:** cast it again while looking at them, or use the Household page. Up to 16 people, across all your homes.
- **Followers:** they travel with you as usual and go home when you dismiss them.

Each person wakes, eats, spends the day, has dinner, sits by the fire and goes to bed. You choose the hours for each of them.

### Jobs and gold
Give someone a job on the Household page: housekeeper, farmer, hunter, woodcutter, miner, smith, alchemist, enchanter, cook or trader.
- They earn gold for the household purse, or keep what they make for you to collect.
- Skill matters, and everyone gets better over their first 60 days in a job.
- Stand where you want them to work, inside or outside, and press **Works where I am standing**. Smiths, alchemists, enchanters and cooks find their own bench if you are home when you give them the job.
- Wages and upkeep come out of the purse each day. If it runs dry, work slows to half until the costs are met.
- Followers do not work or cost wages while they travel with you.

In **SKSE Menu Framework > Hearth & Hold**:
- **Homes:** claim, rename or give up a home; choose where meals and evenings happen.
- **Household:** see what everyone is doing; choose their home, bed, job, daytime spot and hours; pause or move them out.
- **Estate:** the purse, the store, what a day brings in, and the last few days.
- **Settings:** wages, upkeep and earnings, who can be invited, which houses can be claimed, and whether everyone is there when you arrive.

To share a bed, give someone the one you sleep in. With Embers & Embraces, a partner who is home can then join you when you lie down.

## Good to know
- Its routines outrank other mods' routines for the same person. Pause someone if a quest needs them elsewhere.
- Before removing the mod, give up your homes and save. That gives the beds back to their owners.
- Children, creatures and nameless passers-by cannot move in.

## Building
`python3 tools/make_plugin.py` writes `data/HearthAndHold.esp`. The DLL is built by `.github/workflows/hearth-and-hold.yml`. Tests: `sh tests/run.sh`.

GPL-3.0-or-later. Uses CommonLibSSE-NG, nlohmann/json and the SKSE Menu Framework header (see `../EmbersAndEmbraces/extern`).
