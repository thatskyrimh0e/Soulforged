#include "Menu.h"
#include "Scene.h"

namespace
{
	void SetupLog()
	{
		const auto dir = SKSE::log::log_directory();
		if (!dir) {
			return;
		}
		auto sink = std::make_shared<spdlog::sinks::basic_file_sink_mt>((*dir / "SnuggleInSkyrim.log").string(), true);
		auto log = std::make_shared<spdlog::logger>("log", std::move(sink));
		log->set_level(spdlog::level::info);
		log->flush_on(spdlog::level::info);
		spdlog::set_default_logger(std::move(log));
	}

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
	SetupLog();
	SKSE::Init(skse, {});
	if (REL::Module::IsVR()) {
		logger::error("Skyrim VR is not supported");
		return false;
	}
	Snuggle::Scene::RegisterSerialization();
	return SKSE::GetMessagingInterface()->RegisterListener(OnMessage);
}
