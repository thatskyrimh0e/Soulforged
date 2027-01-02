// Kept apart from the game headers, which clash with Windows' own.
#define WIN32_LEAN_AND_MEAN
#include "Texture.h"

#include <cstring>
#include <d3d11.h>
#include <wrl/client.h>

namespace Snuggle
{
	void* UploadPixels(void* device, void* context, const std::uint32_t* pixels, int width, int height)
	{
		using Microsoft::WRL::ComPtr;
		// Never released at exit: the game tears its device down first.
		static auto& texture = *new ComPtr<ID3D11Texture2D>;
		static auto& view = *new ComPtr<ID3D11ShaderResourceView>;
		static int   w = 0, h = 0;
		if (!device || !context || width < 1 || height < 1) {
			return nullptr;
		}
		if (w != width || h != height || !view) {
			w = h = 0;
			// The old one may still be referenced by this frame's draw list, so let it live one step longer.
			static auto& previous = *new ComPtr<ID3D11ShaderResourceView>;
			previous = view;
			D3D11_TEXTURE2D_DESC d{};
			d.Width = static_cast<UINT>(width);
			d.Height = static_cast<UINT>(height);
			d.MipLevels = d.ArraySize = d.SampleDesc.Count = 1;
			d.Format = DXGI_FORMAT_R8G8B8A8_UNORM;
			d.Usage = D3D11_USAGE_DYNAMIC;
			d.BindFlags = D3D11_BIND_SHADER_RESOURCE;
			d.CPUAccessFlags = D3D11_CPU_ACCESS_WRITE;
			const auto dev = static_cast<ID3D11Device*>(device);
			if (FAILED(dev->CreateTexture2D(&d, nullptr, texture.ReleaseAndGetAddressOf())) ||
				FAILED(dev->CreateShaderResourceView(texture.Get(), nullptr, view.ReleaseAndGetAddressOf()))) {
				view.Reset();
				return nullptr;
			}
			w = width;
			h = height;
		}
		const auto               ctx = static_cast<ID3D11DeviceContext*>(context);
		D3D11_MAPPED_SUBRESOURCE map{};
		if (FAILED(ctx->Map(texture.Get(), 0, D3D11_MAP_WRITE_DISCARD, 0, &map))) {
			return nullptr;
		}
		for (int y = 0; y < height; ++y) {
			std::memcpy(static_cast<char*>(map.pData) + static_cast<std::size_t>(y) * map.RowPitch, pixels + static_cast<std::size_t>(y) * width, static_cast<std::size_t>(width) * 4);
		}
		ctx->Unmap(texture.Get(), 0);
		return view.Get();
	}
}
