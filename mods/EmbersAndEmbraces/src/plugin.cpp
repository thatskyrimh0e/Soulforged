#include "Menu.h"
#include "Scene.h"

namespace
{
	void OnMessage(SKSE::MessagingInterface::Message* m)
	{
		switch (m->type) {
		case SKSE::MessagingInterface::kPostLoad:
			Snuggle::Menu::Register();
			break;
		case SKSE::MessagingInterface::kDataLoaded:
			Snuggle::Scene::LoadFiles();
			Snuggle::Scene::Install();
			break;
		case SKSE::MessagingInterface::kPostLoadGame:
		case SKSE::MessagingInterface::kNewGame:
			Snuggle::Scene::GiveSpell();
			break;
		case SKSE::MessagingInterface::kPreLoadGame:
			Snuggle::Scene::ResetAll(true);
			break;
		default:
			break;
		}
	}
}

SKSEPluginLoad(const SKSE::LoadInterface* skse)
{
	SKSE::Init(skse, { .logName = "EmbersAndEmbraces" });
	if (REL::Module::IsVR()) {
		logger::error("Skyrim VR is not supported");
		return false;
	}
	Snuggle::Scene::RegisterSerialization();
	return SKSE::GetMessagingInterface()->RegisterListener(OnMessage);
}
