package local.voice.service.translation;

import java.util.UUID;

import local.voice.base.service.BaseService;
import local.voice.controller.translation.dto.UtteranceDto;
import local.voice.worker.translation.SessionWorker;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

@Service
@RequiredArgsConstructor
public class CreateUtteranceService extends BaseService<UUID, UtteranceDto> {
    private final SessionWorker sessionWorker;

    @Override
    protected UtteranceDto processData(final UUID id) {
        return sessionWorker.begin(id);
    }
}
