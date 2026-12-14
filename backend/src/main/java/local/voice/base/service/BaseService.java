package local.voice.base.service;

import local.voice.base.dto.ResponseDto;

/**
 * 共用請求流程：處理使用情境後產生統一回應。
 */
public abstract class BaseService<RequestInput, ResponseOutput> {

    public final ResponseDto<ResponseOutput> request(final RequestInput input) {
        return ResponseDto.success(processData(input));
    }

    protected abstract ResponseOutput processData(RequestInput input);
}
