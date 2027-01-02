#include "Estate.h"
#include "Menu.h"

namespace
{
	void OnMessage(SKSE::MessagingInterface::Message* m)
	{
		switch (m->type) {
		case SKSE::MessagingInterface::kPostLoad:
			Hold::Menu::Register();
			break;
		case SKSE::MessagingInterface::kDataLoaded:
			Hold::Estate::Install();
			break;
		case SKSE::MessagingInterface::kPostLoadGame:
			if (!m->data) {
				break;  // the save could not be loaded
			}
			[[fallthrough]];
		case SKSE::MessagingInterface::kNewGame:
			Hold::Estate::OnLoaded();
			break;
		case SKSE::MessagingInterface::kPreLoadGame:
			Hold::Estate::Pause();
			break;
		default:
			break;
		}
	}
}

SKSEPluginLoad(const SKSE::LoadInterface* skse)
{
	SKSE::Init(skse, { .logName = "HearthAndHold" });
	if (REL::Module::IsVR()) {
		logger::error("Skyrim VR is not supported");
		return false;
	}
	Hold::Estate::RegisterSerialization();
	return SKSE::GetMessagingInterface()->RegisterListener(OnMessage);
}
