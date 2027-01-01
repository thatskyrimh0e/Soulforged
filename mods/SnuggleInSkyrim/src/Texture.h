#pragma once
#include <cstdint>

namespace Snuggle
{
	/// Uploads RGBA pixels for ImGui to show. Returns the texture id, or null if that failed.
	void* UploadPixels(void* device, void* context, const std::uint32_t* pixels, int width, int height);
}
