#pragma once
#include "Pose.h"

// The vanilla skeleton, optionally with helper nodes in between as XPMSSE has.
inline Snuggle::Skeleton LoadSkeleton(const char* path, bool extraNodes)
{
	using namespace Snuggle;
	const auto plain = Snuggle::LoadSkeleton(std::filesystem::path(path));
	Skeleton   s;
	for (auto b : plain.bones) {
		b.parent = b.parent < 0 ? -1 : s.Find(plain.bones[b.parent].name);
		if (extraNodes && b.parent >= 0 && b.name.find("Thigh") != std::string::npos) {
			s.bones.push_back({ "CME " + b.name, b.parent, {} });
			b.parent = static_cast<int>(s.bones.size()) - 1;
		}
		s.bones.push_back(b);
	}
	return s;
}
