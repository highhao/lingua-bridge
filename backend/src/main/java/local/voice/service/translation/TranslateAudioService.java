package local.voice.service.translation;

import java.util.UUID;
import local.voice.base.dto.ResponseDto;
import local.voice.base.service.BaseService;
import local.voice.controller.translation.dto.TranslationDto;
import local.voice.worker.translation.TranslateAudioWorker;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.web.multipart.MultipartFile;

@Service
@RequiredArgsConstructor
public class TranslateAudioService extends BaseService<TranslateAudioService.Input, TranslationDto> {
    private final TranslateAudioWorker translateAudioWorker;

    public ResponseDto<TranslationDto> request(final UUID sessionId, final MultipartFile audio) {
        return super.request(new Input(sessionId, audio));
    }

    @Override
    protected TranslationDto processData(final Input input) {
        return translateAudioWorker.translate(input.id(), input.audio());
    }

    record Input(UUID id, MultipartFile audio) { }
}
