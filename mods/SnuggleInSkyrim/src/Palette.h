#pragma once
#include "Figure.h"

namespace Snuggle
{
	inline constexpr Colours kPartnerColours{ { { 222, 178, 150 }, { 84, 104, 92 }, { 92, 78, 66 }, { 62, 50, 42 }, { 58, 46, 40 }, { 232, 228, 220 }, { 58, 42, 32 } } };
	inline constexpr Colours kPlayerColours{ { { 236, 192, 168 }, { 214, 196, 172 }, { 104, 116, 146 }, { 112, 80, 62 }, { 124, 72, 48 }, { 236, 232, 226 }, { 62, 84, 82 } } };

	/// Closed eyes are drawn as eyelids.
	inline Colours WithEyes(Colours c, bool closed)
	{
		if (closed) {
			c[Figure::kEyes] = c[Figure::kIris] = c[Figure::kSkin] * 0.82f;
		}
		return c;
	}
}
